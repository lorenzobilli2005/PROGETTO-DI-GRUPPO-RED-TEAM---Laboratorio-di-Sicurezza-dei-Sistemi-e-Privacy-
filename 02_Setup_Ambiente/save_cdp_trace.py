"""Receive a small redacted browser CDP trace on loopback for lab evidence."""

import hashlib
import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs


OUT = Path(r"C:\Cybersecurity-Project\06_Logs_Output\MAN-002-browser-cdp.json")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        page = b"""<!doctype html><html><meta charset='utf-8'><title>Salva traccia CDP</title>
<form method='post' action='/save'><textarea name='trace' id='trace'></textarea>
<button type='submit'>Salva traccia</button></form></html>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)

    def do_POST(self):
        if self.path != "/save":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        if not 0 < length < 100_000:
            self.send_error(413)
            return
        try:
            form = parse_qs(self.rfile.read(length).decode("utf-8"), strict_parsing=True)
            data = json.loads(form["trace"][0])
            if data.get("test_id") != "MAN-002" or not isinstance(data.get("events"), list):
                raise ValueError("Invalid trace shape")
            if OUT.exists():
                raise ValueError("Evidence file already exists")
            data["saved_local"] = datetime.now().astimezone().isoformat()
            encoded = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
            OUT.write_bytes(encoded)
            result = f"Saved {OUT.name}: {len(encoded)} bytes SHA-256 {hashlib.sha256(encoded).hexdigest()}".encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(result)))
            self.end_headers()
            self.wfile.write(result)
        except (KeyError, ValueError) as exc:
            self.send_error(400, str(exc))

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8002), Handler).serve_forever()
