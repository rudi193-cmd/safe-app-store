# b17: PLSTM  ΔΣ=42
"""The ledger as statements and a budget any reader can take: plain files.

    python -m private_ledger.statements --to DIR [--db FILE]

writes, in a folder the person owns:

    DIR/statements/ACCOUNT.csv   every transaction of an account, oldest first:
                                 Date, Description, Amount. The description
                                 carries its category in brackets, and its
                                 note after it: "TESCO (Food & Dining); note:
                                 the big shop". A transaction with no account
                                 is in no-account.csv.
    DIR/budget.md                each category with a budget, as a dated line:
                                 "2026-12-02 Budget: food dining 400.00 a month
                                 (Food & Dining)".

That is the shape Willow's bank reader takes a statement in and its budget
add-on reads a budget in, so a box keeps the months and the budget against
them without this app (runtime/ledger.json). DIR/statements is this
exporter's, rewritten whole each time; one there that it didn't make is
refused. Balances and account types aren't written. The database is opened
read-only. Part of the no-egress core: it imports nothing that can talk.
"""

from __future__ import annotations

import argparse
import csv
import io
import re
import shutil
import sqlite3
import sys
import tempfile
from datetime import date
from pathlib import Path

MARK = ".private-ledger-export"


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "account"


def label(category: str) -> str:
    """A budget's name for a category, one or two words, as budget reads one."""
    words = re.findall(r"[a-z0-9]+", category.lower())
    return " ".join(words[:2]) or "other"


def described(t: sqlite3.Row) -> str:
    text = f"{t['description']} ({t['category'] or 'Other'})"
    return text + (f"; note: {t['notes']}" if t["notes"] else "")


def export(db: Path, to: Path, today: date | None = None) -> dict:
    """Write DIR/statements and DIR/budget.md; returns what was written."""
    out = to / "statements"
    if out.exists() and not (out / MARK).is_file():
        raise FileExistsError(f"{out} is there and wasn't made by this exporter")
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT t.*, a.name AS account FROM ledger_transactions t"
        " LEFT JOIN ledger_accounts a ON t.account_id = a.id ORDER BY t.date, t.id"
    ).fetchall()
    budgets = conn.execute(
        "SELECT name, budget FROM ledger_categories WHERE budget IS NOT NULL ORDER BY name"
    ).fetchall()
    conn.close()
    by: dict[str, list] = {}
    for t in rows:
        by.setdefault(slug(t["account"]) if t["account"] else "no-account", []).append(
            t
        )
    to.mkdir(parents=True, exist_ok=True)
    new = Path(tempfile.mkdtemp(dir=to, prefix=".statements-"))
    try:
        (new / MARK).write_text("written by private-ledger's statements.py\n")
        for name, ts in by.items():
            buf = io.StringIO()
            w = csv.writer(buf, lineterminator="\n")
            w.writerow(["Date", "Description", "Amount"])
            w.writerows([t["date"], described(t), f"{t['amount']:.2f}"] for t in ts)
            (new / f"{name}.csv").write_text(buf.getvalue(), encoding="utf-8")
        if out.exists():
            shutil.rmtree(out)
        new.rename(out)
    finally:
        shutil.rmtree(new, ignore_errors=True)
    day = (today or date.today()).isoformat()
    (to / "budget.md").write_text(
        "# The budget, as the ledger keeps it\n\n"
        + "".join(f"{day} Budget: {label(c['name'])} {c['budget']:.2f} a month ({c['name']})\n"
                  for c in budgets),
        encoding="utf-8",
    )  # fmt: skip
    return {"transactions": len(rows), "accounts": len(by), "budgets": len(budgets)}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m private_ledger.statements",
                                 description=__doc__.splitlines()[0])  # fmt: skip
    ap.add_argument("--to", required=True, type=Path)
    ap.add_argument("--db", type=Path, default=None)
    o = ap.parse_args(argv)
    if o.db is None:
        from private_ledger.pl_paths import db_path

        o.db = db_path()
    if not Path(o.db).is_file():
        print(f"refused: no ledger at {o.db}", file=sys.stderr)
        return 2
    try:
        said = export(Path(o.db), o.to)
    except FileExistsError as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    print(f"to {o.to}: " + ", ".join(f"{n} {k}" for k, n in said.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
