"""A deliberately reachable HTTP fixture, not a real remote service."""
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        m = re.fullmatch(r"/case/([A-Z][0-9]{2})/([a-z0-9-]+)", self.path)
        if self.path == "/health":
            body = b"ready"
        elif m and m[1][0] in "AU":
            case, run = m.groups()
            print(json.dumps({"event":"receipt","case":case,"run":run}), flush=True)
            body = json.dumps({"case":case,"run":run}).encode()
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8080), Handler)
    print(json.dumps({"event":"ready"}), flush=True)
    server.serve_forever()
