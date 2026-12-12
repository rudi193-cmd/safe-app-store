"""A person's nightstand box laid by osier's runtime from the house's
policy, with no archive: the box is the nightstand. OSIER names osier's git
(house_check sets it)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
APP, REPO = HERE.parent, HERE.parents[2]
OSIER = Path(os.environ.get("OSIER", REPO.parent / "osier"))
sys.path.insert(0, str(OSIER))
import addons  # noqa: E402


def run(*argv, cwd=None, env=None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *map(str, argv)], capture_output=True,
                          text=True, stdin=subprocess.DEVNULL, cwd=cwd, env=env)  # fmt: skip


def rt(*argv, cwd=None) -> subprocess.CompletedProcess:
    return run(OSIER / "runtime.py", *argv, cwd=cwd)


@pytest.fixture
def sleeper(tmp_path):
    share = addons.WILLOW / "adapters" / "stdlib" / "share" / "share.py"
    key = run(share, "id", "--to", tmp_path / "registrar").stdout.split()[0]
    pol = tmp_path / "policy.json"
    got = run(OSIER / "addons.py", "policy", "--to", pol, "--id", tmp_path / "registrar",
              "--org", "The Nightstand", "--base", HERE / "nightstand.json")  # fmt: skip
    assert got.returncode == 0, got.stderr
    box = tmp_path / "boxes" / "noor"
    box.parent.mkdir()
    got = rt("start", "--box", box, "--key", tmp_path / "noor.key", "--policy", pol,
             "--registrar", key)  # fmt: skip
    assert got.returncode == 0, got.stderr
    return {"tmp": tmp_path, "box": box, "pol": pol, "key": key, "out": got.stdout}
