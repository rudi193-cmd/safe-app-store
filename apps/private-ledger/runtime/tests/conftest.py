"""A person's ledger made up here (no real person's money in it), written by
Private Ledger's own LedgerDB, exported by its statements.py, and their
install laid from the export by osier's runtime. OSIER names osier's git
(house_check sets it)."""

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
APP, REPO = HERE.parent, HERE.parents[2]
OSIER = Path(os.environ.get("OSIER", REPO.parent / "osier"))
sys.path.insert(0, str(OSIER))
import addons  # noqa: E402

for p in (APP / "src", REPO / "libs" / "vault-paths" / "src"):
    sys.path.insert(0, str(p))
from private_ledger.db import LedgerDB  # noqa: E402
from private_ledger.schema import init_ledger  # noqa: E402
from private_ledger.statements import export  # noqa: E402


def run(*argv, cwd=None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *map(str, argv)], capture_output=True,
                          text=True, stdin=subprocess.DEVNULL, cwd=cwd)  # fmt: skip


def rt(*argv, cwd=None) -> subprocess.CompletedProcess:
    return run(OSIER / "runtime.py", *argv, cwd=cwd)


@pytest.fixture
def holder(tmp_path):
    db = tmp_path / "private-ledger.db"
    init_ledger(str(db))
    led = LedgerDB(str(db))
    led.add_account("Main Checking", "checking", 0.0)
    acct = led.get_accounts()[0]["id"]
    for day, amount, what, cat in [
        ("2026-09-12", -15.99, "STREAMFLIX MONTHLY", "Entertainment"),
        ("2026-10-01", 2000.0, "ACME PAYROLL", "Income"),
        ("2026-10-04", -310.0, "GREENGROCER", "Food & Dining"),
        ("2026-10-12", -15.99, "STREAMFLIX MONTHLY", "Entertainment"),
        ("2026-11-01", 2000.0, "ACME PAYROLL", "Income"),
        ("2026-11-03", -455.10, "GREENGROCER", "Food & Dining"),
        ("2026-11-12", -15.99, "STREAMFLIX MONTHLY", "Entertainment"),
    ]:
        led.add_transaction(acct, day, amount, what, cat)
    out = tmp_path / "money"
    export(db, out)
    share = addons.WILLOW / "adapters" / "stdlib" / "share" / "share.py"
    key = run(share, "id", "--to", tmp_path / "registrar").stdout.split()[0]
    pol = tmp_path / "policy.json"
    got = run(OSIER / "addons.py", "policy", "--to", pol, "--id", tmp_path / "registrar",
              "--org", "Private Ledger", "--base", HERE / "ledger.json")  # fmt: skip
    assert got.returncode == 0, got.stderr
    box = tmp_path / "boxes" / "rui"
    box.parent.mkdir()
    got = rt("start", "--box", box, "--key", tmp_path / "rui.key", "--archive", out,
             "--policy", pol, "--registrar", key)  # fmt: skip
    assert got.returncode == 0, got.stderr
    return {"tmp": tmp_path, "db": db, "led": led, "acct": acct, "out": out,
            "box": box, "pol": pol, "key": key}  # fmt: skip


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
            self.reply({"data": [{"id": "ledger-test"}]})

        def do_POST(self):
            n = int(self.headers.get("Content-Length", 0))
            sent.append(json.loads(self.rfile.read(n)))
            text = "What were the extra trips to the greengrocer for?"
            self.reply(
                {"choices": [{"message": {"role": "assistant", "content": text}}]}
            )

    httpd = HTTPServer(("127.0.0.1", 0), Model)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield {"url": f"http://127.0.0.1:{httpd.server_port}/v1", "sent": sent}
    httpd.shutdown()
