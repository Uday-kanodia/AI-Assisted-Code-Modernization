# pitwall_server.py
"""Tiny local web server for PitWall. Run: python pitwall_server.py  then open http://localhost:8765"""

import json
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from pitwall import PitWall

PORT = 8765
PAGE = Path(__file__).with_name("pitwall.html")
WALL = PitWall()


class Handler(BaseHTTPRequestHandler):
    """Serves the one-page dashboard and its JSON API."""

    def _send(self, body: bytes, content_type: str, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, data: dict, status: int = 200) -> None:
        self._send(json.dumps(data).encode(), "application/json", status)

    def do_GET(self) -> None:  # noqa: N802 (name fixed by BaseHTTPRequestHandler)
        """Route /, /api/fleet and /api/what-if."""
        url = urlparse(self.path)
        query = parse_qs(url.query)
        if url.path == "/":
            if PAGE.exists():
                self._send(PAGE.read_bytes(), "text/html; charset=utf-8")
            else:
                self._send(b"PitWall API is running. Try /api/fleet", "text/plain")
        elif url.path == "/api/fleet":
            rows = WALL.cars()
            self._json({"summary": WALL.summary(rows), "cars": rows})
        elif url.path == "/api/what-if":
            try:
                self._json(WALL.what_if(query["id"][0], int(query["km"][0])))
            except (KeyError, IndexError, ValueError):
                self._json({"error": "need a known id and a whole-number km"}, 400)
        else:
            self._json({"error": "not found"}, 404)

    def log_message(self, format: str, *args) -> None:
        """Keep the console quiet."""


def main() -> None:
    """Start the server and open the browser."""
    server = HTTPServer(("127.0.0.1", PORT), Handler)
    print(f"PitWall running at http://localhost:{PORT}  (Ctrl+C to stop)")
    webbrowser.open(f"http://localhost:{PORT}")
    server.serve_forever()


if __name__ == "__main__":
    main()
