"""INT-1: the REST API answers a malformed request body with 400 (defect D-03).

Starts web_app's handler on a free loopback port. Only malformed bodies are
sent, so no model call or data store access happens.
"""

import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

import web_app


@pytest.fixture(scope="module")
def base_url():
    server = ThreadingHTTPServer(("127.0.0.1", 0), web_app.DriverRequestHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


def post(url, raw: bytes):
    request = urllib.request.Request(url, raw, {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        return error.code, json.load(error)


@pytest.mark.parametrize("path, body", [
    ("/api/interpret", {}),
    ("/api/interpret", {"message": 7}),
    ("/api/interpret", ["a list"]),
    ("/api/confirm", {}),
    ("/api/confirm", {"trip_request": "Duffield Hall"}),
    ("/api/confirm", ["a list"]),
])
def test_missing_or_wrong_type_field_gets_400(base_url, path, body):
    status, payload = post(base_url + path, json.dumps(body).encode())
    assert status == 400
    assert "error" in payload


def test_invalid_json_gets_400(base_url):
    status, payload = post(base_url + "/api/confirm", b"{not json")
    assert status == 400
    assert "error" in payload
