"""A family's recipes made up here (no real family in them), written by
kitchen-pudding's own RecipeStore, and a keeper's install laid from them by
osier's runtime. OSIER names osier's git (house_check sets it)."""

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

sys.path.insert(0, str(APP))  # kitchen-pudding's own store
from kitchen_pudding.models import Ingredient, Recipe  # noqa: E402
from kitchen_pudding.store import RecipeStore  # noqa: E402

BREAD = Recipe(
    id="gran-bread",
    title="Gran Ottley's soda bread",
    ingredients=(
        Ingredient("flour", "4", "cups", "measured"),
        Ingredient("buttermilk", "1.5", "cups", "fitted", "by the look of it"),
        Ingredient("salt", "1", "pinch", "assumed", "card says 'some'"),
    ),
    steps=("mix dry", "add buttermilk until it looks right", "bake hot"),
    tags=("bread", "gran"),
)


def run(*argv, cwd=None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *map(str, argv)], capture_output=True,
                          text=True, stdin=subprocess.DEVNULL, cwd=cwd)  # fmt: skip


def rt(*argv, cwd=None) -> subprocess.CompletedProcess:
    return run(OSIER / "runtime.py", *argv, cwd=cwd)


@pytest.fixture
def kitchen(tmp_path):
    """The store, with Gran's bread and Aunt Mae's correction of its salt."""
    store = RecipeStore(tmp_path / "store")
    store.add(BREAD)
    store.correct("gran-bread", 2, "qty", "1", "a teaspoon: Aunt Mae watched her")
    return {"folder": tmp_path / "store", "store": store}


@pytest.fixture
def keeper(tmp_path, kitchen):
    """A signed policy of the house, and a keeper's install from the store."""
    share = addons.WILLOW / "adapters" / "stdlib" / "share" / "share.py"
    key = run(share, "id", "--to", tmp_path / "registrar").stdout.split()[0]
    pol = tmp_path / "policy.json"
    got = run(OSIER / "addons.py", "policy", "--to", pol, "--id", tmp_path / "registrar",
              "--org", "The Ottleys", "--base", HERE / "kitchen.json")  # fmt: skip
    assert got.returncode == 0, got.stderr
    box = tmp_path / "boxes" / "jo"
    box.parent.mkdir()
    got = rt("start", "--box", box, "--key", tmp_path / "jo.key", "--archive",
             kitchen["folder"], "--policy", pol, "--registrar", key)  # fmt: skip
    assert got.returncode == 0, got.stderr
    return {**kitchen, "tmp": tmp_path, "box": box, "pol": pol, "key": key,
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
            self.reply({"data": [{"id": "hob-test"}]})

        def do_POST(self):
            n = int(self.headers.get("Content-Length", 0))
            sent.append(json.loads(self.rfile.read(n)))
            text = "What does the dough feel like when there is enough buttermilk?"
            self.reply(
                {"choices": [{"message": {"role": "assistant", "content": text}}]}
            )

    httpd = HTTPServer(("127.0.0.1", 0), Model)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield {"url": f"http://127.0.0.1:{httpd.server_port}/v1", "sent": sent}
    httpd.shutdown()
