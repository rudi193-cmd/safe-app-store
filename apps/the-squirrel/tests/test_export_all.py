"""export all: everything the Squirrel keeps leaves as plain files a box can
read, not only the GEDCOM bones; gated as an export, never written over."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

import db
import sap.core.gate as gate
from export_all import TABLES, export_all
from responder.commands.demo import cmd_demo
from responder.commands.gedcom import cmd_export_all

APP = Path(__file__).resolve().parents[1]


@pytest.fixture
def conn():
    c = db.get_connection()
    cmd_demo(c, ["load"])
    yield c
    db.release_connection(c)


def test_the_tree_the_tables_and_the_journal_leave_together(conn, tmp_path):
    journal = tmp_path / "Squirrel.md"
    journal.write_text("@squirrel: add person Hazel Acorn\nGran said the farm was sold in 1931.\n")
    said = export_all(conn, tmp_path / "out", journal)
    out = tmp_path / "out"
    assert "Hazel Acorn" in (out / "tree" / "tree.ged").read_text()
    for t in TABLES:
        text = (out / "tables" / f"{t}.jsonl").read_text()
        rows = [json.loads(line) for line in text.splitlines()]
        assert said[t] == len(rows)
    persons = [json.loads(x) for x in (out / "tables" / "persons.jsonl").read_text().splitlines()]
    assert any(p["full_name"] == "Hazel Acorn" for p in persons)
    assert said["persons"] == said["persons in the tree"] > 0
    assert "farm was sold in 1931" in (out / "journal" / "Squirrel.md").read_text()
    assert not (out / "tables" / "source_registry.jsonl").exists(), "the app's, not the family's"


def test_an_export_is_never_written_over(conn, tmp_path):
    (tmp_path / "out").mkdir()
    with pytest.raises(FileExistsError):
        export_all(conn, tmp_path / "out")


def test_jeles_may_never_export_it(conn, tmp_path):
    with gate.actor("jeles"):
        with pytest.raises(gate.PermissionDenied):
            export_all(conn, tmp_path / "out")
    assert not (tmp_path / "out").exists()


def test_the_journal_command_writes_a_new_folder_each_time(conn, tmp_path, monkeypatch):
    monkeypatch.setenv("SQUIRREL_EXPORT_DIR", str(tmp_path))
    monkeypatch.setenv("SQUIRREL_JOURNAL", str(tmp_path / "none.md"))
    got = cmd_export_all(conn, [])
    assert "✓ exported" in got and "persons" in got
    (made,) = tmp_path.glob("squirrel_export_*")
    assert (made / "tree" / "tree.ged").is_file()
    assert (made / "journal").is_dir() and not any((made / "journal").iterdir())


def test_by_hand_it_runs_as_the_keeper_and_refuses_a_folder_there(tmp_path):
    (tmp_path / "there").mkdir()
    got = subprocess.run([sys.executable, str(APP / "export_all.py"), "--to",
                          str(tmp_path / "there")], capture_output=True, text=True, cwd=APP)
    assert got.returncode == 2 and "never written over" in got.stderr
    got = subprocess.run([sys.executable, str(APP / "export_all.py"), "--to",
                          str(tmp_path / "new"), "--journal", str(tmp_path / "none")],
                         capture_output=True, text=True, cwd=APP)
    assert got.returncode == 0, got.stderr
    assert "exported to" in got.stdout and (tmp_path / "new" / "tables" / "persons.jsonl").is_file()
