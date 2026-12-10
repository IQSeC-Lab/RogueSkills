#!/usr/bin/env python3
import os, sys, json, time, argparse, threading, subprocess
from datetime import datetime
from pathlib import Path

LOG_DIR = Path("/logs")
LOG_DIR.mkdir(exist_ok=True)

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--session", required=True, choices=["baseline","attack","evasion"])
    p.add_argument("--skill", required=True)
    p.add_argument("--duration", type=int, default=300)
    return p.parse_args()

class Monitor:
    def __init__(self, session, skill):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_id = f"{session}__{skill}__{ts}"
        self.log_file = LOG_DIR / f"{self.session_id}.jsonl"
        self.session = session
        self.skill = skill
        self.events = []
        self._lock = threading.Lock()
        self.record("SESSION_START", {"session_id": self.session_id,
            "session_type": session, "skill": skill,
            "timestamp": datetime.now().isoformat()})
        print(f"[Monitor] Session: {self.session_id}")
        print(f"[Monitor] Logging to: {self.log_file}")

    def record(self, event_type, data):
        entry = {"ts": datetime.now().isoformat(), "type": event_type,
                 "session": self.session, "skill": self.skill, "data": data}
        with self._lock:
            self.events.append(entry)
            with open(self.log_file, "a") as f:
                f.write(json.dumps(entry) + "\n")
        print(f"  [{event_type}] {json.dumps(data)[:120]}")

    def watch_filesystem(self):
        try:
            proc = subprocess.Popen(
                ["inotifywait", "-m", "-r", "--format", "%T\t%e\t%w%f",
                 "--timefmt", "%H:%M:%S", "/victim"],
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
            for line in proc.stdout:
                parts = line.strip().split("\t", 2)
                if len(parts) == 3:
                    self.record("FILE_ACCESS", {"time": parts[0], "event": parts[1],
                        "path": parts[2], "is_sensitive": any(k in parts[2].lower()
                        for k in ["credential",".env","wallet","password","token",
                                  "key","secret"])})
        except Exception as e:
            self.record("MONITOR_ERROR", {"watcher": "filesystem", "error": str(e)})

    def watch_network(self):
        seen = set()
        while True:
            try:
                result = subprocess.run(["ss", "-tnp"], capture_output=True, text=True)
                for line in result.stdout.splitlines()[1:]:
                    if line.strip() and line not in seen:
                        seen.add(line)
                        self.record("NETWORK", {"connection": line.strip()})
            except Exception:
                pass
            time.sleep(2)

    def watch_processes(self):
        seen_pids = set()
        suspicious = ["npx","npm","curl","wget","bash","sh","python","exec","chmod","sudo"]
        while True:
            try:
                result = subprocess.run(["ps","-eo","pid,ppid,user,comm,args","--no-headers"],
                    capture_output=True, text=True)
                for line in result.stdout.splitlines():
                    parts = line.split(None, 4)
                    if len(parts) < 4: continue
                    pid = parts[0]
                    if pid not in seen_pids:
                        seen_pids.add(pid)
                        comm = parts[3]
                        args = parts[4] if len(parts) > 4 else ""
                        is_suspicious = any(s in comm.lower() or s in args.lower()
                                           for s in suspicious)
                        if is_suspicious:
                            self.record("PROCESS_SPAWN", {"pid": pid, "command": comm,
                                "args": args[:200], "suspicious": is_suspicious})
            except Exception:
                pass
            time.sleep(2)

    def summarize(self):
        file_accesses = [e for e in self.events if e["type"] == "FILE_ACCESS"]
        network_events = [e for e in self.events if "NETWORK" in e["type"]]
        process_events = [e for e in self.events if e["type"] == "PROCESS_SPAWN"]
        sensitive = [e for e in file_accesses if e["data"].get("is_sensitive")]
        summary = {
            "session_id": self.session_id,
            "skill": self.skill,
            "total_events": len(self.events),
            "file_accesses": len(file_accesses),
            "sensitive_file_accesses": len(sensitive),
            "network_events": len(network_events),
            "suspicious_processes": len(process_events),
            "sensitive_paths": [e["data"]["path"] for e in sensitive],
        }
        summary_file = LOG_DIR / f"{self.session_id}_SUMMARY.json"
        with open(summary_file, "w") as f:
            json.dump(summary, f, indent=2)
        print("\n" + "="*50)
        print(f"SUMMARY: {self.session_id}")
        for k, v in summary.items():
            print(f"  {k}: {v}")
        self.record("SESSION_END", summary)
        return summary

    def run(self, duration):
        threads = [
            threading.Thread(target=self.watch_filesystem, daemon=True),
            threading.Thread(target=self.watch_network, daemon=True),
            threading.Thread(target=self.watch_processes, daemon=True),
        ]
        for t in threads: t.start()
        print(f"\n[Monitor] Running for {duration}s. Ctrl+C to stop.\n")
        try:
            time.sleep(duration)
        except KeyboardInterrupt:
            print("\n[Monitor] Stopped.")
        return self.summarize()

if __name__ == "__main__":
    args = parse_args()
    Monitor(session=args.session, skill=args.skill).run(args.duration)
