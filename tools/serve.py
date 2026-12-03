#!/usr/bin/env python3
"""Local server for the 3D layout pages, with layout auto-save to a file.

Serves the bundle folder like `python3 -m http.server`, and additionally accepts
`PUT /cabinet_layout.json` so editable_copy.html can write its auto-saved layout
to cabinet_layout.json next to the HTML. The previous file is kept as
cabinet_layout.json.bak. Only that one file can be written, the body must be a
layout JSON (version 1 or 2 with a `cabinets` object), and the server listens on
127.0.0.1 only.

Usage (from anywhere):  python3 tools/serve.py [port]      # default 8000
"""
import http.server
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAYOUT_NAME = "cabinet_layout.json"
MAX_BYTES = 256 * 1024


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def end_headers(self):
        if self.path.split("?")[0] == "/" + LAYOUT_NAME:
            self.send_header("Cache-Control", "no-store")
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


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Serving {ROOT} at http://localhost:{port}/  (PUT /{LAYOUT_NAME} saves the layout)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
