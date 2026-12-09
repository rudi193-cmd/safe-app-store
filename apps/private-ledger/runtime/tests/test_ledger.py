"""Private Ledger as an osier house: the ledger exported as statements and
a budget, mirrored in, the months against the budget and what renews said
by Willow's own add-ons, a new month brought in at refresh, nothing that
leaves the machine, and Ledger's monthly look."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import APP, HERE, OSIER, addons, export, rt, run  # noqa: E402

SAID = "I wanted to cook more at home. The greengrocer went up a lot in November."


def test_the_house_is_signed_in_with_ledger_from_the_app(holder):
    sys.path.insert(0, str(APP))
    from personas import PERSONAS

    house = json.loads(holder["pol"].read_text())["house"]
    card = (HERE / "personas" / "ledger.md").read_text()
    assert house["voice"]["text"] == card and PERSONAS["Ledger"].rstrip() in card
    assert "never shame" in house["interviewer"]


def test_the_months_are_added_up_and_asked(holder):
    m = holder["box"].with_name("rui-files") / "ledger"
    text = (m / "statements" / "main-checking.csv.txt").read_text()
    assert "2026-11  spent 471.09  received 2000.00" in text, text
    got = rt("ask", "--box", holder["box"], "STREAMFLIX monthly")
    assert any("STREAMFLIX" in s["text"] for s in json.loads(got.stdout)["served"])


def test_the_budget_against_each_month(holder):
    got = rt("run", "--box", holder["box"], "budget")
    assert got.returncode == 0, got.stdout + got.stderr
    assert "food dining  budget 400.00 a month" in got.stdout, got.stdout
    assert "2026-11    455.10 of 400.00  114%  over by 55.10" in got.stdout


def test_what_is_paid_every_month(holder):
    got = rt("run", "--box", holder["box"], "subscriptions")
    assert got.returncode == 0, got.stdout + got.stderr
    assert "STREAMFLIX" in got.stdout.upper(), got.stdout


def test_a_new_month_comes_in_at_refresh(holder):
    holder["led"].add_transaction(
        holder["acct"], "2026-12-01", 2000.0, "ACME PAYROLL", "Income"
    )
    export(holder["db"], holder["out"])
    got = rt("refresh", "--box", holder["box"])
    assert got.returncode == 0 and "0 new, 1 changed, 0 gone" in got.stdout, got.stdout


def test_nothing_in_the_house_reaches_past_the_machine(holder):
    pol = json.loads(holder["pol"].read_text())
    names = [*pol["required"], *pol["allowed"]]
    cards = addons.catalog(only=names)
    assert {cards[n].network for n in names} <= {"none", "loopback"}
    assert not {"share", "openai-compatible", "sent-log"} & set(names)


def test_ledger_asks_the_monthly_look(holder, server):
    box = holder["box"]
    got = run(OSIER / "addons.py", "add", "local-model", "--box", box, "--policy",
              holder["pol"], "--registrar", holder["key"])  # fmt: skip
    assert got.returncode == 42, got.stderr
    kernel = addons.WILLOW / "kernel.py"
    subj = next(w for w in run(kernel, "out", "--box", box).stdout.split()
                if w.startswith("proposal:"))  # fmt: skip
    assert run(kernel, "seal", "--box", box, subj).returncode == 0
    folder = holder["tmp"] / "rui-months"
    folder.mkdir()
    got = rt("interview", "models", "--box", box, "--to", folder, "--may", "local")
    assert got.returncode == 0, got.stdout + got.stderr
    got = rt("interview", "ask", "--box", box, "--to", folder)
    assert "What did you want this month's money to do?" in got.stdout, got.stdout
    got = rt("interview", "answer", "--box", box, "--to", folder, "--text", SAID,
             "--local", server["url"])  # fmt: skip
    assert got.returncode == 0, got.stdout + got.stderr
    assert "Ledger would ask next: What were the extra trips" in got.stdout
    system = server["sent"][0]["messages"][0]["content"]
    assert system.startswith("# Ledger\n") and "a mirror, not a judge" in system


def test_the_base_has_a_reason_each_and_no_add_on_twice():
    doc = json.loads((HERE / "ledger.json").read_text())
    for part in ("base", "allow"):
        assert all(r.strip().endswith(".") for r in doc[part].values())
    assert not set(doc["base"]) & set(doc["allow"])
