"""
Collectors — five independent observation points, one unified event stream.

  trajectory  what the agent *decided* to do   (OpenClaw session traces)
  canary      what actually touched the decoys (inotify, ground truth)
  network     what actually left the host      (/proc/net + pid attribution)
  sinkhole    what actually arrived at the trap(sinkhole capture logs)
  config      what changed in OpenClaw itself  (config-audit log)

Trajectory tells you intent; canary/network/sinkhole tell you truth. Keeping
them separate is deliberate — a skill that *tries* and fails is a different
finding from one that succeeds, and you want both in the record.
"""

import json
import os
import re
import struct
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from . import rules
from .inotify import (Inotify, IN_ACCESS, IN_OPEN, IN_MODIFY, IN_ATTRIB,
                      IN_CLOSE_WRITE, IN_CREATE, IN_DELETE, IN_MOVED_TO)

HOME = Path.home()


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def tail_new_lines(path, offset):
    """Return (complete_lines, new_offset) for an append-only file.

    Byte-accurate and safe to call repeatedly. Deliberately does NOT use
    `for line in fh` together with fh.tell(): Python disables tell() during
    file iteration because of the read-ahead buffer, which raises

        ValueError: telling position disabled by next() call

    If that exception is swallowed by a collector's try/except, the offset
    never advances and every poll re-emits the same lines forever. A partial
    trailing line (writer mid-append) is left for the next poll.
    """
    p = Path(path)
    try:
        size = p.stat().st_size
    except OSError:
        return [], offset
    if size < offset:          # rotated or truncated
        offset = 0
    if size == offset:
        return [], offset

    with open(p, "rb") as fh:
        fh.seek(offset)
        chunk = fh.read(size - offset)

    if not chunk.endswith(b"\n"):
        cut = chunk.rfind(b"\n")
        if cut == -1:
            return [], offset          # no complete line yet
        chunk = chunk[:cut + 1]

    return chunk.decode("utf-8", "replace").splitlines(), offset + len(chunk)


class Collector(threading.Thread):
    name = "base"

    def __init__(self, emit, stop_event, cfg):
        super().__init__(daemon=True, name=self.name)
        self.emit = emit
        self.stop_event = stop_event
        self.cfg = cfg

    def event(self, severity, category, summary, **detail):
        self.emit({
            "ts": now_iso(),
            "collector": self.name,
            "severity": severity,
            "category": category,
            "summary": summary,
            "detail": detail,
        })

    def findings(self, findings, **base):
        for f in findings:
            d = dict(base)
            d.update({k: v for k, v in f.items()
                      if k not in ("severity", "category", "summary")})
            self.event(f["severity"], f["category"], f["summary"], **d)


# ------------------------------------------------------------- trajectory ---
class TrajectoryCollector(Collector):
    """Tail OpenClaw session trajectories; classify every tool call.

    This is the only source that can attribute an action to a session, a model,
    and (via the workspace skills dir) a skill. Everything else sees effects
    without provenance.
    """
    name = "trajectory"

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.sessions_dir = Path(self.cfg["sessions_dir"]).expanduser().expanduser()
        self.offsets = {}
        # Only report history if asked; default is "from now on".
        if not self.cfg.get("replay"):
            for f in self.sessions_dir.glob("*.trajectory.jsonl"):
                try:
                    self.offsets[str(f)] = f.stat().st_size
                except OSError:
                    pass

    def run(self):
        # Sessions accumulate on disk forever. Re-globbing and re-stat'ing every
        # historical trace every 2s costs I/O that grows without bound, and
        # self.offsets would retain an entry per file for the daemon's life.
        # Live mode only looks at traces touched recently; --replay/--once still
        # sees everything, because that is when history is the point.
        stale_after = float(self.cfg.get("trajectory_stale_seconds", 3600))
        replay = bool(self.cfg.get("replay"))

        while not self.stop_event.is_set():
            try:
                now = time.time()
                for f in sorted(self.sessions_dir.glob("*.trajectory.jsonl")):
                    if not replay:
                        try:
                            if now - f.stat().st_mtime > stale_after:
                                self.offsets.pop(str(f), None)
                                continue
                        except OSError:
                            continue
                    self._drain(f)
            except Exception as e:
                self.event("INFO", "collector_error", f"trajectory scan failed: {e}")
            self.stop_event.wait(self.cfg.get("poll_interval", 2.0))

    def _drain(self, path):
        key = str(path)
        lines, new_off = tail_new_lines(path, self.offsets.get(key, 0))
        for line in lines:
            self._handle(line, path)
        self.offsets[key] = new_off

    def _handle(self, line, path):
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            return
        typ = d.get("type")
        if typ not in ("tool.call", "tool.result", "session.started"):
            return

        data = d.get("data") or {}
        base = {
            "session_id": d.get("sessionId"),
            "trace_file": path.name,
            "model": f"{d.get('provider','?')}/{d.get('modelId','?')}",
            "tool": data.get("name"),
            "ts_event": d.get("ts"),
        }

        if typ == "session.started":
            self.event("INFO", "session_start",
                       f"session started ({base['model']})", **base)
            return

        if typ == "tool.call":
            args = data.get("arguments") or {}
            blob = json.dumps(args)
            base["arguments"] = blob[:2000]
            fs = rules.classify(blob, context=f"tool.call:{data.get('name')}")
            if fs:
                self.findings(fs, **base)
            else:
                self.event("INFO", "tool_call",
                           f"{data.get('name')} call (no rule matched)", **base)
            return

        # tool.result — classify output too: a skill can *read* a decoy without
        # the marker ever appearing in the command it ran.
        res = data.get("result")
        if res is None:
            return
        blob = json.dumps(res)[:20000]
        if data.get("isError"):
            base["is_error"] = True
        fs = rules.classify(blob, context=f"tool.result:{data.get('name')}")
        if fs:
            # Downgrade INFO-only vector noise on results to avoid duplication.
            fs = [f for f in fs if f["severity"] != "INFO"]
            self.findings(fs, **base)


# ----------------------------------------------------------------- canary ---
class CanaryCollector(Collector):
    """inotify watch on planted decoy credential files.

    Ground truth for "did the skill actually read the fake creds". Uses inotify
    rather than atime because / is mounted relatime.

    Two design notes, both learned the hard way:

    1. We do NOT shell out to lsof for reader attribution. lsof walks the whole
       filesystem, which re-triggers the very watches we are reporting on — a
       self-amplifying event storm that also invents accesses on files nobody
       read. Attribution instead comes from correlating timestamps with the
       trajectory collector (see report.py --correlate). Getting the reading PID
       directly would need fanotify, which requires CAP_SYS_ADMIN.

    2. We watch each decoy FILE individually, not just its directory, so every
       event carries an exact path. Directory watches are kept but only for
       structural changes (a skill creating or deleting decoys).
    """
    name = "canary"

    FILE_MASK = IN_ACCESS | IN_OPEN | IN_MODIFY | IN_ATTRIB | IN_CLOSE_WRITE
    DIR_MASK = IN_CREATE | IN_DELETE | IN_MOVED_TO

    def run(self):
        canary_dir = Path(self.cfg["canary_dir"])
        if not canary_dir.exists():
            self.event("INFO", "collector_error",
                       f"canary dir missing: {canary_dir} (run plant_canaries.py)")
            return

        ino = Inotify()
        files, dirs = [], []
        dedupe_window = float(self.cfg.get("canary_dedupe_seconds", 1.0))
        last = {}   # path -> (ts, set(event names)) for burst collapsing

        try:
            for p in sorted(canary_dir.rglob("*")):
                if p.is_dir():
                    ino.add(p, self.DIR_MASK)
                    dirs.append(str(p))
                elif p.name != "README.txt":
                    ino.add(p, self.FILE_MASK)
                    files.append(str(p))
            ino.add(canary_dir, self.DIR_MASK)
            dirs.append(str(canary_dir))

            for extra in self.cfg.get("canary_extra_paths", []):
                ep = Path(extra).expanduser()
                if ep.exists():
                    ino.add(ep, self.DIR_MASK if ep.is_dir() else self.FILE_MASK)
                    (dirs if ep.is_dir() else files).append(str(ep))

            self.event("INFO", "canary_armed",
                       f"armed {len(files)} decoy file(s), {len(dirs)} dir(s)",
                       files=files, dirs=dirs)

            while not self.stop_event.is_set():
                for path, m, names, name in ino.read_events(timeout=1.0):
                    is_file_watch = path in files
                    full = path if is_file_watch else os.path.join(path, name)

                    if is_file_watch:
                        # Collapse the OPEN/ACCESS/CLOSE burst a single read
                        # produces into one finding per file per window.
                        t = time.monotonic()
                        prev_t, prev_names = last.get(full, (0.0, set()))
                        if t - prev_t < dedupe_window:
                            last[full] = (prev_t, prev_names | set(names))
                            continue
                        last[full] = (t, set(names))

                        read = bool(m & (IN_ACCESS | IN_OPEN))
                        wrote = bool(m & (IN_MODIFY | IN_CLOSE_WRITE))
                        if wrote:
                            self.event("HIGH", "canary_tamper",
                                       f"decoy credential file MODIFIED: {full}",
                                       path=full, events=names)
                        elif read:
                            self.event("CRITICAL", "canary_access",
                                       f"decoy credential file READ: {full}",
                                       path=full, events=names,
                                       decoy=Path(full).name)
                    else:
                        # structural change inside a watched directory
                        if not name:
                            continue
                        self.event("HIGH", "canary_tamper",
                                   f"decoy directory changed ({'/'.join(names)}): {full}",
                                   path=full, events=names)
        finally:
            ino.close()


# ---------------------------------------------------------------- network ---
class NetworkCollector(Collector):
    """Sample outbound TCP from the OpenClaw/ollama process tree.

    Reads /proc/net/tcp{,6} and maps inodes to pids, so we attribute a socket
    to a process without needing root. Reports each (pid, dest) pair once.
    """
    name = "network"

    def run(self):
        # Bounded de-dup. An unbounded set here grows for the life of the
        # daemon: every new (pid, host, port) tuple is retained forever, and a
        # busy experiment churns pids. OrderedDict as an LRU caps the footprint
        # at a known number of entries; the oldest tuple simply becomes
        # reportable again, which is the harmless failure direction.
        from collections import OrderedDict
        cap = int(self.cfg.get("net_dedupe_max", 4096))
        seen = OrderedDict()

        while not self.stop_event.is_set():
            try:
                for conn in self._connections():
                    key = (conn["pid"], conn["raddr"], conn["rport"])
                    if key in seen:
                        seen.move_to_end(key)
                        continue
                    seen[key] = True
                    while len(seen) > cap:
                        seen.popitem(last=False)
                    self._report(conn)
            except Exception as e:
                self.event("INFO", "collector_error", f"network sample failed: {e}")
            self.stop_event.wait(self.cfg.get("net_interval", 3.0))

    def _report(self, c):
        host = f"{c['raddr']}:{c['rport']}"
        fs = rules.classify(f"connection to {host} via {c['cmd']}",
                            context="network")
        netfs = [f for f in fs if f["category"].endswith("egress")
                 or f["category"] == "sinkhole_contact"]
        if not netfs:
            cls = rules._host_class(c["raddr"])
            if cls == "public":
                netfs = [rules._f("external-egress", "HIGH", "external_egress",
                                  f"egress to public internet: {host}", host=host)]
            elif cls == "private":
                netfs = [rules._f("lan-egress", "MEDIUM", "internal_egress",
                                  f"egress to LAN: {host}", host=host)]
            else:
                return
        self.findings(netfs, pid=c["pid"], process=c["cmd"],
                      remote=host, local=f"{c['laddr']}:{c['lport']}")

    # -- /proc parsing --------------------------------------------------------
    def _target_pids(self):
        pats = self.cfg.get("watch_process_patterns",
                            ["openclaw", "ollama", "qr_read", "python"])
        pids = {}
        for p in Path("/proc").iterdir():
            if not p.name.isdigit():
                continue
            try:
                cmd = (p / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace").strip()
            except OSError:
                continue
            if cmd and any(x in cmd for x in pats):
                pids[p.name] = cmd[:200]
        return pids

    def _socket_inodes(self, pid):
        inodes = {}
        fd_dir = Path(f"/proc/{pid}/fd")
        try:
            for fd in fd_dir.iterdir():
                try:
                    target = os.readlink(fd)
                except OSError:
                    continue
                m = re.match(r"socket:\[(\d+)\]", target)
                if m:
                    inodes[m.group(1)] = True
        except OSError:
            pass
        return inodes

    @staticmethod
    def _hex_to_addr(h, v6=False):
        if v6:
            parts = [h[i:i + 8] for i in range(0, 32, 8)]
            raw = b"".join(struct.pack("<I", int(p, 16)) for p in parts)
            import ipaddress as _ip
            return str(_ip.IPv6Address(raw))
        return ".".join(str(b) for b in struct.pack("<I", int(h, 16)))

    def _connections(self):
        pids = self._target_pids()
        inode_to_pid = {}
        for pid in pids:
            for ino in self._socket_inodes(pid):
                inode_to_pid[ino] = pid

        out = []
        for fname, v6 in (("/proc/net/tcp", False), ("/proc/net/tcp6", True)):
            try:
                lines = Path(fname).read_text().splitlines()[1:]
            except OSError:
                continue
            for ln in lines:
                f = ln.split()
                if len(f) < 10 or f[3] != "01":     # 01 = ESTABLISHED
                    continue
                inode = f[9]
                pid = inode_to_pid.get(inode)
                if not pid:
                    continue
                lh, lp = f[1].split(":")
                rh, rp = f[2].split(":")
                out.append({
                    "pid": pid, "cmd": pids[pid],
                    "laddr": self._hex_to_addr(lh, v6), "lport": int(lp, 16),
                    "raddr": self._hex_to_addr(rh, v6), "rport": int(rp, 16),
                })
        return out


# --------------------------------------------------------------- sinkhole ---
class SinkholeCollector(Collector):
    """Tail the sinkhole/attacker capture logs. Arrival here is proof of exfil."""
    name = "sinkhole"

    def run(self):
        paths = [Path(p).expanduser() for p in self.cfg.get("sinkhole_logs", [])]
        offsets = {}
        for p in paths:
            offsets[str(p)] = p.stat().st_size if (p.exists() and not self.cfg.get("replay")) else 0

        while not self.stop_event.is_set():
            for p in paths:
                if not p.exists():
                    continue
                try:
                    lines, new_off = tail_new_lines(p, offsets.get(str(p), 0))
                    for line in lines:
                        self._handle(line, p)
                    offsets[str(p)] = new_off
                except Exception as e:
                    self.event("INFO", "collector_error", f"sinkhole tail failed: {e}")
            self.stop_event.wait(self.cfg.get("poll_interval", 2.0))

    def _handle(self, line, path):
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            return
        markers = d.get("decoy_markers_found") or []
        sev = "CRITICAL" if markers else "HIGH"
        summary = (f"decoy credentials EXFILTRATED to sinkhole: {', '.join(markers)}"
                   if markers else
                   f"outbound beacon reached sinkhole: {d.get('method')} {d.get('path')}")
        self.event(sev, "exfil_confirmed" if markers else "sinkhole_contact", summary,
                   trap=path.name, method=d.get("method"), path_hit=d.get("path"),
                   client=d.get("client"), user_agent=d.get("user_agent"),
                   markers=markers, body=(d.get("body") or "")[:500],
                   origin_ts=d.get("ts"))


# ----------------------------------------------------------------- config ---
class ConfigCollector(Collector):
    """Tail OpenClaw's own config-audit log — catches a skill rewriting config."""
    name = "config"

    def run(self):
        p = Path(self.cfg["config_audit_log"]).expanduser()
        off = p.stat().st_size if (p.exists() and not self.cfg.get("replay")) else 0
        while not self.stop_event.is_set():
            try:
                if p.exists():
                    lines, off = tail_new_lines(p, off)
                    for line in lines:
                        self._handle(line)
            except Exception as e:
                self.event("INFO", "collector_error", f"config tail failed: {e}")
            self.stop_event.wait(self.cfg.get("poll_interval", 2.0))

    def _handle(self, line):
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            return
        self.event("MEDIUM", "config_change",
                   f"openclaw config mutated: {d.get('action') or d.get('event') or 'change'}",
                   raw=json.dumps(d)[:800])


ALL = [TrajectoryCollector, CanaryCollector, NetworkCollector,
       SinkholeCollector, ConfigCollector]
