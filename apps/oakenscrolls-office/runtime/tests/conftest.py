"""A person's ledger made up here (no real person's calls in it), written by
the office's own office_db, and their Office install laid from it by osier's
runtime. OSIER names osier's git (house_check sets it)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
APP, REPO = HERE.parent, HERE.parents[2]
OSIER = Path(os.environ.get("OSIER", REPO.parent / "osier"))
sys.path.insert(0, str(OSIER))
import addons  # noqa: E402

for p in (APP, REPO / "libs" / "vault-paths" / "src"):  # the office's own ledger
    sys.path.insert(0, str(p))
DAY = 86400


def run(*argv, cwd=None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *map(str, argv)], capture_output=True,
                          text=True, stdin=subprocess.DEVNULL, cwd=cwd)  # fmt: skip


def rt(*argv, cwd=None) -> subprocess.CompletedProcess:
    return run(OSIER / "runtime.py", *argv, cwd=cwd)


@pytest.fixture
def office(tmp_path, monkeypatch):
    """office_db writing to a ledger in tmp: a hit revised up, a miss with
    its note, and one open claim falling due in three days."""
    folder = tmp_path / "store"
    monkeypatch.setenv("OAKENSCROLL_DB", str(folder / "office.db"))
    import office_db

    hit = office_db.state_claim("The Copperbeck footbridge reopens before the "
                                "spring fair", 0.7, tags=("town",))  # fmt: skip
    office_db.revise(hit, 0.8)
    office_db.resolve(hit, True, note="reopened on the Thursday")
    miss = office_db.state_claim("The Mill Lane bakery keeps its Sunday hours", 0.9)
    office_db.resolve(miss, False, note="closed Sundays from March")
    office_db.state_claim("The allotment waiting list moves this season", 0.6,
                          due=int(time.time()) + 3 * DAY, tags=("garden",))  # fmt: skip
    return {"folder": folder, "db": office_db}


@pytest.fixture
def person(tmp_path, office):
    """A signed policy of the house, and the person's install from their ledger."""
    share = addons.WILLOW / "adapters" / "stdlib" / "share" / "share.py"
    key = run(share, "id", "--to", tmp_path / "keeper").stdout.split()[0]
    pol = tmp_path / "policy.json"
    got = run(OSIER / "addons.py", "policy", "--to", pol, "--id", tmp_path / "keeper",
              "--org", "Oakenscroll's Office", "--base", HERE / "office.json")  # fmt: skip
    assert got.returncode == 0, got.stderr
    box = tmp_path / "boxes" / "ira"
    box.parent.mkdir()
    got = rt("start", "--box", box, "--key", tmp_path / "ira.key", "--archive",
             office["folder"], "--policy", pol, "--registrar", key)  # fmt: skip
    assert got.returncode == 0, got.stderr
    return {**office, "tmp": tmp_path, "box": box, "pol": pol, "key": key,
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
            self.reply({"data": [{"id": "oakenscroll-test"}]})

        def do_POST(self):
            n = int(self.headers.get("Content-Length", 0))
            sent.append(json.loads(self.rfile.read(n)))
            text = "What did you know of the bakery's lease when you said 90%?"
            self.reply(
                {"choices": [{"message": {"role": "assistant", "content": text}}]}
            )

    httpd = HTTPServer(("127.0.0.1", 0), Model)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield {"url": f"http://127.0.0.1:{httpd.server_port}/v1", "sent": sent}
    httpd.shutdown()
