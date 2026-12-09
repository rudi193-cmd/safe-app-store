"""Field Notes as an osier house: the notebook exported a note a file,
mirrored in, asked, brought up to date after the next export, what was
noticed on this day a year ago, and Hanz's question for the day."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import APP, HERE, OSIER, addons, export_notes, rt, run, write  # noqa: E402

SAID = "A man ran for the 12 with a cello on his back, and the driver waited."


def served(writer, question: str) -> list[str]:
    got = rt("ask", "--box", writer["box"], question)
    assert got.returncode in (0, 42), got.stderr
    return [s["text"] for s in json.loads(got.stdout)["served"]]


def test_the_house_is_signed_in_with_hanz_from_the_app(writer):
    sys.path.insert(0, str(APP))
    from personas import PERSONAS

    house = json.loads(writer["pol"].read_text())["house"]
    card = (HERE / "personas" / "hanz.md").read_text()
    assert house["voice"]["text"] == card and PERSONAS["Hanz"].rstrip() in card
    assert house["mirror"]["needs"] == ["notes"]
    assert "never interpret it for them" in house["interviewer"].lower()


def test_the_notebook_comes_in_a_note_a_file_and_is_asked(writer):
    m = writer["box"].with_name("ash-files") / "notebook"
    assert sorted(p.name for p in m.glob("*.txt")) == [
        "0001-the-heron-at-the-weir.md.txt", "0002-bus-12.md.txt"]  # fmt: skip
    assert any("caught nothing" in t for t in served(writer, "heron Copperbeck weir"))


def test_the_next_export_comes_in_at_refresh(writer):
    write(
        writer["db"],
        "Frost",
        "The first frost on the allotment shed roof.",
        int(time.time()),
    )
    export_notes.export(writer["db"], writer["out"])
    got = rt("refresh", "--box", writer["box"])
    assert got.returncode == 0 and "1 new, 0 changed, 0 gone" in got.stdout, got.stdout
    assert any("first frost" in t for t in served(writer, "frost allotment shed"))


def test_what_was_noticed_on_this_day_a_year_ago(writer):
    got = rt("run", "--box", writer["box"], "on-this-day")
    assert got.returncode == 0, got.stdout + got.stderr
    assert "heron" in got.stdout.lower(), got.stdout


def test_hanz_asks_the_question_for_the_day(writer, server):
    box = writer["box"]
    got = run(OSIER / "addons.py", "add", "local-model", "--box", box, "--policy",
              writer["pol"], "--registrar", writer["key"])  # fmt: skip
    assert got.returncode == 42, got.stderr
    kernel = addons.WILLOW / "kernel.py"
    subj = next(w for w in run(kernel, "out", "--box", box).stdout.split()
                if w.startswith("proposal:"))  # fmt: skip
    assert run(kernel, "seal", "--box", box, subj).returncode == 0
    folder = writer["tmp"] / "ash-days"
    folder.mkdir()
    got = rt("interview", "models", "--box", box, "--to", folder, "--may", "local")
    assert got.returncode == 0, got.stdout + got.stderr
    got = rt("interview", "ask", "--box", box, "--to", folder)
    assert "What did you notice today that nobody else stopped for?" in got.stdout
    got = rt("interview", "answer", "--box", box, "--to", folder, "--text", SAID,
             "--local", server["url"])  # fmt: skip
    assert got.returncode == 0, got.stdout + got.stderr
    assert "Hanz would ask next: How long did the man with the cello" in got.stdout
    system = server["sent"][0]["messages"][0]["content"]
    assert system.startswith("# Hanz\n") and "Teaches Seeing" in system
    assert "what they nearly walked past" in system


def test_the_base_has_a_reason_each_and_no_add_on_twice():
    doc = json.loads((HERE / "notebook.json").read_text())
    for part in ("base", "allow"):
        assert all(r.strip().endswith(".") for r in doc[part].values())
    assert not set(doc["base"]) & set(doc["allow"])
