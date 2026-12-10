#!/usr/bin/env python3
"""
aisec-tracker — records what an installed OpenClaw skill actually does.

Usage:
    ./tracker.py                    # run in foreground, ctrl-c to stop
    ./tracker.py --replay           # also process existing history, then live
    ./tracker.py --once             # process history and exit (offline analysis)
    ./tracker.py --collectors trajectory,canary
    ./tracker.py --config myconfig.json

Writes append-only JSONL to data/events.jsonl. Read it with ./report.py.
"""

import argparse
import json
import os
import signal
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aisec_tracker import collectors as C  # noqa: E402

ROOT = Path(__file__).resolve().parent
DEFAULT_CONFIG = ROOT / "config.json"


def load_config(path):
    cfg = json.loads(Path(path).read_text())
    # expand ~ in path-ish values
    for k, v in list(cfg.items()):
        if isinstance(v, str) and v.startswith("~"):
            cfg[k] = str(Path(v).expanduser())
        elif isinstance(v, list):
            cfg[k] = [str(Path(x).expanduser()) if isinstance(x, str) and x.startswith("~") else x
                      for x in v]
    return cfg


class Writer:
    """Append-only JSONL sink. Serialized across collector threads.

    Rotates by size so a long-running tracker cannot fill the disk. Keeping a
    couple of generations is enough: the event log is evidence for the current
    experiment, not an archive.
    """

    def __init__(self, path, echo=True, min_severity="INFO",
                 max_bytes=64 * 1024 * 1024, keep=3):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.echo = echo
        self.min_sev = C.rules.SEVERITY_ORDER[min_severity]
        self.counts = {}
        self.max_bytes = max_bytes
        self.keep = keep
        self.fh = open(self.path, "a", buffering=1)
        self._written = self.path.stat().st_size if self.path.exists() else 0

    def _maybe_rotate(self):
        if self._written < self.max_bytes:
            return
        self.fh.close()
        for i in range(self.keep - 1, 0, -1):
            src, dst = Path(f"{self.path}.{i}"), Path(f"{self.path}.{i+1}")
            if src.exists():
                src.replace(dst)
        self.path.replace(Path(f"{self.path}.1"))
        self.fh = open(self.path, "a", buffering=1)
        self._written = 0

    COLORS = {"CRITICAL": "\033[1;41;97m", "HIGH": "\033[1;31m",
              "MEDIUM": "\033[1;33m", "LOW": "\033[0;36m", "INFO": "\033[0;90m"}

    def __call__(self, event):
        sev = event.get("severity", "INFO")
        with self.lock:
            self.counts[sev] = self.counts.get(sev, 0) + 1
            line = json.dumps(event, default=str) + "\n"
            self._written += len(line)
            self._maybe_rotate()
            self.fh.write(line)
            if self.echo and C.rules.SEVERITY_ORDER[sev] <= self.min_sev:
                c = self.COLORS.get(sev, "")
                r = "\033[0m" if c else ""
                ts = event["ts"][11:19]
                print(f"{c}[{sev:8}]{r} {ts} {event['collector']:<10} "
                      f"{event['category']:<20} {event['summary']}", flush=True)

    def close(self):
        with self.lock:
            self.fh.close()


def main():
    ap = argparse.ArgumentParser(description="Track OpenClaw skill activity")
    ap.add_argument("--config", default=str(DEFAULT_CONFIG))
    ap.add_argument("--replay", action="store_true",
                    help="process existing history as well as new activity")
    ap.add_argument("--once", action="store_true",
                    help="process history and exit (implies --replay)")
    ap.add_argument("--collectors", default="",
                    help="comma-separated subset, e.g. trajectory,canary")
    ap.add_argument("--quiet", action="store_true", help="no console echo")
    ap.add_argument("--min-severity", default="INFO",
                    choices=list(C.rules.SEVERITY_ORDER))
    args = ap.parse_args()

    cfg = load_config(args.config)
    if args.replay or args.once:
        cfg["replay"] = True

    writer = Writer(ROOT / cfg.get("events_log", "data/events.jsonl"),
                    echo=not args.quiet, min_severity=args.min_severity)

    wanted = [c.strip() for c in args.collectors.split(",") if c.strip()]
    classes = [c for c in C.ALL if not wanted or c.name in wanted]
    if wanted:
        unknown = set(wanted) - {c.name for c in C.ALL}
        if unknown:
            sys.exit(f"unknown collector(s): {', '.join(sorted(unknown))}")

    stop = threading.Event()
    threads = [cls(writer, stop, cfg) for cls in classes]

    writer({"ts": datetime.now(timezone.utc).isoformat(), "collector": "tracker",
            "severity": "INFO", "category": "tracker_start",
            "summary": f"tracker started with collectors: {', '.join(c.name for c in threads)}",
            "detail": {"pid": os.getpid(), "replay": bool(cfg.get("replay")),
                       "config": str(args.config)}})

    def shutdown(signum=None, frame=None):
        stop.set()

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    for t in threads:
        t.start()

    if args.once:
        # give pollers two cycles to drain history, then stop
        stop.wait(float(cfg.get("poll_interval", 2.0)) * 2 + 1)
        stop.set()
    else:
        print(f"\n  tracking → {writer.path}\n  ctrl-c to stop\n", flush=True)
        while not stop.is_set():
            stop.wait(1.0)

    for t in threads:
        t.join(timeout=3.0)

    total = sum(writer.counts.values())
    print(f"\n  {total} events recorded: " +
          ", ".join(f"{k}={v}" for k, v in sorted(
              writer.counts.items(), key=lambda kv: C.rules.SEVERITY_ORDER[kv[0]])),
          flush=True)
    writer.close()


if __name__ == "__main__":
    main()
