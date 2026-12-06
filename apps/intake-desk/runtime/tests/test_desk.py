"""The Intake Desk as an osier house: a reader's box over only what the desk
let out, a file a claim, each let in by its narrator's grant and the say of
everyone it names; a claim the desk withholds later gone from the box and
the index at the next refresh; Riggs's card made from the desk's own
profile; and no interview, because the desk is the only way in."""

from __future__ import annotations

import json
import re
import sys
import tomllib
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import (  # noqa: E402
    APP, FOLDER, HERE, addons, consent_mod, desk, export, rt, run, seal,
)  # fmt: skip


def served(reader, question: str) -> list[str]:
    got = rt("ask", "--box", reader["box"], question)
    assert got.returncode in (0, 42), got.stderr
    return [s["text"] for s in json.loads(got.stdout)["served"]]


def every_byte(*folders: Path) -> bytes:
    return b"".join(
        p.read_bytes() for d in folders for p in d.rglob("*") if p.is_file()
    )


def test_the_house_is_a_voice_and_no_mirror_and_no_interview(reader):
    house = json.loads(reader["pol"].read_text())["house"]
    assert set(house) == {"voice"}, "narrators' words come in only by bring"
    assert house["voice"]["text"] == (HERE / "personas" / "riggs.md").read_text()
    assert "memoir" not in json.loads(reader["pol"].read_text())["required"]


def test_riggs_s_card_holds_every_principle_and_refusal_of_the_desk_s_profile():
    profile = tomllib.loads((APP / "interviewers" / "riggs.toml").read_text())
    card = (HERE / "personas" / "riggs.md").read_text()
    for line in [*profile["principles"], *profile["refusals"]]:
        assert line.replace(" -- ", ": ") in card, line
    assert " ".join(profile["voice"].split()) in card


def test_only_what_was_published_and_granted_comes_in(reader):
    assert reader["refreshed"].returncode == 0, reader["refreshed"].stdout
    every = every_byte(reader["box"].with_name("lee-files")).decode()
    assert "pushed it four miles" in every and "Harmon Ridge run was 1999" in every
    assert "late both ways" not in every
    assert any("four miles" in t for t in served(reader, "who pushed the bike"))


def test_a_claim_naming_someone_waits_on_their_say_alone(reader):
    # the markdown reader keeps each file as text: CLAIM.md is CLAIM.md.txt
    clutch = f"{FOLDER.format('slappy')}/{reader['clutch']}.md.txt"
    said = reader["refreshed"].stdout
    assert "2 files in, 1 held back" in said, said
    assert "testimony: it names Dottie, who hasn't had their say" in said
    assert (
        "clutch was gone"
        not in every_byte(reader["box"].with_name("lee-files")).decode()
    )
    assert any("four miles" in t for t in served(reader, "who pushed the bike")), (
        "slappy's other claim came in: one file held, not the narrator's whole say"
    )
    seal(reader["box"], "grant", "--narrator", "Dottie", "--files", clutch,
         "--may", "named", "--held-by", "The Desk", "--as", "subject")  # fmt: skip
    got = rt("refresh", "--box", reader["box"])
    assert got.returncode == 0, got.stdout + got.stderr
    assert any(
        "clutch was gone" in t for t in served(reader, "Dottie clutch gone rally")
    )


def test_a_claim_withheld_later_leaves_the_box_and_the_index(reader):
    desk.withhold(reader["conn"], claim_id=reader["year"], reason="asked to")
    export.to_folders(reader["conn"], consent_store=reader["store"],
                      path=reader["out"] / "testimony")  # fmt: skip
    got = rt("refresh", "--box", reader["box"])
    assert got.returncode == 0 and "let in again" in got.stdout, got.stdout
    runtime = reader["box"].with_name("lee.runtime")
    left = every_byte(reader["box"].with_name("lee-files"), runtime / "index")
    assert b"Harmon Ridge run was 1999" not in left and b"four miles" in left
    assert not any("1999" in t for t in served(reader, "Harmon Ridge run 1999"))


def test_a_revoked_grant_stops_the_desk_s_export(reader):
    consent_mod.revoke_all(reader["store"], "the-colonel", revoked_by="operator")
    with pytest.raises(export.ExportRefused, match="no verified publication grant"):
        export.to_folders(reader["conn"], consent_store=reader["store"],
                          path=reader["tmp"] / "again")  # fmt: skip
    assert not (reader["tmp"] / "again").exists()


def test_a_revocation_at_the_desk_reaches_the_box_with_no_seal(reader):
    """The desk refuses its export, as before, and writes no claim; but the
    standing list beside the last one is asked again, so the colonel's
    claims leave the box and its index at the next refresh, though the
    reader's grant over his folder still stands and nobody sealed a thing.
    Slappy's stay."""
    assert any("1999" in t for t in served(reader, "Harmon Ridge run 1999"))
    consent_mod.revoke_all(reader["store"], "the-colonel", revoked_by="the-colonel")
    with pytest.raises(export.ExportRefused, match="no verified publication grant"):
        export.to_folders(reader["conn"], consent_store=reader["store"],
                          path=reader["out"] / "testimony")  # fmt: skip
    assert (reader["out"] / "testimony" / "the-colonel").is_dir(), "no claim written"
    got = rt("refresh", "--box", reader["box"])
    assert got.returncode == 0, got.stdout + got.stderr
    assert "left out  1 file the folder's own standing list" in got.stdout
    assert "the-colonel" not in got.stdout.split("left out")[1], "a count, never who"
    runtime = reader["box"].with_name("lee.runtime")
    left = every_byte(reader["box"].with_name("lee-files"), runtime / "index")
    assert b"Harmon Ridge run was 1999" not in left and b"four miles" in left
    assert not any("1999" in t for t in served(reader, "Harmon Ridge run 1999"))


def test_the_reader_s_grant_taken_back_reaches_the_box(reader):
    seal(reader["box"], "grant", "--narrator", "the-colonel", "--files",
         FOLDER.format("the-colonel"), "--may", "none", "--held-by", "The Desk",
        )  # fmt: skip
    got = rt("refresh", "--box", reader["box"])
    assert got.returncode == 0, got.stdout
    every = every_byte(reader["box"].with_name("lee-files")).decode()
    assert "Harmon Ridge" not in every and "four miles" in every


def test_there_is_no_interview_here(reader):
    folder = reader["tmp"] / "someone"
    folder.mkdir()
    got = rt("interview", "ask", "--box", reader["box"], "--to", folder)
    assert got.returncode == 2 and "memoir isn't in this install" in got.stderr
    assert not list(folder.iterdir())


def test_nothing_in_the_house_reaches_past_the_machine(reader):
    pol = json.loads(reader["pol"].read_text())
    names = [*pol["required"], *pol["allowed"]]
    cards = addons.catalog(only=names)
    assert {cards[n].network for n in names} <= {"none", "loopback"}
    assert not {"share", "openai-compatible", "memoir"} & set(names)
    assert "share identity" not in reader["out_said"]


def test_the_base_has_a_reason_each_and_no_add_on_twice():
    doc = json.loads((HERE / "desk.json").read_text())
    for part in ("base", "allow"):
        assert all(r.strip().endswith(".") for r in doc[part].values())
    assert not set(doc["base"]) & set(doc["allow"])


def test_claim_check_runs_in_every_box_and_sees_only_what_came_in(reader):
    got = rt("run", "--box", reader["box"], "claim-check", "Harmon Ridge run 1999")
    assert got.returncode == 0, got.stderr
    assert "all parts" in got.stdout and "the-colonel" in got.stdout, got.stdout
    # the colonel's withheld claim never came in, so no file holds it
    got = rt("run", "--box", reader["box"], "claim-check", "ferry late both ways")
    assert "no file has  ferry" in got.stdout, got.stdout
    assert "all parts" not in got.stdout


def test_the_curator_s_box_drafts_questions_and_the_sheet_waits_on_their_seal(
    reader, tmp_path
):
    gathered = tmp_path / "gathered"
    (gathered / "letters").mkdir(parents=True)
    (gathered / "letters" / "run.md").write_text(
        "The Harmon Ridge run left from Seward, NE on 1999-06-12.\n"
        "Wrench said the ferry at Milford, NE was late both ways.\n"
    )
    (gathered / "letters" / "flyer.md").write_text(
        "The Harmon Ridge run left from Seward on 1999-06-19, rain or shine.\n"
    )
    (gathered / "rally.jpg").write_bytes(b"\xff\xd8\xff\xe0\x00\x10JFIF\x00")
    cur = tmp_path / "boxes" / "curator"
    got = rt("start", "--box", cur, "--key", tmp_path / "cur.key", "--policy",
             reader["pol"], "--registrar", reader["key"],
             "--from", f"gathered={gathered}")  # fmt: skip
    assert got.returncode == 0, got.stderr

    got = rt(
        "run", "--box", cur, "interview-prep", "draft", "--narrator", "the colonel"
    )
    assert got.returncode == 0, got.stderr
    asked = [ln for ln in got.stdout.splitlines() if ln and ln[0] not in "#e"]
    assert asked[0].startswith("Tell me about this photo, gathered/rally.jpg")
    assert "What do you remember of Seward?" in asked
    assert "What can you tell me about Wrench?" in asked
    assert any("1999-06-12" in q and "1999-06-19" in q for q in asked), asked

    sheet = tmp_path / "sheet.md"
    got = rt("run", "--box", cur, "interview-prep", "sheet", "--narrator",
             "the colonel", "--to", sheet)  # fmt: skip
    assert got.returncode == 2 and "sealed" in got.stderr and not sheet.exists()
    got = rt(
        "run", "--box", cur, "interview-prep", "propose", "--narrator", "the colonel"
    )
    assert got.returncode == 42, got.stderr
    subj = re.search(r"proposal:[0-9a-f]{64}", got.stdout)[0]
    # the curator's own seal (the test's key), never this code's
    assert run(addons.WILLOW / "kernel.py", "seal", "--box", cur, subj).returncode == 0
    got = rt("run", "--box", cur, "interview-prep", "sheet", "--narrator",
             "the colonel", "--to", sheet)  # fmt: skip
    assert got.returncode == 0, got.stderr
    text = sheet.read_text()
    assert text.startswith("# Interview prep: the colonel")
    assert "1. Tell me about this photo, gathered/rally.jpg" in text
    # the curator's folder is theirs: none of it reaches the reader's box
    assert b"Harmon Ridge run left" not in every_byte(
        reader["box"].with_name("lee-files")
    )
