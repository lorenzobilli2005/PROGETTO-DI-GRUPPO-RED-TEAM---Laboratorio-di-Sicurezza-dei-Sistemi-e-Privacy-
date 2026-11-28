"""One-shot localhost receiver for a browser screenshot captured by Codex CUA."""

import base64
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


OUTPUT = Path(r"C:\Cybersecurity-Project\05_Screenshots\ATT-001_01_CORS_browser.jpg")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        page = b"""<!doctype html><html><meta charset='utf-8'><title>Salva screenshot locale</title>
<form method='post' action='/save'><textarea name='image' id='image'></textarea>
<button type='submit'>Salva screenshot</button></form></html>"""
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
        if not 0 < length < 200_000:
            self.send_error(413)
            return
        from urllib.parse import parse_qs

        form = parse_qs(self.rfile.read(length).decode("ascii"), strict_parsing=True)
        data = base64.b64decode(form["image"][0], validate=True)
        if not data.startswith(b"\xff\xd8\xff"):
            self.send_error(415)
            return
        OUTPUT.write_bytes(data)
        digest = hashlib.sha256(data).hexdigest()
        result = f"Saved {OUTPUT.name}: {len(data)} bytes SHA-256 {digest}".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(result)))
        self.end_headers()
        self.wfile.write(result)

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8001), Handler).serve_forever()
