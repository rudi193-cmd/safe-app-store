"""The demo Acorn family (fictional, the app's own `demo load`), exported by
the Squirrel's export_all into a throwaway home, a registrar's policy of
squirrel.json, and a keeper's install laid from the export by osier's
runtime. OSIER names osier's git (house_check sets it)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

RUNTIME = Path(__file__).resolve().parents[1]
APP = RUNTIME.parent
OSIER = Path(os.environ.get("OSIER", APP.parents[2] / "osier"))
sys.path.insert(0, str(OSIER))
import addons  # noqa: E402

SHARE = addons.WILLOW / "adapters" / "stdlib" / "share" / "share.py"
DEMO = """
import db, sap.core.gate as g
from responder.commands.demo import cmd_demo
c = db.get_connection()
with g.actor("journal"):
    cmd_demo(c, ["load"])
db.release_connection(c)
"""


def run(*argv, env=None, cwd=None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *map(str, argv)], capture_output=True,
                          text=True, stdin=subprocess.DEVNULL, env=env, cwd=cwd)  # fmt: skip


def squirrel_env(tmp: Path) -> dict:
    """A throwaway Squirrel home: its db, gate ledger, receipts and gaps."""
    return {**os.environ, "SQUIRREL_HOME": str(tmp / "home"),
            "SQUIRREL_GATE_DIR": str(tmp / "gate"), "SQUIRREL_RECEIPT_DB": str(tmp / "r.db"),
            "SQUIRREL_GAPS_DB": str(tmp / "g.db"), "SQUIRREL_SKIP_SEED": "1"}  # fmt: skip


def export(tmp: Path, journal: str | None = None) -> Path:
    env = squirrel_env(tmp)
    got = run("-c", DEMO, env=env, cwd=APP)
    assert got.returncode == 0, got.stderr
    if journal is not None:
        (tmp / "Squirrel.md").write_text(journal)
    got = run(APP / "export_all.py", "--to", tmp / "export", "--journal",
              tmp / "Squirrel.md", env=env, cwd=APP)  # fmt: skip
    assert got.returncode == 0, got.stderr
    return tmp / "export"


@pytest.fixture
def keeper(tmp_path):
    key = run(SHARE, "id", "--to", tmp_path / "registrar").stdout.split()[0]
    pol = tmp_path / "policy.json"
    got = run(OSIER / "addons.py", "policy", "--to", pol, "--id", tmp_path / "registrar",
              "--org", "The Acorns", "--base", RUNTIME / "squirrel.json",
              "--allow", "local-model")  # fmt: skip
    assert got.returncode == 0, got.stderr
    archive = export(tmp_path, "Aunt Fern said Hazel kept bees behind the "
                               "Cedar Grove schoolhouse.\n")  # fmt: skip
    box = tmp_path / "boxes" / "keeper"
    box.parent.mkdir()
    got = run(OSIER / "runtime.py", "start", "--box", box, "--key", tmp_path / "k.key",
              "--archive", archive, "--policy", pol, "--registrar", key)  # fmt: skip
    assert got.returncode == 0, got.stderr
    return {"tmp": tmp_path, "box": box, "pol": pol, "key": key, "archive": archive,
            "out": got.stdout}  # fmt: skip


def ask(keeper, question: str) -> dict:
    got = run(OSIER / "runtime.py", "ask", "--box", keeper["box"], question)
    assert got.returncode in (0, 42), got.stderr
    return json.loads(got.stdout)
