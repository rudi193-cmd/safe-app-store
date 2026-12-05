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

**The living stay home.** A person treated as living (marked so, or
unmarked with no death or burial and born under 110 years ago:
db.persons.is_living) keeps their name and their place in the tree, and
nothing else leaves: their dates, places, bio and memorial are emptied in
persons.jsonl, the GEDCOM says `RESN privacy` in their place, and their
sources, events, media and stash rows (bound to them, or filed under their
name) are left out. `--with-living` (`@squirrel: export all with living`)
takes everything, for the keeper's own copy. The journal goes as written:
it is free text, and nothing here reads it for who is alive.

It is an export, so it goes through the gate as one: `export` is the
journal's, never Jeles's. From the journal:

    @squirrel: export all

or by hand, as the journal actor (the keeper's own hands):

    python export_all.py --to DIR [--journal Squirrel.md] [--with-living]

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


#: a living person's columns that leave empty: what says when and where
WITHHELD_COLUMNS = ("birth_date", "birth_place", "death_date", "death_place",
                    "burial_place", "memorial_id", "memorial_url", "bio")


def _keep_home(tables: dict, living: set) -> int:
    """Take the living's details out of TABLES ({table: rows}) in place.
    Returns how many rows were left out (the persons' own rows stay)."""
    names = {r["full_name"].strip().casefold() for r in tables["persons"] if r["id"] in living}
    for r in tables["persons"]:
        if r["id"] in living:
            r.update(dict.fromkeys(WITHHELD_COLUMNS))
    out = 0

    def keep(table, theirs):
        nonlocal out
        rows = tables[table]
        tables[table] = [r for r in rows if not theirs(r)]
        out += len(rows) - len(tables[table])

    their_events = {r["id"] for r in tables["events"] if r["person_id"] in living}
    keep("person_sources", lambda r: r["person_id"] in living)
    keep("events", lambda r: r["id"] in their_events)
    keep("media", lambda r: r["person_id"] in living or r["event_id"] in their_events)
    keep("fragments", lambda r: r["bound_person_id"] in living
         or (r["person_name"] or "").strip().casefold() in names)
    return out


def export_all(conn, to: Path, journal: Path | None = None, with_living: bool = False) -> dict:
    """Write the tree, the tables and the journal under TO (new). Returns
    {what: count}. Gated as an export. The living's details stay home
    unless WITH_LIVING."""
    import sap.core.gate as _gate
    from db.persons import is_living
    from gedcom.exporter import export

    _gate.authorized("export")
    to = Path(to)
    if to.exists():
        raise FileExistsError(f"{to} is there already; an export is never written over")
    (to / "tree").mkdir(parents=True)
    (to / "tables").mkdir()
    said = {"persons in the tree": export(conn, to / "tree" / "tree.ged", with_living)}
    tables = {table: _rows(conn, table) for table in TABLES}
    if not with_living:
        living = {r["id"] for r in tables["persons"] if is_living(r)}
        if living:
            said["living, kept home"] = len(living)
            said["rows about them left out"] = _keep_home(tables, living)
    for table, rows in tables.items():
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
    ap.add_argument("--with-living", action="store_true",
                    help="take the living's details too (the keeper's own copy)")
    o = ap.parse_args(argv)
    import db
    import sap.core.gate as _gate

    conn = db.get_connection()
    try:
        with _gate.actor("journal"):
            said = export_all(conn, o.to, o.journal, o.with_living)
    except (FileExistsError, PermissionError) as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    finally:
        db.release_connection(conn)
    print(f"exported to {o.to}: " + ", ".join(f"{n} {k}" for k, n in said.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
