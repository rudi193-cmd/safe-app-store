"""The Nightstand as an osier house with no archive: the box is the
nightstand, worked through osier's run by Willow's own nightstand add-on;
the app's own nightstand moved over by the lines move_to_box.py prints; and
a checked backup, which the app never had."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import APP, HERE, REPO, rt, run  # noqa: E402


def ns(sleeper, *argv) -> subprocess.CompletedProcess:
    return rt("run", "--box", sleeper["box"], "nightstand", *argv)


def test_the_house_is_empty_and_start_takes_no_archive(sleeper, tmp_path):
    assert json.loads(sleeper["pol"].read_text())["house"] == {}
    got = rt("start", "--box", tmp_path / "b", "--key", tmp_path / "k", "--archive",
             tmp_path, "--policy", sleeper["pol"], "--registrar", sleeper["key"])  # fmt: skip
    assert got.returncode == 2 and "has no mirror" in got.stderr
    assert "run --box" in sleeper["out"] and "nightstand" in sleeper["out"]


def test_set_down_at_night_and_one_bite_in_the_morning(sleeper):
    assert (
        ns(sleeper, "down", "--weight", "heavy", "sort out the tax return").returncode
        == 0
    )
    assert ns(sleeper, "down", "--weight", "light", "water the ferns").returncode == 0
    got = ns(sleeper, "one")
    assert got.returncode == 0 and "water the ferns" in got.stdout, (
        got.stdout + got.stderr
    )
    assert ns(sleeper, "pick", "one").returncode == 2, "a pick-up needs its bite"
    got = ns(sleeper, "pick", "one", "fill the watering can")
    assert got.returncode == 0, got.stdout + got.stderr
    show = ns(sleeper, "show").stdout
    assert "in hand" in show and "bite: fill the watering can" in show
    assert "sort out the tax return" in show
    assert ns(sleeper, "check").returncode == 0


def test_nothing_is_deleted(sleeper):
    ns(sleeper, "down", "a thing")
    assert ns(sleeper, "delete", "1").returncode == 2
    got = ns(sleeper, "show")
    row = next(ln.split()[0] for ln in got.stdout.splitlines() if "a thing" in ln)
    assert ns(sleeper, "archive", row).returncode == 0
    assert "a thing" not in ns(sleeper, "show").stdout
    assert "a thing" in ns(sleeper, "show", "--all").stdout


def test_the_app_s_nightstand_moves_over_by_the_lines_it_prints(sleeper, tmp_path):
    db = tmp_path / "nightstand.db"
    env = {**os.environ, "NIGHTSTAND_DB": str(db),
           "PYTHONPATH": os.pathsep.join([str(APP), str(REPO / "libs" / "vault-paths" / "src")])}  # fmt: skip
    made = run("-c", "import nightstand_db as n; n.set_down('ring the dentist', 'light'); "
               "d = n.set_down('return the library book'); n.pick_up(d); n.mark_done(d); "
               "t = n.set_down('the shed roof', 'heavy'); n.pick_up(t, 'buy felt')",
               env=env)  # fmt: skip
    assert made.returncode == 0, made.stderr
    got = run(APP / "move_to_box.py", "--box", sleeper["box"], "--db", db, "--osier",
              Path(os.environ.get("OSIER", REPO.parent / "osier")), env=env)  # fmt: skip
    assert got.returncode == 0, got.stderr
    assert (
        "2 thing(s) on your nightstand" in got.stdout
        and "1 done or archived" in got.stdout
    )
    assert "its bite: buy felt" in got.stdout
    for line in got.stdout.splitlines():
        if not line.startswith("#"):
            assert subprocess.run(line, shell=True, capture_output=True).returncode == 0
    show = ns(sleeper, "show").stdout
    assert "ring the dentist" in show and "the shed roof" in show
    assert "library book" not in show


def test_backup_keeps_what_was_carried(sleeper, tmp_path):
    ns(sleeper, "down", "a heavy thing")
    to = tmp_path / "usb"
    to.mkdir()
    got = rt("backup", "--box", sleeper["box"], "--to", to)
    assert got.returncode == 0, got.stdout + got.stderr
    assert list(to.glob("*.zip"))


def test_the_base_has_a_reason_each_and_no_add_on_twice():
    doc = json.loads((HERE / "nightstand.json").read_text())
    for part in ("base", "allow"):
        assert all(r.strip().endswith(".") for r in doc[part].values())
    assert not set(doc["base"]) & set(doc["allow"])
