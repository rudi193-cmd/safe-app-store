"""A small archive in NASA's shape, made up here (no real member in it), and
a member's install laid from it by osier's runtime, for the tests that need
one. OSIER names osier's git (house_check sets it)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
OSIER = Path(os.environ.get("OSIER", HERE.parents[3] / "osier"))
sys.path.insert(0, str(OSIER))
import addons  # noqa: E402

NOTE = {"name": "Larkfield Ramble", "year": 2019,
        "notes": "Held in Larkfield, organized by Wren Halloway. Write to wren@example.com"}  # fmt: skip


def make_archive(a: Path) -> Path:
    """data/ (the rally records, and a photo list never mirrored) and web/
    (a page whose script holds a rally note, and the map's points)."""
    (a / "data" / "rallies").mkdir(parents=True)
    rally = {"title": "Harmon Ridge Run", "city": "Harmon Ridge", "year": 2004,
             "notable_facts": ["The ferry broke down on the way."]}  # fmt: skip
    (a / "data" / "rallies" / "harmon-ridge-run.json").write_text(json.dumps(rally))
    (a / "data" / "photos.json").write_text(json.dumps([{"photo": "ferry"}]))
    (a / "web" / "data").mkdir(parents=True)
    page = ("<html><body><h1>Rallies</h1><script>window._RALLY_DATA = "
            + json.dumps([NOTE]) + ";</script></body></html>\n")  # fmt: skip
    (a / "web" / "rallies.html").write_text(page)
    geo = [
        {"name": "Harmon Ridge Run", "city": "Harmon Ridge", "lat": 44.1, "lng": -71.2}
    ]
    (a / "web" / "data" / "geo.json").write_text(json.dumps(geo))
    (a / "web" / "data" / "search_index.json").write_text('["ferry"]')
    return a


def run(*argv) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *map(str, argv)], capture_output=True,
                          text=True, stdin=subprocess.DEVNULL)  # fmt: skip


@pytest.fixture
def member(tmp_path):
    """A keeper's signed policy, and a member's install laid from the archive."""
    share = addons.WILLOW / "adapters" / "stdlib" / "share" / "share.py"
    key = run(share, "id", "--to", tmp_path / "keeper").stdout.split()[0]
    pol = tmp_path / "policy.json"
    got = run(OSIER / "addons.py", "policy", "--to", pol, "--id", tmp_path / "keeper",
              "--org", "NASA", "--base", HERE / "base.json")  # fmt: skip
    assert got.returncode == 0, got.stderr
    archive = make_archive(tmp_path / "nasa")
    box = tmp_path / "boxes" / "sam"
    box.parent.mkdir()
    got = run(OSIER / "runtime.py", "start", "--box", box, "--key", tmp_path / "sam.key",
              "--archive", archive, "--policy", pol, "--registrar", key)  # fmt: skip
    assert got.returncode == 0, got.stderr
    return {"tmp": tmp_path, "box": box, "pol": pol, "key": key, "archive": archive,
            "out": got.stdout}  # fmt: skip


@pytest.fixture
def server():
    """A stand-in model server on 127.0.0.1, in OpenAI's chat JSON: it
    answers each the same and keeps what it was sent."""
    sent: list[dict] = []

    class Model(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def reply(self, doc: dict) -> None:
            body = json.dumps(doc).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            self.reply({"data": [{"id": "riggs-test"}]})

        def do_POST(self):
            n = int(self.headers.get("Content-Length", 0))
            sent.append(json.loads(self.rfile.read(n)))
            text = "The ferry broke down on the way [1]. Who stopped for you?"
            self.reply(
                {"choices": [{"message": {"role": "assistant", "content": text}}]}
            )

    httpd = HTTPServer(("127.0.0.1", 0), Model)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield {"url": f"http://127.0.0.1:{httpd.server_port}/v1", "sent": sent}
    httpd.shutdown()
