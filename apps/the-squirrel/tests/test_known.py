"""export known: the tree's people, and the other names each goes by, as
consent-register's `known --from` reads them, so an elder's story naming
anyone in the family waits on their say. Gated as an export."""
import pytest

import db
import db.persons as persons_db
import known
import sap.core.gate as gate
from responder.commands.demo import cmd_demo
from responder.commands.gedcom import cmd_export_known
from responder.dispatcher import parse_command


@pytest.fixture
def conn():
    c = db.get_connection()
    cmd_demo(c, ["load"])
    yield c
    db.release_connection(c)


@pytest.mark.parametrize("full_name, said", [
    ('Joseph "Bud" Hale', ("Joseph Hale", ["Bud", "Joseph"])),
    ("Joseph “Bud” Hale", ("Joseph Hale", ["Bud", "Joseph"])),
    ("Juniper", ("Juniper", [])),
    ('  Ada   "Gran"  Okafor ', ("Ada Okafor", ["Gran", "Ada"])),
])
def test_a_name_and_the_other_names_it_holds(full_name, said):
    assert known.names(full_name) == said


def test_one_line_a_name_and_two_people_of_one_name_are_one():
    got = known.lines([
        {"full_name": 'Joseph "Bud" Hale'},
        {"full_name": "joseph hale"},
        {"full_name": 'Joseph "Joe" Hale'},
        {"full_name": "Juniper"},
        {"full_name": ""},
    ])
    assert got == ["Joseph Hale; Bud; Joseph; Joe", "Juniper"]


def test_the_journal_command_lists_the_whole_tree(conn, tmp_path, monkeypatch):
    monkeypatch.setenv("SQUIRREL_EXPORT_DIR", str(tmp_path))
    persons_db.add_person(conn, full_name='Joseph "Bud" Hale')
    assert parse_command("@squirrel: export known").name == "export known"
    said = cmd_export_known(conn, [])
    (out,) = tmp_path.glob("squirrel_known_*.txt")
    assert "people listed" in said and "--from" in said and str(out) in said
    rows = [ln for ln in out.read_text().splitlines() if not ln.startswith("#")]
    assert "Hazel Acorn; Hazel" in rows and "Joseph Hale; Bud; Joseph" in rows
    assert len(rows) == len(persons_db.search_persons(conn, ""))


def test_jeles_may_never_list_the_family(conn, tmp_path, monkeypatch):
    monkeypatch.setenv("SQUIRREL_EXPORT_DIR", str(tmp_path))
    with gate.actor("jeles"):
        with pytest.raises(gate.PermissionDenied):
            cmd_export_known(conn, [])
    assert not list(tmp_path.glob("squirrel_known_*"))
