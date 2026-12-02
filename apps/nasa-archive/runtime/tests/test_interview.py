"""interview: memoir asks a narrator, in their own folder; Riggs drafts one
follow-up to what they said, by a model on this machine first, and it goes
in their list only by the member's own keep."""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import run  # noqa: E402
from test_suggest import add  # noqa: E402

SAID = ("My first was a scooter I bought off a neighbour. "
        "It broke down on the Harmon Ridge Run, at the ferry.")  # fmt: skip


def iv(member, act, folder, *argv):
    return run(HERE / "runtime.py", "interview", act, "--box", member["box"],
               "--to", folder, *argv)  # fmt: skip


def test_riggs_asks_a_follow_up_the_member_keeps_in_their_own_words(member, server):
    add(member, "local-model")
    folder = member["tmp"] / "sam-story"
    folder.mkdir()
    got = iv(member, "ask", folder)
    assert got.returncode == 42, got.stdout + got.stderr
    assert "question 1 of 13: What was your first scooter" in got.stdout
    assert (folder / "questions.txt").read_text() == (
        HERE / "questions.txt"
    ).read_text()

    got = iv(member, "answer", folder, "--text", SAID, "--local", server["url"])
    assert got.returncode == 0, got.stdout + got.stderr
    assert "Riggs would ask next: Who stopped for you?" in got.stdout
    (req,) = server["sent"]
    system, user = (m["content"] for m in req["messages"])
    assert system.startswith("# Riggs\n") and "never tell" in system
    assert "They said: My first was a scooter" in user
    assert "The ferry broke down" in user, "the archive's passage near it"
    assert "wren@example.com" not in json.dumps(req)
    assert (folder / "questions.txt").read_text() == (
        HERE / "questions.txt"
    ).read_text(), "it waits on the member"

    got = iv(member, "keep", folder)
    assert got.returncode == 2 and "asked twice" in got.stderr, "the list's own check"
    got = iv(member, "keep", folder, "--text", "Who got you going again?")
    assert got.returncode == 0, got.stderr
    lines = (folder / "questions.txt").read_text().splitlines()
    at = lines.index("What was your first scooter, and how did you come by it?")
    assert lines[at + 1].startswith("# Riggs asked it; you put it in your words")
    assert lines[at + 2] == "then: Who got you going again?"
    assert not (folder / ".riggs-waiting.json").exists()

    got = iv(member, "ask", folder)
    assert got.returncode == 0 and "a week after the last" in got.stdout
    mine = folder / "questions.txt"
    mine.write_text("every: 0\n" + mine.read_text())  # the narrator's own pace
    got = iv(member, "ask", folder)
    assert got.returncode == 42, got.stdout + got.stderr
    assert "Who got you going again?" in got.stdout
    assert "My first was a scooter" in got.stdout, "their answer, quoted"
    assert "## in the box" in got.stdout
    assert len(list(folder.glob("*.md"))) == 1


def test_without_a_model_the_answer_is_kept_and_nothing_waits(member):
    folder = member["tmp"] / "story"
    folder.mkdir()
    got = iv(member, "answer", folder, "--text", SAID)
    assert got.returncode == 42, got.stdout + got.stderr
    assert "kept your answer to question 1" in got.stdout
    assert "local-model isn't in this install" in got.stdout
    assert "not asked: name it" in got.stdout
    assert not (folder / ".riggs-waiting.json").exists()
    got = iv(member, "keep", folder)
    assert got.returncode == 2 and "no question waiting" in got.stderr


def test_a_draft_can_be_let_go_and_a_list_is_never_written_over(member, server):
    add(member, "local-model")
    folder = member["tmp"] / "story"
    folder.mkdir()
    assert (
        iv(
            member, "answer", folder, "--text", SAID, "--local", server["url"]
        ).returncode
        == 0
    )
    before = (folder / "questions.txt").read_text()
    got = iv(member, "drop", folder)
    assert got.returncode == 0 and "let go: Who stopped for you?" in got.stdout
    assert (folder / "questions.txt").read_text() == before
    other = member["tmp"] / "other.txt"
    other.write_text("Where did you live?\n")
    got = iv(member, "ask", folder, "--questions", other)
    assert got.returncode == 2 and "never written over" in got.stderr


def test_interview_takes_its_flags_by_what_it_does(member, tmp_path):
    for argv, why in ((["chat"], "usage"),
                      (["answer", "--box", "b", "--to", "f"], "needs --text"),
                      (["keep", "--box", "b", "--to", "f", "--cloud", "x"], "takes no --cloud"),
                      (["answer", "--box", "b", "--to", "f", "--text", "t", "--cloud", "x"],
                       "names its --model")):  # fmt: skip
        got = run(HERE / "runtime.py", "interview", *argv)
        assert got.returncode == 2 and why in got.stderr, argv
    got = iv(member, "ask", tmp_path / "nowhere")
    assert got.returncode == 2 and "not a folder" in got.stderr
