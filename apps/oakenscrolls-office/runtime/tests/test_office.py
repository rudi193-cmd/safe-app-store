"""Oakenscroll's Office as an osier house: a person's own ledger mirrored in
at start and again as they write in it, asked, what falls due said, nothing
in the base or the allowed list reaching past the machine, and the
professor's weekly review of their own calls."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import HERE, OSIER, addons, rt, run  # noqa: E402

SAID = ("The bakery one. I was sure at 90% because they had always opened on "
        "Sundays, and I never asked about the lease.")  # fmt: skip


def mirror_text(person) -> str:
    m = person["box"].with_name("ira-files") / "office"
    return "\n".join(p.read_text() for p in m.rglob("*") if p.is_file())


def test_the_house_is_signed_in_with_oakenscroll_and_the_review(person):
    house = json.loads(person["pol"].read_text())["house"]
    assert house["mirror"]["needs"] == ["office.db"]
    assert house["voice"]["text"] == (HERE / "personas" / "oakenscroll.md").read_text()
    assert house["questions"]["text"] == (HERE / "questions.txt").read_text()
    assert "never tell them whether they were right" in house["interviewer"].lower()


def test_start_mirrors_every_claim_with_its_history_and_never_writes_the_ledger(person):
    every = mirror_text(person)
    assert "The Copperbeck footbridge reopens" in every
    assert "said 70%" in every and "revised to 80%" in every
    assert "graded true; note: reopened on the Thursday" in every
    assert "now: resolved false, at 90%" in every
    assert sorted(p.name for p in person["folder"].iterdir()) == ["office.db"]


def test_ask_finds_the_miss_by_what_it_was_about(person):
    got = rt("ask", "--box", person["box"], "Mill Lane bakery Sunday")
    assert got.returncode == 0, got.stderr
    doc = json.loads(got.stdout)
    assert any("closed Sundays from March" in s["text"] for s in doc["served"])


def test_a_claim_written_today_comes_in_at_refresh(person):
    got = rt("refresh", "--box", person["box"])
    assert got.returncode == 42 and "nothing moved" in got.stdout, got.stderr
    person["db"].state_claim("The river path floods before the new year", 0.65)
    got = rt("refresh", "--box", person["box"])
    assert got.returncode == 0 and "0 new, 1 changed, 0 gone" in got.stdout, got.stdout
    doc = json.loads(rt("ask", "--box", person["box"], "river path floods").stdout)
    assert any("said 65%" in s["text"] for s in doc["served"])


def test_coming_up_says_the_claim_falling_due(person):
    got = rt("run", "--box", person["box"], "coming-up")
    assert got.returncode == 0, got.stderr
    assert "allotment waiting list" in got.stdout, got.stdout


def test_nothing_in_the_house_reaches_past_the_machine(person):
    pol = json.loads(person["pol"].read_text())
    names = [*pol["required"], *pol["allowed"]]
    cards = addons.catalog(only=names)
    assert {cards[n].network for n in names} <= {"none", "loopback"}
    assert not {"share", "openai-compatible", "sent-log"} & set(names)
    assert "share identity" not in person["out"]


def test_oakenscroll_asks_a_follow_up_in_the_weekly_review(person, server):
    box = person["box"]
    got = run(OSIER / "addons.py", "add", "local-model", "--box", box, "--policy",
              person["pol"], "--registrar", person["key"])  # fmt: skip
    assert got.returncode == 42, got.stderr
    kernel = addons.WILLOW / "kernel.py"
    subj = next(w for w in run(kernel, "out", "--box", box).stdout.split()
                if w.startswith("proposal:"))  # fmt: skip
    assert run(kernel, "seal", "--box", box, subj).returncode == 0
    folder = person["tmp"] / "ira-review"
    folder.mkdir()
    got = rt("interview", "models", "--box", box, "--to", folder, "--may", "local")
    assert got.returncode == 0, got.stdout + got.stderr
    got = rt("interview", "ask", "--box", box, "--to", folder)
    assert "question 1 of 12: Which claim on your ledger" in got.stdout, got.stdout
    got = rt("interview", "answer", "--box", box, "--to", folder, "--text", SAID,
             "--local", server["url"])  # fmt: skip
    assert got.returncode == 0, got.stdout + got.stderr
    assert "Oakenscroll would ask next: What did you know" in got.stdout
    system = server["sent"][0]["messages"][0]["content"]
    assert system.startswith("# Oakenscroll\n") and "Stated, never edited" in system
    assert "for their calibration and nobody else's" in system


def test_the_review_keeps_its_own_pace():
    assert re.search(r"^every: 7 days$", (HERE / "questions.txt").read_text(), re.M)


def test_the_base_has_a_reason_each_and_no_add_on_twice():
    doc = json.loads((HERE / "office.json").read_text())
    for part in ("base", "allow"):
        assert all(r.strip().endswith(".") for r in doc[part].values())
    assert not set(doc["base"]) & set(doc["allow"])
