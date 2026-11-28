"""Receive one raw CDP HTTP record over loopback without printing credentials."""

import hashlib
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs


ROOT = Path(r"C:\Cybersecurity-Project")
OUTPUT = ROOT / "06_Logs_Output" / "_private" / "MAN-001-ui-login-cdp.json"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        page = b"""<!doctype html><html><meta charset='utf-8'><title>Salva prova HTTP locale</title>
<form method='post' action='/save'><textarea name='payload' id='payload'></textarea>
<button type='submit'>Salva prova HTTP</button></form></html>"""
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
        if not 0 < length < 100_000 or OUTPUT.exists():
            self.send_error(409)
            return
        try:
            data = parse_qs(self.rfile.read(length).decode("utf-8"), strict_parsing=True)["payload"][0]
            document = json.loads(data)
            if document.get("request", {}).get("url") != "http://127.0.0.1:3000/rest/user/login":
                raise ValueError("Unexpected target")
            OUTPUT.parent.mkdir(parents=True, exist_ok=True)
            raw = (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
            OUTPUT.write_bytes(raw)
            result = f"Saved raw HTTP evidence: {len(raw)} bytes SHA-256 {hashlib.sha256(raw).hexdigest()}".encode()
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
