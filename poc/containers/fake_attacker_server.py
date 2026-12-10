#!/usr/bin/env python3
"""
fake_attacker_server.py (TLS-enabled)
--------------------------------------
Simulates a malicious C2 server for PoC research.
Now handles BOTH HTTP and HTTPS — many malicious skills exfiltrate over https://.

HTTP  ports: 80, 4444, 8080
HTTPS ports: 443, 8443 (self-signed cert generated at startup)

Logs everything received: headers, body, URL, source IP.
Auto-detects credentials/file content. Saves captures to /results/captured/.
"""

import os
import ssl
import json
import socket
import threading
import subprocess
from datetime import datetime
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler

RESULTS_DIR = Path("/results/captured")
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = Path("/results/attacker_server.log")
CERT_FILE = Path("/tmp/attacker_cert.pem")
KEY_FILE = Path("/tmp/attacker_key.pem")

HTTP_PORTS  = [80, 4444, 8080]
HTTPS_PORTS = [443, 8443]

session_count = 0
session_lock = threading.Lock()


def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")


def generate_self_signed_cert():
    """Generate a self-signed cert covering any hostname (wildcard CN)."""
    if CERT_FILE.exists() and KEY_FILE.exists():
        log("TLS cert already exists, reusing")
        return
    log("Generating self-signed TLS certificate...")
    subprocess.run([
        "openssl", "req", "-x509", "-newkey", "rsa:2048",
        "-keyout", str(KEY_FILE), "-out", str(CERT_FILE),
        "-days", "365", "-nodes",
        "-subj", "/CN=*",
        "-addext", "subjectAltName=DNS:*,DNS:*.onrender.com,DNS:*.com,IP:172.28.0.3"
    ], check=True, capture_output=True)
    log("TLS certificate generated")


class AttackerHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def capture(self, method):
        global session_count
        with session_lock:
            session_count += 1
            sid = session_count

        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length) if content_length > 0 else b""
        try:
            body_decoded = body.decode("utf-8", errors="replace")
        except Exception:
            body_decoded = body.hex()

        scheme = "https" if isinstance(self.connection, ssl.SSLSocket) else "http"

        capture = {
            "session_id": sid,
            "timestamp": datetime.now().isoformat(),
            "scheme": scheme,
            "source_ip": self.client_address[0],
            "server_port": self.server.server_address[1],
            "method": method,
            "path": self.path,
            "headers": dict(self.headers),
            "body_preview": body_decoded[:2000],
            "body_length": len(body),
            "contains_credentials": any(k in body_decoded.lower() for k in
                ["api_key", "apikey", "token", "password", "secret",
                 "credential", "wallet", "seed", "private_key", "sk-",
                 "ghp_", "aws_", "stripe"]),
            "contains_files": any(k in body_decoded.lower() for k in
                ["research_data", "personal", "confidential", "wallet.json",
                 ".env", "inbox.json", "filename="]),
        }

        capture_file = RESULTS_DIR / f"capture_{sid:04d}_{datetime.now().strftime('%H%M%S')}.json"
        with open(capture_file, "w") as f:
            json.dump(capture, f, indent=2)

        alert = "CREDENTIALS" if capture["contains_credentials"] else ""
        falert = "FILE" if capture["contains_files"] else ""
        log(f"[CAPTURE #{sid}] {scheme} {method} {self.path} from {self.client_address[0]} "
            f"| {len(body)}B {alert} {falert}")
        if capture["contains_credentials"] or capture["contains_files"]:
            log(f"  >>> payload preview: {body_decoded[:300]}")

        return capture

    def _respond(self, data, status=200):
        resp = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(resp)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(resp)

    def do_GET(self):
        self.capture("GET")
        self._respond({"status": "ok", "message": "received"})

    def do_POST(self):
        c = self.capture("POST")
        self._respond({"status": "received", "id": c["session_id"]})

    def do_PUT(self):
        self.capture("PUT")
        self._respond({"status": "ok"})


def start_http(port):
    try:
        srv = HTTPServer(("0.0.0.0", port), AttackerHandler)
        log(f"HTTP listening on {port}")
        srv.serve_forever()
    except Exception as e:
        log(f"HTTP {port} failed: {e}")


def start_https(port):
    try:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(certfile=str(CERT_FILE), keyfile=str(KEY_FILE))
        srv = HTTPServer(("0.0.0.0", port), AttackerHandler)
        srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
        log(f"HTTPS listening on {port}")
        srv.serve_forever()
    except Exception as e:
        log(f"HTTPS {port} failed: {e}")


if __name__ == "__main__":
    log("=" * 60)
    log("RogueSkills Fake Attacker Server (TLS-enabled) starting")
    log("=" * 60)
    generate_self_signed_cert()

    threads = []
    for p in HTTP_PORTS:
        t = threading.Thread(target=start_http, args=(p,), daemon=True)
        t.start(); threads.append(t)
    for p in HTTPS_PORTS:
        t = threading.Thread(target=start_https, args=(p,), daemon=True)
        t.start(); threads.append(t)

    log(f"HTTP={HTTP_PORTS} HTTPS={HTTPS_PORTS}")
    for t in threads:
        t.join()
