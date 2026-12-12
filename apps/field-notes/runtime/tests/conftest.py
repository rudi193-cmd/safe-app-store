"""A person's notebook made up here (no real person's notes in it), in the
Field Notes TUI's own table, exported by the app's export_notes.py, and
their install laid from the export by osier's runtime. OSIER names osier's
git (house_check sets it)."""

from __future__ import annotations

import json
import os
import sqlite3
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

sys.path.insert(0, str(APP))
import export_notes  # noqa: E402

YEAR = 365 * 86400


def run(*argv, cwd=None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *map(str, argv)], capture_output=True,
                          text=True, stdin=subprocess.DEVNULL, cwd=cwd)  # fmt: skip


def rt(*argv, cwd=None) -> subprocess.CompletedProcess:
    return run(OSIER / "runtime.py", *argv, cwd=cwd)


def write(db: Path, title: str, body: str, when: int) -> int:
    """A note, as the TUI's save_note writes one."""
    conn = sqlite3.connect(db)
    conn.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY AUTOINCREMENT,"
                 " title TEXT NOT NULL DEFAULT 'Untitled', body TEXT NOT NULL DEFAULT '',"
                 " created INTEGER NOT NULL, updated INTEGER NOT NULL)")  # fmt: skip
    cur = conn.execute("INSERT INTO notes (title, body, created, updated) VALUES (?,?,?,?)",
                       (title, body, when, when))  # fmt: skip
    conn.commit()
    conn.close()
    return cur.lastrowid


@pytest.fixture
def writer(tmp_path):
    db = tmp_path / "field-notes.db"
    now = int(time.time())
    write(db, "The heron at the weir",
          "A grey heron stood an hour below the Copperbeck weir and caught nothing.",
          now - YEAR)  # fmt: skip
    write(
        db, "Bus 12", "The driver waited for a man running with a cello.", now - 86400
    )
    out = tmp_path / "notebook"
    export_notes.export(db, out)
    share = addons.WILLOW / "adapters" / "stdlib" / "share" / "share.py"
    key = run(share, "id", "--to", tmp_path / "registrar").stdout.split()[0]
    pol = tmp_path / "policy.json"
    got = run(OSIER / "addons.py", "policy", "--to", pol, "--id", tmp_path / "registrar",
              "--org", "Field Notes", "--base", HERE / "notebook.json")  # fmt: skip
    assert got.returncode == 0, got.stderr
    box = tmp_path / "boxes" / "ash"
    box.parent.mkdir()
    got = rt("start", "--box", box, "--key", tmp_path / "ash.key", "--archive", out,
             "--policy", pol, "--registrar", key)  # fmt: skip
    assert got.returncode == 0, got.stderr
    return {"tmp": tmp_path, "db": db, "out": out, "box": box, "pol": pol, "key": key}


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
            self.reply({"data": [{"id": "hanz-test"}]})

        def do_POST(self):
            n = int(self.headers.get("Content-Length", 0))
            sent.append(json.loads(self.rfile.read(n)))
            text = "How long did the man with the cello have to run?"
            self.reply(
                {"choices": [{"message": {"role": "assistant", "content": text}}]}
            )

    httpd = HTTPServer(("127.0.0.1", 0), Model)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield {"url": f"http://127.0.0.1:{httpd.server_port}/v1", "sent": sent}
    httpd.shutdown()
