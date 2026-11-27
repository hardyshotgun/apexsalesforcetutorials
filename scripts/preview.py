#!/usr/bin/env python3
"""Build the site and serve it at http://localhost:8000.

Works from any folder:  python3 ~/apexsalesforcetutorials/scripts/preview.py
Stop it with Ctrl+C.
"""
import functools
import http.server
import subprocess
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "_site"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000

subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py")], check=True)


class Handler(http.server.SimpleHTTPRequestHandler):
    def send_error(self, code, message=None, explain=None):
        # Serve the site's own 404 page, like GitHub Pages does
        if code == 404 and (SITE / "404.html").exists():
            body = (SITE / "404.html").read_bytes()
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().send_error(code, message, explain)

    def log_message(self, fmt, *args):
        pass


handler = functools.partial(Handler, directory=str(SITE))
try:
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
except OSError:
    sys.exit(f"Port {PORT} is busy. Try: python3 {Path(__file__)} {PORT + 1}")

url = f"http://localhost:{PORT}/"
print(f"Preview running at {url}  (Ctrl+C to stop)")
webbrowser.open(url)
try:
    server.serve_forever()
except KeyboardInterrupt:
    print("\nStopped.")
