"""
export_all.py — everything the Squirrel keeps, as plain files.
b17: NNA92
ΔΣ=42

`export gedcom` carries the bones: names, dates, places and parents. This
carries the rest beside them, so what was found about the tree leaves with
the tree (docs/OPEN.md, "What leaves with you"):

    TO/tree/tree.ged          the GEDCOM export, unchanged
    TO/tables/TABLE.jsonl     every row of every family table, as kept, one
                              JSON object a line:
                              persons, relationships, person_sources,
                              fragments (the stash, with its confidence),
                              tree_branches, events, media
    TO/journal/Squirrel.md    the journal, as written (the folder is there
                              even before a journal is)

The source registry (the public list of archives the app ships) is the
app's, not the family's, and stays behind. Media rows say where a file was;
the files themselves aren't copied.

It is an export, so it goes through the gate as one: `export` is the
journal's, never Jeles's. From the journal:

    @squirrel: export all

or by hand, as the journal actor (the keeper's own hands):

    python export_all.py --to DIR [--journal Squirrel.md]

TO must not exist yet: an export is never written over. Every file is
UTF-8 text a box can read: Willow's family-tree reads the .ged, json-paths
the tables (a row a passage, each value beside its column), markdown the
journal. That is the Squirrel's runtime's archive
(runtime/squirrel.json).
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

#: the family's tables, in the order a reader meets them
TABLES = ("persons", "relationships", "person_sources", "fragments",
          "tree_branches", "events", "media")


def _rows(conn, table: str) -> list[dict]:
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM {table} ORDER BY id")  # noqa: S608 — a name from TABLES
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def export_all(conn, to: Path, journal: Path | None = None) -> dict:
    """Write the tree, the tables and the journal under TO (new). Returns
    {what: count}. Gated as an export."""
    import sap.core.gate as _gate
    from gedcom.exporter import export

    _gate.authorized("export")
    to = Path(to)
    if to.exists():
        raise FileExistsError(f"{to} is there already; an export is never written over")
    (to / "tree").mkdir(parents=True)
    (to / "tables").mkdir()
    said = {"persons in the tree": export(conn, to / "tree" / "tree.ged")}
    for table in TABLES:
        rows = _rows(conn, table)
        (to / "tables" / f"{table}.jsonl").write_text(
            "".join(json.dumps(r, ensure_ascii=False, default=str) + "\n" for r in rows),
            encoding="utf-8")
        said[table] = len(rows)
    (to / "journal").mkdir()  # there even with no journal yet, for a box to read
    if journal is not None and Path(journal).is_file():
        shutil.copyfile(journal, to / "journal" / "Squirrel.md")
        said["journal"] = 1
    return said


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="export_all.py", description=__doc__.split("\n\n")[1])
    ap.add_argument("--to", required=True, type=Path)
    ap.add_argument("--journal", type=Path, default=Path("Squirrel.md"))
    o = ap.parse_args(argv)
    import db
    import sap.core.gate as _gate

    conn = db.get_connection()
    try:
        with _gate.actor("journal"):
            said = export_all(conn, o.to, o.journal)
    except (FileExistsError, PermissionError) as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    finally:
        db.release_connection(conn)
    print(f"exported to {o.to}: " + ", ".join(f"{n} {k}" for k, n in said.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
