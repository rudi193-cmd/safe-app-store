"""
move_to_box.py — what is still on your nightstand, as the lines that set it
down in a Willow box. b17: NSTMV
ΔΣ=42

The nightstand's runtime (runtime/) keeps the nightstand in a Willow box, on
its record, by Willow's own `nightstand` add-on: the same three rules, each
move a row. This prints, for what is still down or in your hands here, the
osier command that sets it down there, oldest first, with its weight:

    python move_to_box.py --box ~/nightstand/box [--osier ~/github/osier]

It reads nightstand.db read-only and runs nothing: you read the lines, then
run them (or pipe them to sh). Done and archived things stay where they
are, in nightstand.db, which is never changed or deleted.

What doesn't move: the dates (a box's rows are dated when written), how
many times each was picked up, and which was in your hands. The box takes
a pick-up only with its bite, so the thing you held is printed as set down,
with its bite in a comment for you to pick it up with.
"""

from __future__ import annotations

import argparse
import shlex
import sqlite3
import sys
from pathlib import Path


def lines(db: Path, box: Path, osier: Path) -> list[str]:
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM things WHERE status IN ('down', 'in_hand') ORDER BY set_down, id"
    ).fetchall()
    kept = conn.execute(
        "SELECT COUNT(*) FROM things WHERE status IN ('done', 'archived')"
    ).fetchone()[0]
    conn.close()
    run = ["python", str(osier / "runtime.py"), "run", "--box", str(box), "nightstand"]
    out = [f"# {len(rows)} thing(s) on your nightstand, oldest first; "
           f"{kept} done or archived stay in {db.name}"]  # fmt: skip
    for r in rows:
        if r["status"] == "in_hand":
            bite = f", its bite: {r['bite']}" if r["bite"] else ", with no bite yet"
            out.append(f"# this one was in your hands{bite}; pick it up there with "
                       "`nightstand pick NUMBER BITE`")  # fmt: skip
        out.append(shlex.join([*run, "down", "--weight", r["weight"], r["what"]]))
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="move_to_box.py",
                                 description=__doc__.split("\n\n")[1])  # fmt: skip
    ap.add_argument("--box", required=True, type=Path)
    ap.add_argument("--db", type=Path, default=None)
    ap.add_argument("--osier", type=Path, default=Path("osier"))
    o = ap.parse_args(argv)
    if o.db is None:
        from nightstand_paths import db_path

        o.db = db_path()
    if not o.db.is_file():
        print(f"refused: no nightstand at {o.db}", file=sys.stderr)
        return 2
    print("\n".join(lines(o.db, o.box.resolve(), o.osier.resolve())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
