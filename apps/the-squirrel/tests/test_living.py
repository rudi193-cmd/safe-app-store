"""Living people stay home: a person treated as living keeps their name and
their place in the tree, and their dates, places, stories and records don't
leave in an export unless the keeper asks (docs/OPEN.md, "Living people")."""
import json

import pytest

import db
import db.events as events_db
import db.fragments as fragments_db
import db.media as media_db
import db.persons as persons_db
from export_all import export_all
from responder.commands.demo import cmd_demo
from responder.commands.gedcom import cmd_export_all, cmd_export_gedcom
from responder.commands.person import cmd_edit_person


@pytest.fixture
def conn():
    c = db.get_connection()
    cmd_demo(c, ["load"])
    yield c
    db.release_connection(c)


def _id(conn, name):
    (p,) = persons_db.search_persons(conn, name)
    return p["id"]


def _jsonl(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


# ── the rule ──────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("person, living", [
    ({}, True),                                          # nothing known: cautious
    ({"birth_date": "1926"}, True),                      # 100 years
    ({"birth_date": "1916"}, False),                     # 110 years
    ({"birth_date": "about 1880"}, False),               # doubt doesn't hide the year
    ({"birth_date": "1990", "death_date": "2020"}, False),
    ({"birth_date": "1990", "burial_place": "Cedar Grove"}, False),
    ({"death_place": "Leeds"}, False),
    ({"birth_date": "1880", "living": "yes"}, True),     # the keeper's mark wins
    ({"birth_date": "2001", "living": "no"}, False),
])
def test_who_is_treated_as_living(person, living):
    assert persons_db.is_living(person, this_year=2026) is living


def test_the_keeper_marks_and_clears_it(conn):
    jid = _id(conn, "Juniper Acorn")
    assert "✓" in cmd_edit_person(conn, [str(jid), "living", "deceased"])
    assert persons_db.get_family_tree(conn, jid)["person"]["living"] == "no"
    cmd_edit_person(conn, [str(jid), "living", "clear"])
    assert persons_db.get_family_tree(conn, jid)["person"]["living"] is None
    said = cmd_edit_person(conn, [str(jid), "living", "maybe"])
    assert "living is one of" in said
    assert persons_db.get_family_tree(conn, jid)["person"]["living"] is None


def test_an_older_tree_gets_the_column(tmp_path, monkeypatch):
    import sqlite3
    path = tmp_path / "old.db"
    old = sqlite3.connect(path)
    old.execute("CREATE TABLE persons (id INTEGER PRIMARY KEY, full_name TEXT NOT NULL, "
                "birth_date TEXT, birth_place TEXT, death_date TEXT, death_place TEXT, "
                "burial_place TEXT, memorial_id TEXT, memorial_url TEXT, bio TEXT, "
                "created_at TIMESTAMP, updated_at TIMESTAMP, is_deleted BOOLEAN DEFAULT 0)")
    old.execute("INSERT INTO persons (full_name, birth_date) VALUES ('Old Oak', '1850')")
    old.commit()
    old.close()
    monkeypatch.setenv("SQUIRREL_DB", str(path))
    c = db.get_connection()
    try:
        (p,) = persons_db.search_persons(c, "Old Oak")
        assert "living" in p and p["living"] is None
    finally:
        db.release_connection(c)


# ── what leaves ───────────────────────────────────────────────────────────────

def _juniper_has_a_life(conn):
    jid = _id(conn, "Juniper Acorn")
    persons_db.update_person_field(conn, jid, "bio", "Runs the bakery on Elm Street.")
    persons_db.add_source(conn, jid, "oral", title="Juniper, on tape")
    ev = events_db.add_event(conn, person_id=jid, event_type="marriage", date="1950",
                             place="Riverbend")
    media_db.add_media(conn, file_path="/photos/wedding.jpg", mime_type="image/jpeg",
                       event_id=ev["id"])
    fragments_db.add_fragment(conn, person_name="juniper acorn", fragment_type="story",
                              story_text="Moved to the coast in 1971.")
    return jid


def test_the_living_keep_their_names_and_nothing_else(conn, tmp_path):
    jid = _juniper_has_a_life(conn)
    said = export_all(conn, tmp_path / "out")
    out = tmp_path / "out"
    assert said["living, kept home"] == 1
    assert said["rows about them left out"] == 4

    persons = {p["full_name"]: p for p in _jsonl(out / "tables" / "persons.jsonl")}
    juniper = persons["Juniper Acorn"]
    assert juniper["id"] == jid
    assert all(juniper[c] is None for c in ("birth_date", "birth_place", "bio"))
    assert persons["Hazel Acorn"]["birth_date"] == "1902"   # the dead are history

    everything = "".join(f.read_text() for f in (out / "tables").iterdir())
    for theirs in ("Elm Street", "on tape", "Riverbend", "wedding.jpg", "coast in 1971"):
        assert theirs not in everything, theirs

    ged = (out / "tree" / "tree.ged").read_text()
    block = ged.split(f"0 @I{jid}@ INDI")[1].split("\n0 ")[0]
    assert "1 NAME Juniper Acorn" in block and "1 RESN privacy" in block
    assert "BIRT" not in block and "1926" not in ged
    assert f"CHIL @I{jid}@" in ged                          # still Hazel's child


def test_with_living_takes_everything(conn, tmp_path):
    _juniper_has_a_life(conn)
    said = export_all(conn, tmp_path / "out", with_living=True)
    assert "living, kept home" not in said
    out = tmp_path / "out"
    assert "1926" in (out / "tree" / "tree.ged").read_text()
    everything = "".join(f.read_text() for f in (out / "tables").iterdir())
    for theirs in ("Elm Street", "on tape", "Riverbend", "wedding.jpg", "coast in 1971"):
        assert theirs in everything, theirs


def test_marked_deceased_they_leave_as_history(conn, tmp_path):
    persons_db.update_person_field(conn, _id(conn, "Juniper Acorn"), "living", "no")
    said = export_all(conn, tmp_path / "out")
    assert "living, kept home" not in said
    assert "1926" in (tmp_path / "out" / "tree" / "tree.ged").read_text()


def test_the_journal_commands_say_it(conn, tmp_path, monkeypatch):
    monkeypatch.setenv("SQUIRREL_EXPORT_DIR", str(tmp_path))
    monkeypatch.setenv("SQUIRREL_JOURNAL", str(tmp_path / "none.md"))
    got = cmd_export_gedcom(conn, [])
    assert "`with living` takes all" in got
    (ged,) = tmp_path.glob("*.ged")
    assert "1926" not in ged.read_text()
    ged.unlink()
    assert "included" in cmd_export_gedcom(conn, ["with", "living"])
    (ged,) = tmp_path.glob("*.ged")
    assert "1926" in ged.read_text()

    assert "1 living, kept home" in cmd_export_all(conn, [])
    assert "kept home" not in cmd_export_all(conn, ["with", "living"])
