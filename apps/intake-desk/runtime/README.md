# The Intake Desk: the runtime

A reader's Willow box over the testimony an Intake Desk let out: only the
claims each narrator published under their own verified publication grant,
as the desk's own fail-closed export writes them, mirrored in at start and
again at refresh. It runs on [osier](https://github.com/rudi193-cmd/osier),
by its pin; **there is no runtime code here**, only what is the desk's own:

| File | What it is |
|---|---|
| [desk.json](desk.json) | the base a reader's box runs, what a reader may add, and the house: the mirror and the voice |
| [personas/riggs.md](personas/riggs.md) | Riggs, made from the desk's own [interviewers/riggs.toml](../interviewers/riggs.toml) |
| [osier.pin.json](osier.pin.json) | the osier this runs on, by commit |
| [tests/](tests/) | a session run through the desk's own code, exported, mirrored, withheld and refreshed |

The same shape as NASA's, the Squirrel's, the Office's and kitchen-pudding's
runtimes, with less in it on purpose:

1. **No interview.** The others take a narrator's words through osier's
   `interview`. Here the desk is the only way in: a statement is filed under
   the narrator's keeping grant, ruled by a witness who isn't its author,
   and leaves only by publication. An interview in the box would be a way in
   around all of that, so `memoir` is in neither the base nor the allowed
   list, and `interview` refuses (a test holds this).
2. **Withdrawal reaches the box.** A claim the desk withholds after it was
   exported is gone from the mirror and from the index at the next export
   and `refresh` (a test looks for its words in every byte of both).
   `stale-answers` says which sealed answers leaned on it.
3. **Nothing leaves.** No `share`, no cloud model. `backup` is allowed, not
   in the base: a copy can't be called back, so a claim withheld after a
   backup stays in it, and keeping one is the reader's own choice, by seal.

## Running it

    export WILLOW=~/github/Willow OSIER=~/github/osier

    # at the desk: what may leave, and only that (fails closed; logged to
    # each narrator's disclosure chain)
    python app.py export --format markdown --out ~/desk-out/testimony.md

    # the registrar, once
    python $WILLOW/adapters/stdlib/share/share.py id --to registrar-id
    python $OSIER/addons.py policy --to policy.json --id registrar-id --org "The Desk" \
        --base runtime/desk.json

    # a reader
    python $OSIER/runtime.py start --box ~/desk/box --key ~/desk-key/box.key \
        --archive ~/desk-out --policy policy.json --registrar KEY
    python $OSIER/runtime.py refresh --box ~/desk/box        # after each export
    python $OSIER/runtime.py ask --box ~/desk/box who pushed the bike

## The check

    WILLOW=~/github/Willow python $OSIER/house_check.py runtime

osier at its pin, Willow at osier's, desk.json made into a local policy,
ruff, and these tests (they import the desk's own code, with
`libs/vault-paths` and `libs/subject-consent`).

## Not yet

- **A refused export leaves the last one where it was.** When a narrator
  revokes their grant, the desk's export refuses the whole set and writes
  nothing (a test holds this), so `testimony.md` from before is still in
  the folder, and `refresh` would mirror it again. Until the desk says what
  a refused export does to the last one, delete it by hand when an export
  refuses. That is the desk's to decide, not this house's.
- **An answer the reader wrote and sealed** stays on the box's record in
  their own words, as every sealed answer does; `stale-answers` says which
  leaned on a claim since withheld. (A bite row keeps only where each
  passage was and its hash, and the question's hash, never their words.)
