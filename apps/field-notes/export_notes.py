"""
export_notes.py — the notebook as plain text: one markdown file a note.
b17: FNEXP
ΔΣ=42

"Plain text. Yours forever." wasn't true while the notes were rows in
SQLite (docs/OPEN.md). This writes each note the TUI keeps as a file of its
own, in a folder the person owns:

    TO/notes/0012-the-heron-at-the-weir.md

    # The heron at the weir

    (the note's body, as written)

    ---
    note 12 · written 2026-03-04 · last changed 2026-05-01

Run it again to bring the folder up to date: TO/notes is this exporter's,
rewritten whole each time (a note deleted in the app goes from it too), and
it is refused when TO/notes is there but wasn't made here. Anything else in
TO is left alone. field-notes.db is opened read-only and never changed.

    python export_notes.py --to ~/notebook [--db FILE]

Willow's markdown reader reads TO/notes as it stands; it is the archive of
the Field Notes runtime (runtime/notebook.json), which `refresh` mirrors in
again after each export.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sqlite3
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

MARK = ".field-notes-export"


def day(ts: int) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")


def slug(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:60] or "untitled"


def text_of(note: dict) -> str:
    seen = f"note {note['id']} · written {day(note['created'])}"
    if day(note["updated"]) != day(note["created"]):
        seen += f" · last changed {day(note['updated'])}"
    return f"# {note['title']}\n\n{note['body'].rstrip()}\n\n---\n{seen}\n"


def export(db: Path, to: Path) -> int:
    """Write every note under TO/notes, whole; returns how many."""
    notes = to / "notes"
    if notes.exists() and not (notes / MARK).is_file():
        raise FileExistsError(f"{notes} is there and wasn't made by export_notes.py")
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    rows = [dict(r) for r in conn.execute("SELECT * FROM notes ORDER BY id")]
    conn.close()
    to.mkdir(parents=True, exist_ok=True)
    new = Path(tempfile.mkdtemp(dir=to, prefix=".notes-"))
    try:
        (new / MARK).write_text("written by field-notes' export_notes.py\n")
        for n in rows:
            name = f"{n['id']:04d}-{slug(n['title'])}.md"
            (new / name).write_text(text_of(n), encoding="utf-8")
        if notes.exists():
            shutil.rmtree(notes)
        new.rename(notes)
    finally:
        shutil.rmtree(new, ignore_errors=True)
    return len(rows)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="export_notes.py",
                                 description=__doc__.split("\n\n")[1])  # fmt: skip
    ap.add_argument("--to", required=True, type=Path)
    ap.add_argument("--db", type=Path, default=None)
    o = ap.parse_args(argv)
    if o.db is None:
        from fieldnotes_paths import db_path

        o.db = db_path()
    if not o.db.is_file():
        print(f"refused: no notebook at {o.db}", file=sys.stderr)
        return 2
    try:
        n = export(o.db, o.to)
    except FileExistsError as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    print(f"{n} note(s) written to {o.to / 'notes'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
