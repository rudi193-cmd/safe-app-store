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


def test_what_a_member_drops_in_becomes_questions_on_their_own_seal(member):
    """A letter and a photo dropped in, read where they are kept: interview-prep
    drafts from them, nothing is asked until the member seals the list, and
    then its new questions join NASA's at the end."""
    tmp, kernel = member["tmp"], addons.WILLOW / "kernel.py"
    drop = tmp / "dropped"
    drop.mkdir()
    (drop / "letter.md").write_text(
        "We rode out to Ashby Falls that summer.\nTomas said the clutch went at the bridge.\n"
    )
    (drop / "rally-1998.jpg").write_bytes(b"\xff\xd8\xff\xe0\x00\x10JFIF\x00")
    box = tmp / "boxes" / "kit"
    got = rt("start", "--box", box, "--key", tmp / "kit.key", "--archive",
             member["archive"], "--policy", member["pol"], "--registrar",
             member["key"], "--from", f"dropped={drop}")  # fmt: skip
    assert got.returncode == 0, got.stderr
    folder = tmp / "kit-story"
    folder.mkdir()
    assert rt("interview", "ask", "--box", box, "--to", folder).returncode == 42
    nasa = (folder / "questions.txt").read_text()

    got = rt("run", "--box", box, "interview-prep", "propose", "--narrator", "Kit")
    assert got.returncode == 42, got.stderr
    subj = next(w for w in got.stdout.split() if w.startswith("proposal:"))
    written = box / "written" / "interview-prep" / "kit" / "questions.txt"
    got = rt("interview", "ask", "--box", box, "--to", folder, "--questions", written)
    assert got.returncode == 2, "not asked before the member's seal"
    assert run(kernel, "seal", "--box", box, subj).returncode == 0

    got = rt("interview", "ask", "--box", box, "--to", folder, "--questions", written)
    assert got.returncode == 42, got.stderr
    assert "5 added from the sealed list" in got.stdout
    now = (folder / "questions.txt").read_text()
    assert now.startswith(nasa.rstrip("\n")), "NASA's own list stays as it was"
    assert "every: 3 days" in now and now.count("every:") == 1
    assert "question 1 of 18: What was your first scooter" in got.stdout
    # what was dropped in, and what the archive names most, its notes' email never
    assert now.split("# added from the list sealed in kit\n")[1].splitlines() == [
        "Tell me about this photo, dropped/rally-1998.jpg: who is in it, where, and when?",
        "What do you remember of Harmon Ridge?",
        "What do you remember of Larkfield?",
        "What can you tell me about Tomas?",
        "What can you tell me about Wren Halloway?",
    ]
    assert "@" not in written.read_text()


def test_wren_and_wren_halloway_become_one_by_the_member_s_seal(member):
    """fuzzy-people finds that a dropped letter's Wren may be the archive's
    Wren Halloway; the member seals it as consent-register's listing, and it
    is not suggested again."""
    import re

    tmp, kernel = member["tmp"], addons.WILLOW / "kernel.py"
    drop = tmp / "dropped"
    drop.mkdir()
    (drop / "letter.md").write_text("Wren said the ferry was late.\n")
    box = tmp / "boxes" / "kit"
    got = rt("start", "--box", box, "--key", tmp / "kit.key", "--archive",
             member["archive"], "--policy", member["pol"], "--registrar",
             member["key"], "--from", f"dropped={drop}")  # fmt: skip
    assert got.returncode == 0, got.stderr
    got = rt("run", "--box", box, "fuzzy-people", "find", "--to", tmp / "known.txt")
    assert got.returncode == 0, got.stderr
    assert got.stdout.splitlines()[:2] == [
        "maybe one  Wren Halloway; Wren",
        "           Wren: only Wren Halloway has that first name"
        " (nasa-archive/site/web/rallies.html.window._RALLY_DATA.txt:6)",
    ]
    got = rt("run", "--box", box, "consent-register", "known", "--from",
             tmp / "known.txt", "--said-by", "the member")  # fmt: skip
    assert got.returncode == 42, got.stderr
    (subj,) = re.findall(r"proposal:[0-9a-f]{64}", got.stdout)
    assert run(kernel, "seal", "--box", box, subj).returncode == 0
    got = rt("run", "--box", box, "consent-register", "about", "--person", "Wren")
    assert (
        "Wren Halloway, also Wren, in the whole box, as the member said" in got.stdout
    )
    got = rt("run", "--box", box, "fuzzy-people", "find")
    assert got.returncode == 42 and "nothing to suggest" in got.stderr


def test_a_recorded_interview_comes_in_as_the_narrator_s_words_alone(member):
    """Kit's interview, transcribed with a speaker label a turn: turns names
    the interviewer by NASA's own questions and Kit's label by Kit's name,
    and --only keeps Kit's words; they come in by Kit's grant, the
    questions put to Kit never."""
    import re

    tmp, box, kernel = member["tmp"], member["box"], addons.WILLOW / "kernel.py"
    consent = addons.WILLOW / "adapters/stdlib/consent-register/consent_register.py"
    kit = tmp / "recorded" / "kit"
    kit.mkdir(parents=True)
    (kit / "2026-12-06-first-scooter.txt").write_text(
        "S00: What was your first scooter, and how did you come by it?\n"
        "S01: A rusty one off my uncle,\n  bought for the price of a tank of petrol.\n"
        "S00: Where did it take you first?\nS01: To the coast, and it seized halfway.\n"
    )
    folder = "brought-in/turns-narrators/kit"
    got = rt("bring", "--box", box, "--reader", "turns", "--as", "narrators",
             "--from", kit, "--option", "--questions", "--option", HERE / "questions.txt",
             "--option", "--as", "--option", "S01=Kit", "--option", "--only",
             "--option", "Kit")  # fmt: skip
    assert "no standing grant" in got.stdout, got.stdout + got.stderr

    got = run(consent, "grant", "--box", box, "--narrator", "Kit", "--files", folder,
              "--may", "named", "--held-by", "NASA")  # fmt: skip
    (subj,) = re.findall(r"proposal:[0-9a-f]{64}", got.stdout)
    assert run(kernel, "seal", "--box", box, subj).returncode == 0
    got = rt("refresh", "--box", box)
    assert got.returncode == 0, got.stdout + got.stderr
    doc = json.loads(rt("ask", "--box", box, "price of a tank of petrol").stdout)
    (said,) = [s for s in doc["served"] if "petrol" in s["text"]]
    assert said["where"] == folder + "/2026-12-06-first-scooter.txt.txt:1"
    mirrored = box.with_name("sam-files") / folder / "2026-12-06-first-scooter.txt.txt"
    assert mirrored.read_text() == (
        "Kit: A rusty one off my uncle, bought for the price of a tank of petrol.\n"
        "Kit: To the coast, and it seized halfway.\n"
    )
