"""statements.py: each account a statement CSV whose descriptions carry
their category and note, the budget as dated budget lines, the folder
rewritten whole, one it didn't make refused, the ledger never changed."""

from __future__ import annotations

from datetime import date

import pytest

from private_ledger.db import LedgerDB
from private_ledger.schema import init_ledger
from private_ledger.statements import export, main


@pytest.fixture
def ledger(tmp_path):
    db = tmp_path / "private-ledger.db"
    init_ledger(str(db))
    led = LedgerDB(str(db))
    led.add_account("Main Checking", "checking", 0.0)
    acct = led.get_accounts()[0]["id"]
    led.add_transaction(
        acct, "2026-11-02", -45.20, "TESCO STORES", "Food & Dining", "the big shop"
    )
    led.add_transaction(acct, "2026-11-01", 2000.0, "ACME PAYROLL", "Income")
    led.add_transaction(None, "2026-11-05", -3.50, "PARKING", "Transportation")
    return db


def test_statements_and_budget_in_the_readers_shapes(ledger, tmp_path):
    before = ledger.read_bytes()
    said = export(ledger, tmp_path / "out", today=date(2026, 12, 2))
    assert said == {"transactions": 3, "accounts": 2, "budgets": 7}
    main_csv = (tmp_path / "out" / "statements" / "main-checking.csv").read_text()
    assert main_csv.splitlines() == [
        "Date,Description,Amount",
        "2026-11-01,ACME PAYROLL (Income),2000.00",
        "2026-11-02,TESCO STORES (Food & Dining); note: the big shop,-45.20",
    ]
    assert (
        "PARKING (Transportation)"
        in (tmp_path / "out" / "statements" / "no-account.csv").read_text()
    )
    budget = (tmp_path / "out" / "budget.md").read_text()
    assert "2026-12-02 Budget: food dining 400.00 a month (Food & Dining)\n" in budget
    assert "Income" not in budget
    assert ledger.read_bytes() == before


def test_again_rewrites_statements_and_refuses_a_folder_it_did_not_make(
    ledger, tmp_path
):
    export(ledger, tmp_path / "out")
    (tmp_path / "out" / "statements" / "stale.csv").write_text("x")
    export(ledger, tmp_path / "out")
    assert not (tmp_path / "out" / "statements" / "stale.csv").exists()
    (tmp_path / "theirs" / "statements").mkdir(parents=True)
    with pytest.raises(FileExistsError):
        export(ledger, tmp_path / "theirs")
    assert main(["--to", str(tmp_path / "theirs"), "--db", str(ledger)]) == 2
