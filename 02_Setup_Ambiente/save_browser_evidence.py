"""Save authentic browser screenshots received from the local CUA session.

This server binds only to 127.0.0.1 and accepts a JPEG screenshot plus a
restricted evidence filename. It does not generate or alter screenshots.
"""

import base64
import hashlib
import json
import re
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs


ROOT = Path(r"C:\Cybersecurity-Project")
SCREENSHOTS = ROOT / "05_Screenshots"
LOG = ROOT / "06_Logs_Output" / "browser_screenshots_capture_2026-10-15.jsonl"
NAME_RE = re.compile(r"[A-Z0-9][A-Z0-9_-]{2,80}\.jpg")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        page = b"""<!doctype html><html><meta charset='utf-8'><title>Salva evidenza browser</title>
<form method='post' action='/save'><label>Nome <input name='filename' id='filename'></label>
<textarea name='image' id='image'></textarea><button type='submit'>Salva evidenza</button></form></html>"""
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
        if not 0 < length < 2_000_000:
            self.send_error(413)
            return
        try:
            form = parse_qs(self.rfile.read(length).decode("ascii"), strict_parsing=True)
            name = form["filename"][0]
            if not NAME_RE.fullmatch(name):
                raise ValueError("Invalid filename")
            data = base64.b64decode(form["image"][0], validate=True)
            if not data.startswith(b"\xff\xd8\xff"):
                raise ValueError("Expected JPEG")
            destination = SCREENSHOTS / name
            if destination.exists():
                raise ValueError("Evidence file already exists")
            destination.write_bytes(data)
            record = {
                "captured_saved_local": datetime.now().astimezone().isoformat(),
                "file": str(destination),
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
                "source": "CUA browser screenshot bytes, unmodified",
            }
            with LOG.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record, ensure_ascii=False) + "\n")
            result = f"Saved {name}: {len(data)} bytes SHA-256 {record['sha256']}".encode()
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
    HTTPServer(("127.0.0.1", 8001), Handler).serve_forever()
