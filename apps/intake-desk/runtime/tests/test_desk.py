"""The Intake Desk as an osier house: a reader's box over only what the desk
let out, a file a claim, each let in by its narrator's grant and the say of
everyone it names; a claim the desk withholds later gone from the box and
the index at the next refresh; Riggs's card made from the desk's own
profile; and no interview, because the desk is the only way in."""

from __future__ import annotations

import json
import sys
import tomllib
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import (  # noqa: E402
    APP, FOLDER, HERE, addons, consent_mod, desk, export, rt, seal,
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
