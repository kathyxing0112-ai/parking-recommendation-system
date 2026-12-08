"""Chapter 14, NFR.1: expected primary and backup lots, computed outside the web server.

NFR.1 counts a browser request only if the page shows the correct primary and
backup recommendations. The expected pair cannot be fixed days in advance:
the measurement requests arrive "now + N minutes" and the simulated feed
changes every 5 minutes. So the rule, committed before the rerun, is:

    the expected pair is what smart_parking_service.find_suitable_parking
    returns for the same confirmed trip, called in this separate process
    immediately before the browser sends the request.

This process has its own data store, filled from the seeded simulator, so it
does not share state with the web server. It checks that the page shows what
the system decides for that input; whether the ranking itself is right is
verified under 1.4.4 and SR-13.

Run next to web_app.py, then use scripts/ch14_browser_loggers.js:
    python scripts/ch14_nfr1_oracle.py        # listens on 127.0.0.1:8001
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import smart_parking_service as service  # noqa: E402

PORT = 8001


class Oracle(BaseHTTPRequestHandler):
    def do_OPTIONS(self) -> None:
        self._send(204, b"")

    def do_POST(self) -> None:
        trip = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        result = service.find_suitable_parking(trip)
        ids = [o["lot_id"] for o in result.get("ranked_options", [])]
        body = {"expected_primary": ids[0] if ids else "", "expected_backup": ids[1] if len(ids) > 1 else "",
                "status": result.get("status")}
        self._send(200, json.dumps(body).encode())

    def _send(self, status: int, content: bytes) -> None:
        self.send_response(status)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, format: str, *args) -> None:
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", PORT), Oracle).serve_forever()
