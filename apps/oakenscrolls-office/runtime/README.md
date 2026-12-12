# Oakenscroll's Office: the runtime

One person's calibration ledger as a Willow box on their own machine: every
claim with its history mirrored in from `office.db`, mirrored again as they
write in it, and Professor Oakenscroll's weekly review of their own calls. It
runs on [osier](https://github.com/rudi193-cmd/osier), by its pin; **there
is no runtime code here**, only what is the Office's own:

| File | What it is |
|---|---|
| [office.json](office.json) | the base the box runs, what the person may add, and the house: the mirror, the voice, the reviewer's job, the questions |
| [personas/oakenscroll.md](personas/oakenscroll.md) | Professor Oakenscroll, keeper of acknowledged unknowns, as a Willow persona card |
| [questions.txt](questions.txt) | the weekly review, memoir's format |
| [osier.pin.json](osier.pin.json) | the osier this runs on, by commit |
| [tests/](tests/) | a made-up ledger written by the office's own `office_db`, mirrored, refreshed, asked and reviewed |

NASA's and the Squirrel's runtimes are the same shape. This one differs in
three ways, each the Office's own:

1. **The archive is the person's, and it changes every day.** NASA's and the
   Squirrel's are an organisation's, taken in once; a ledger is written in
   whenever a call is made or graded. `refresh` mirrors it in again.
2. **Nothing leaves the machine.** The Office's third rule. No `share`, no
   cloud model, no add-on in the base or the allowed list whose card reaches
   past the machine (a test holds this): a record of being wrong is exactly
   what should never live on someone else's server.
3. **The interview is a review, not an oral history.** The narrator is the
   person, the subject their own judgment; the professor asks how they came
   to a number, never whether they were right.

## Running it

    export WILLOW=~/github/Willow OSIER=~/github/osier

    # once: the person is their own registrar
    python $WILLOW/adapters/stdlib/share/share.py id --to ~/office-id
    python $OSIER/addons.py policy --to ~/office-policy.json --id ~/office-id \
        --org "Oakenscroll's Office" --base runtime/office.json

    # the box, from the folder office.db is kept in
    python $OSIER/runtime.py start --box ~/office/box --key ~/office-key/box.key \
        --archive ~/.willow/store/oakenscrolls-office --policy ~/office-policy.json \
        --registrar KEY
    python $OSIER/runtime.py refresh --box ~/office/box      # after making or grading calls
    python $OSIER/runtime.py ask --box ~/office/box what did I say about the bakery
    python $OSIER/runtime.py run --box ~/office/box coming-up
    python $OSIER/runtime.py interview ask --box ~/office/box --to ~/office/review

**The mirror** is Willow's own `oakenscroll` reader, which already read
`office.db` (read-only and immutable, so not even a lock file appears beside
it): each claim a paragraph, as first stated, every revision and grade after
it, and the state they fold to. Nothing here had to be exported first.

**Scoring** stays the Office's. The mirror scores nothing; the Office's own
log and Brier scores are in its web mirror (`python3 web.py`).

## The check

    WILLOW=~/github/Willow python $OSIER/house_check.py runtime

osier at its pin, Willow at osier's, office.json made into a local policy,
ruff, and these tests (they import the office's own `office_db`, with
`libs/vault-paths`).
