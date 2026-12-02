"""suggest: Riggs's voice, a model on this machine first and the cloud
second, each given only what the bite served, each reply waiting on the
member's seal. A stand-in model server on 127.0.0.1 plays both tiers: it
answers in OpenAI's chat JSON and keeps what it was sent."""

from __future__ import annotations

import json
import socket
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import addons  # noqa: E402
from conftest import run  # noqa: E402

KERNEL = addons.WILLOW / "kernel.py"
Q = "what broke on the Harmon Ridge Run"


@pytest.fixture
def server():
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


def closed_port() -> str:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return f"http://127.0.0.1:{port}/v1"


def add(member, name, pol=None):
    """The member adds an allowed add-on, by their own seal (a test key)."""
    pol = pol or member["pol"]
    got = run(HERE / "addons.py", "add", name, "--box", member["box"], "--policy", pol,
              "--registrar", member["key"])  # fmt: skip
    assert got.returncode == 42, got.stderr
    subj = next(w for w in run(KERNEL, "out", "--box", member["box"]).stdout.split()
                if w.startswith("proposal:"))  # fmt: skip
    assert run(KERNEL, "seal", "--box", member["box"], subj).returncode == 0


def suggest(member, *argv):
    return run(HERE / "runtime.py", "suggest", "--box", member["box"], *argv, Q)


def test_a_model_on_this_machine_answers_first_in_riggs_s_voice(member, server):
    add(member, "local-model")
    got = suggest(member, "--local", server["url"])
    assert got.returncode == 0, got.stdout + got.stderr
    assert "## a model server on this machine" in got.stdout
    assert "waiting on your seal" in got.stdout and "## the cloud" not in got.stdout
    (req,) = server["sent"]
    system = req["messages"][0]["content"]
    assert system.startswith("# Riggs\n") and "Someone Always Stops" in system
    said = json.dumps(req["messages"])
    assert "The ferry broke down" in said, "the passage the bite served"
    assert "wren@example.com" not in said, "nothing the bite didn't serve"
    card = HERE / "personas" / "riggs.md"
    persona = addons.WILLOW / "adapters" / "stdlib" / "persona-card" / "persona_card.py"
    got = run(persona, "check", "--box", member["box"], "--from", card)
    assert got.returncode == 0 and got.stdout.startswith("same"), (
        "its hash on the record"
    )
    assert run(KERNEL, "verify", "--box", member["box"]).returncode == 0


def test_the_cloud_is_asked_only_when_named_and_let_in(member, server):
    add(member, "local-model")
    got = suggest(member, "--local", closed_port())
    assert got.returncode == 42 and "not asked: name it" in got.stdout
    got = suggest(member, "--local", closed_port(), "--cloud", server["url"],
                  "--model", "riggs-test")  # fmt: skip
    assert got.returncode == 2 and "registrar's --let" in got.stderr
    assert not server["sent"]
    let = member["tmp"] / "let.json"
    let.write_text(json.dumps({"let": {"openai-compatible": "Riggs, when no model "
                                       "runs on a member's machine"}}))  # fmt: skip
    pol = member["tmp"] / "cloud.json"
    got = run(HERE / "addons.py", "policy", "--to", pol, "--id", member["tmp"] / "keeper",
              "--org", "NASA", "--allow", "openai-compatible", "--let", let)  # fmt: skip
    assert got.returncode == 0, got.stderr
    add(member, "openai-compatible", pol)
    got = suggest(member, "--policy", pol, "--registrar", member["key"], "--local",
                  closed_port(), "--cloud", server["url"], "--model", "riggs-test")  # fmt: skip
    assert got.returncode == 0, got.stdout + got.stderr
    assert got.stdout.index("## a model server") < got.stdout.index("## the cloud")
    assert "waiting on your seal" in got.stdout and len(server["sent"]) == 1


def test_suggest_takes_its_flags_in_pairs_and_a_voice_that_is_there(member):
    for argv, why in ((["--cloud", "http://x"], "names its --model"),
                      (["--policy", "p"], "together, or neither"),
                      (["--voice", "/no/such.md"], "is not a file")):  # fmt: skip
        got = suggest(member, *argv)
        assert got.returncode == 2 and why in got.stderr, argv
    got = run(HERE / "runtime.py", "suggest", "--box", member["box"])
    assert got.returncode == 2 and "a question" in got.stderr
