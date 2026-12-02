# Private Ledger: the runtime

A person's money as a Willow box on their own machine: the ledger written
out as statements and a budget by the app's own
[`statements.py`](../src/private_ledger/statements.py), mirrored in at start
and again at refresh; the months, the budget against them and what renews,
said by Willow's own money add-ons; and Ledger, the app's own voice, for a
monthly look. It runs on [osier](https://github.com/rudi193-cmd/osier), by
its pin; **there is no runtime code here**:

| File | What it is |
|---|---|
| [ledger.json](ledger.json) | the base the box runs, what the person may add, and the house: the mirror, the voice, the look's job, the questions |
| [personas/ledger.md](personas/ledger.md) | Ledger, from the app's [personas.py](../personas.py) word for word, as a Willow persona card |
| [questions.txt](questions.txt) | the monthly look, memoir's format |
| [osier.pin.json](osier.pin.json) | the osier this runs on, by commit |
| [tests/](tests/) | a made-up ledger written by the app's `LedgerDB`, exported, mirrored, budgeted, refreshed, and a month's look |

What is the ledger's own:

1. **The export is shaped for Willow's readers, not for a box in general.**
   Each account is a statement CSV `bank` reads (the category in brackets
   in each description, the note after it), and each budgeted category a
   dated budget line `budget` reads, its markers the category's own name.
   So the months, the budget against them (`run budget`) and what is paid
   every month (`run subscriptions`) are Willow's add-ons' work, not this
   app's. The export is in the app's no-egress core, held by its test.
2. **The look is monthly, and never advises.** "The budget is a mirror, not
   a judge" is Ledger's own line; the interviewer is told never to advise
   or shame, and `budget` only does arithmetic.
3. **Nothing leaves.** No share, no cloud model (a test holds this).

## Running it

    export WILLOW=~/github/Willow OSIER=~/github/osier

    python -m private_ledger.statements --to ~/money          # again after each month

    python $WILLOW/adapters/stdlib/share/share.py id --to ~/money-id
    python $OSIER/addons.py policy --to ~/money-policy.json --id ~/money-id \
        --org "Private Ledger" --base runtime/ledger.json
    python $OSIER/runtime.py start --box ~/money-box/box --key ~/money-key/box.key \
        --archive ~/money --policy ~/money-policy.json --registrar KEY
    python $OSIER/runtime.py refresh --box ~/money-box/box
    python $OSIER/runtime.py run --box ~/money-box/box budget
    python $OSIER/runtime.py run --box ~/money-box/box subscriptions
    python $OSIER/runtime.py interview ask --box ~/money-box/box --to ~/money/months

## The check

    WILLOW=~/github/Willow python $OSIER/house_check.py runtime

## Not yet

- **Balances and account types** aren't written out; a statement says what
  moved, not what is left.
- **A budget line is dated the day of the export**, so `budget` reads every
  month against today's budget; the ledger keeps no history of what the
  budget was.
