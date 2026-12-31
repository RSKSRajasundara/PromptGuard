"""Run a local dashboard and a JSON API using Python's standard library."""
import json
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from scanner import analyze

WEB = Path(__file__).resolve().parent / "web"
PORT = 8000


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def json_reply(self, status, data):
        self.reply(status, json.dumps(data).encode(), "application/json")

    def do_GET(self):
        routes = {"/": ("index.html", "text/html; charset=utf-8"),
                  "/style.css": ("style.css", "text/css; charset=utf-8"),
                  "/app.js": ("app.js", "text/javascript; charset=utf-8")}
        if self.path not in routes:
            self.json_reply(404, {"error": "Not found"})
            return
        name, kind = routes[self.path]
        self.reply(200, (WEB / name).read_bytes(), kind)

    def do_POST(self):
        if self.path != "/api/analyze":
            self.json_reply(404, {"error": "Not found"})
            return
        if self.headers.get_content_type() != "application/json":
            self.json_reply(415, {"error": "Expected application/json"})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 65536:
                raise ValueError("Invalid request size.")
            body = json.loads(self.rfile.read(size))
            if not isinstance(body, dict):
                raise ValueError("Expected a JSON object.")
            result = analyze(body.get("prompt"))
        except (ValueError, UnicodeError) as exc:
            self.json_reply(400, {"error": str(exc)})
            return
        self.json_reply(200, result)

    def log_message(self, format, *args):
        # Do not write submitted prompts to the terminal.
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"PromptGuard running at http://127.0.0.1:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping PromptGuard.")
    finally:
        server.server_close()
