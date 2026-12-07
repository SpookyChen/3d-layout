#!/usr/bin/env python3
"""Local server for the 3D layout pages, with layout auto-save to a file.

Serves the bundle folder like `python3 -m http.server`, and additionally accepts
`PUT /cabinet_layout.json` so editable_copy.html can write its auto-saved layout
to cabinet_layout.json next to the HTML. The previous file is kept as
cabinet_layout.json.bak. Only that one file can be written, the body must be a
layout JSON (version 1 or 2 with a `cabinets` object), and the server listens on
127.0.0.1 only.

Usage (from anywhere):  python3 tools/serve.py [port]          # default 8000
                        python3 tools/serve.py --lan [port]    # also reachable from an iPhone
                                                               # on the same Wi-Fi

--lan listens on all interfaces instead of 127.0.0.1 and prints the address to open on the
phone. Anyone on that network can then open the pages and write cabinet_layout.json (the
previous file is kept as .bak), so use it only on a network you trust.
"""
import http.server
import json
import os
import socket
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAYOUT_NAME = "cabinet_layout.json"
MAX_BYTES = 256 * 1024


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      ".webmanifest": "application/manifest+json", ".js": "text/javascript"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def end_headers(self):
        path = self.path.split("?")[0]
        if path == "/" + LAYOUT_NAME:
            self.send_header("Cache-Control", "no-store")
        elif path == "/sw.js":
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def _reply(self, code, message):
        body = json.dumps({"ok": code == 200, "message": message}, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_PUT(self):
        if self.path.split("?")[0] != "/" + LAYOUT_NAME:
            return self._reply(403, "only /" + LAYOUT_NAME + " can be written")
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = -1
        if not 0 < length <= MAX_BYTES:
            return self._reply(413, "bad or too large body")
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as err:
            return self._reply(400, f"invalid JSON: {err}")
        if not isinstance(data, dict) or data.get("version") not in (1, 2) or not isinstance(data.get("cabinets"), dict):
            return self._reply(400, "not a cabinet layout")
        dst = os.path.join(ROOT, LAYOUT_NAME)
        fd, tmp = tempfile.mkstemp(dir=ROOT, prefix=".layout-", suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        if os.path.exists(dst):
            os.replace(dst, dst + ".bak")
        os.replace(tmp, dst)
        return self._reply(200, "saved " + LAYOUT_NAME)


def lan_ip():
    """The address other devices on the Wi-Fi reach this Mac at (no packets are sent)."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.168.0.1", 9))
            return s.getsockname()[0]
        except OSError:
            return None


def main():
    args = sys.argv[1:]
    lan = "--lan" in args
    args = [a for a in args if a != "--lan"]
    port = int(args[0]) if args else 8000
    sys.stdout.reconfigure(line_buffering=True)   # show the address even when output goes to a log
    server = http.server.ThreadingHTTPServer(("0.0.0.0" if lan else "127.0.0.1", port), Handler)
    print(f"Serving {ROOT} at http://localhost:{port}/  (PUT /{LAYOUT_NAME} saves the layout)")
    if lan:
        ip = lan_ip()
        where = f"http://{ip}:{port}/editable_copy.html" if ip else f"http://<this Mac's IP>:{port}/editable_copy.html"
        print(f"iPhone on the same Wi-Fi: open {where} in Safari")
        print("Warning: anyone on this network can open the pages and overwrite " + LAYOUT_NAME)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
