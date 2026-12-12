"""export_notes.py: every note a markdown file, the folder rewritten whole,
a folder it didn't make refused, and the database never changed."""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import export_notes  # noqa: E402

DAY = 86400


def notebook(db: Path, *notes: tuple[str, str, int, int]) -> Path:
    conn = sqlite3.connect(db)
    conn.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY AUTOINCREMENT,"
                 " title TEXT NOT NULL DEFAULT 'Untitled', body TEXT NOT NULL DEFAULT '',"
                 " created INTEGER NOT NULL, updated INTEGER NOT NULL)")  # fmt: skip
    conn.executemany(
        "INSERT INTO notes (title, body, created, updated) VALUES (?,?,?,?)", notes
    )
    conn.commit()
    conn.close()
    return db


def test_each_note_is_a_file_with_its_days(tmp_path):
    db = notebook(tmp_path / "f.db", ("The heron at the weir", "Stood an hour.", 0, 40 * DAY),
                  ("Bus 12", "Driver waved.", DAY, DAY))  # fmt: skip
    before = db.read_bytes()
    assert export_notes.export(db, tmp_path / "out") == 2
    heron = (tmp_path / "out" / "notes" / "0001-the-heron-at-the-weir.md").read_text()
    assert heron.startswith("# The heron at the weir\n\nStood an hour.\n")
    assert "note 1 · written 1970-01-01 · last changed 1970-02-10" in heron
    bus = (tmp_path / "out" / "notes" / "0002-bus-12.md").read_text()
    assert "last changed" not in bus
    assert db.read_bytes() == before


def test_again_rewrites_the_folder_whole_and_leaves_the_rest(tmp_path):
    db = notebook(tmp_path / "f.db", ("One", "a", 0, 0), ("Two", "b", 0, 0))
    out = tmp_path / "out"
    export_notes.export(db, out)
    (out / "mine.txt").write_text("the person's own")
    conn = sqlite3.connect(db)
    conn.execute("DELETE FROM notes WHERE id=1")
    conn.commit()
    conn.close()
    export_notes.export(db, out)
    assert sorted(p.name for p in (out / "notes").glob("*.md")) == ["0002-two.md"]
    assert (out / "mine.txt").read_text() == "the person's own"
    assert not list(out.glob(".notes-*"))


def test_a_notes_folder_it_did_not_make_is_refused(tmp_path):
    db = notebook(tmp_path / "f.db", ("One", "a", 0, 0))
    (tmp_path / "out" / "notes").mkdir(parents=True)
    (tmp_path / "out" / "notes" / "theirs.md").write_text("keep me")
    with pytest.raises(FileExistsError):
        export_notes.export(db, tmp_path / "out")
    assert (tmp_path / "out" / "notes" / "theirs.md").read_text() == "keep me"
    assert export_notes.main(["--to", str(tmp_path / "out"), "--db", str(db)]) == 2
