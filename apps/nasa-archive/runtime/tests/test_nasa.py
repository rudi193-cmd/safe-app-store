"""NASA as an osier house: the archive mirrored in at start (the rally
records and the hand-written notes, never the photos), asked, its map's
points withheld by privacy, and Riggs asking NASA's questions."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import HERE, OSIER, addons, run  # noqa: E402

SAID = ("My first was a scooter I bought off a neighbour. "
        "It broke down on the Harmon Ridge Run, at the ferry.")  # fmt: skip


def rt(*argv, cwd=None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(OSIER / "runtime.py"), *map(str, argv)],
                          capture_output=True, text=True, cwd=cwd,
                          stdin=subprocess.DEVNULL)  # fmt: skip


def test_the_house_is_signed_in_with_riggs_and_nasa_s_questions(member):
    house = json.loads(member["pol"].read_text())["house"]
    assert house["mirror"]["into"] == "nasa-archive"
    assert house["voice"]["text"] == (HERE / "personas" / "riggs.md").read_text()
    assert house["questions"]["text"] == (HERE / "questions.txt").read_text()
    assert "scootering scene" in house["interviewer"]


def test_start_mirrors_the_records_and_the_notes_not_the_photos(member):
    mirror = member["box"].with_name("sam-files") / "nasa-archive"
    texts = {p.relative_to(mirror).as_posix(): p.read_text()
             for p in mirror.rglob("*") if p.is_file()}  # fmt: skip
    every = "\n".join(texts.values())
    assert "The ferry broke down" in every
    assert "organized by Wren Halloway" in every, "the notes, out of the page's script"
    assert '"photo"' not in every and not any("photos" in t for t in texts)
    assert not any("search_index" in t for t in texts)
    assert "--reader web-pages" in member["out"] and "all holding" in member["out"]


def test_ask_answers_the_archive_says_what_it_lacks_and_withholds_an_email(member):
    got = rt("ask", "--box", member["box"], "Larkfield ferry Halloway")
    assert got.returncode == 0, got.stderr
    doc = json.loads(got.stdout)
    note = next(s for s in doc["served"] if "Wren Halloway" in s["text"])
    assert note["lacks"] == ["ferry"]
    assert "wren@example.com" not in note["text"] and doc["withheld"]


def test_what_isnt_nasa_s_archive_is_refused(member, tmp_path):
    got = rt("start", "--box", tmp_path / "b", "--key", tmp_path / "k", "--archive",
             tmp_path, "--policy", member["pol"], "--registrar", member["key"])  # fmt: skip
    assert got.returncode == 2 and "isn't NASA's archive: no data" in got.stderr


def test_run_runs_place_names_with_the_map_and_withholds_its_points(member):
    got = rt("run", "--box", member["box"], "place-names", "--at", "web/data/geo.json",
             cwd=member["archive"])  # fmt: skip
    assert got.returncode == 0, got.stderr
    assert "Harmon Ridge" in got.stdout and "(1 point)" in got.stdout
    # a point is a location to privacy, the map's or a member's home: withheld
    assert "44.1000" not in got.stdout and "1 location" in got.stderr


def test_riggs_asks_a_follow_up_to_nasa_s_first_question(member, server):
    key, box = member["key"], member["box"]
    got = run(OSIER / "addons.py", "add", "local-model", "--box", box, "--policy",
              member["pol"], "--registrar", key)  # fmt: skip
    assert got.returncode == 42, got.stderr
    kernel = addons.WILLOW / "kernel.py"
    subj = next(w for w in run(kernel, "out", "--box", box).stdout.split()
                if w.startswith("proposal:"))  # fmt: skip
    assert run(kernel, "seal", "--box", box, subj).returncode == 0
    folder = member["tmp"] / "sam-story"
    folder.mkdir()
    got = rt("interview", "ask", "--box", box, "--to", folder)
    assert "question 1 of 13: What was your first scooter" in got.stdout, got.stderr
    # the narrator says a model on this machine may draft their follow-ups
    got = rt("interview", "models", "--box", box, "--to", folder, "--may", "local")
    assert got.returncode == 0, got.stderr
    got = rt("interview", "answer", "--box", box, "--to", folder, "--text", SAID,
             "--local", server["url"])  # fmt: skip
    assert got.returncode == 0, got.stdout + got.stderr
    assert "Riggs would ask next: Who stopped for you?" in got.stdout
    system = server["sent"][0]["messages"][0]["content"]
    assert system.startswith("# Riggs\n") and "Someone Always Stops" in system
    assert "member of the scootering scene" in system


def test_the_base_has_a_reason_each_and_no_add_on_twice():
    doc = json.loads((HERE / "base.json").read_text())
    for part in ("base", "allow"):
        assert all(r.strip().endswith(".") for r in doc[part].values())
    assert not set(doc["base"]) & set(doc["allow"])


def test_the_roster_marks_a_death_a_member_sealed_and_no_other(member):
    import re

    got = rt("run", "--box", member["box"], "people")
    wren = next(ln for ln in got.stdout.splitlines() if "Wren Halloway" in ln)
    assert "died" not in wren
    consent = (
        addons.WILLOW
        / "adapters"
        / "stdlib"
        / "consent-register"
        / "consent_register.py"
    )
    got = run(consent, "died", "--box", member["box"], "--person", "Wren Halloway",
              "--on", "2025-06-01", "--said-by", "the Larkfield club")  # fmt: skip
    assert got.returncode == 42, got.stderr
    subj = re.search(r"proposal:[0-9a-f]{64}", got.stdout)[0]
    assert (
        run(
            addons.WILLOW / "kernel.py", "seal", "--box", member["box"], subj
        ).returncode
        == 0
    )
    got = rt("run", "--box", member["box"], "people")
    wren = next(ln for ln in got.stdout.splitlines() if "Wren Halloway" in ln)
    assert wren.endswith(", died 2025-06-01"), got.stdout
    got = rt("run", "--box", member["box"], "people", "wren halloway")
    assert got.stdout.splitlines()[0].endswith("died, as the Larkfield club said")
