# The Intake Desk: the runtime

A reader's Willow box over the testimony an Intake Desk let out: only the
claims each narrator published under their own verified publication grant,
as the desk's own fail-closed export writes them, a file a claim in a
folder a narrator. They come in as narrators' words (osier's `bring --as
narrators`): each claim only by its narrator's grant in this box and the
say of everyone it names, checked again at every refresh. It runs on [osier](https://github.com/rudi193-cmd/osier),
by its pin; **there is no runtime code here**, only what is the desk's own:

| File | What it is |
|---|---|
| [desk.json](desk.json) | the base a reader's box runs, what a reader may add, and the house: the voice |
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
   exported is gone from the box and from the index at the next export
   and `refresh` (a test looks for its words in every byte of both), and so
   is a narrator's whole folder when the reader's grant for them is taken
   back. `stale-answers` says which sealed answers leaned on it.
3. **Everyone a claim names has their say.** A claim that names someone
   ("Dottie said the clutch was gone") is held back on its own until that
   person's grant (`--as subject`), their sealed death, or the reader's
   word it isn't about them, while the narrator's other claims come in.
   That is why the export is a file a claim: one `testimony.md` would let
   it in with the rest, or hold the rest with it.
4. **Nothing leaves.** No `share`, no cloud model. `backup` is allowed, not
   in the base: a copy can't be called back, so a claim withheld after a
   backup stays in it, and keeping one is the reader's own choice, by seal.
5. **Every box can check a claim.** `claim-check` is in the base: a claim's
   parts against what the box holds, which passages hold all of them and
   which parts no file names. It is evidence for the docket, never a
   verdict, and it sees only what came in: a withheld claim backs nothing.

## The curator's box

Before a session, the curator starts a box of their own, with the desk's
policy, over what they gathered, read where it is kept:

    python $OSIER/runtime.py start --box curator --key curator.key \
        --policy policy.json --registrar KEY --from gathered=~/gathered/slappy
    python $OSIER/runtime.py run --box curator interview-prep draft --narrator Slappy --to questions.txt
    #   edit questions.txt: cut, reword, add, reorder
    python $OSIER/runtime.py run --box curator interview-prep propose --narrator Slappy --from questions.txt
    #   the curator seals it, with their own key (kernel.py seal ...)
    python $OSIER/runtime.py run --box curator interview-prep sheet --narrator Slappy --to sheet.md

`interview-prep` is in the base. The sheet waits on the curator's seal, and
nothing in their folder reaches a reader's box: it is theirs, not testimony
(a test holds both).

## Running it

    export WILLOW=~/github/Willow OSIER=~/github/osier

    # at the desk: what may leave, and only that, a file a claim (fails
    # closed; logged to each narrator's disclosure chain)
    python app.py export --format folders --out ~/desk-out/testimony

    # the registrar, once
    python $WILLOW/adapters/stdlib/share/share.py id --to registrar-id
    python $OSIER/addons.py policy --to policy.json --id registrar-id --org "The Desk" \
        --base runtime/desk.json

    # a reader
    python $OSIER/runtime.py start --box ~/desk/box --key ~/desk-key/box.key \
        --policy policy.json --registrar KEY
    python $OSIER/runtime.py bring --box ~/desk/box --reader markdown \
        --as narrators --from ~/desk-out/testimony
    # each narrator the desk published, sealed in this box too: the desk's
    # grant let it leave the desk, this one lets it into the box
    python $WILLOW/adapters/stdlib/consent-register/consent_register.py grant \
        --box ~/desk/box --narrator slappy --may named --held-by "The Desk" \
        --files brought-in/markdown-narrators/testimony/slappy
    python $WILLOW/kernel.py seal --box ~/desk/box proposal:...
    python $OSIER/runtime.py refresh --box ~/desk/box        # after each export
    python $OSIER/runtime.py ask --box ~/desk/box who pushed the bike

## The check

    WILLOW=~/github/Willow python $OSIER/house_check.py runtime

osier at its pin, Willow at osier's, desk.json made into a local policy,
ruff, and these tests (they import the desk's own code, with
`libs/vault-paths` and `libs/subject-consent`).

A claim held back for someone it names is let in by their own grant over
its file, which the box keeps as `CLAIM.md.txt` (the markdown reader's
text): `grant --narrator Dottie --as subject --may named --files
brought-in/markdown-narrators/testimony/slappy/CLAIM.md.txt`, or over the
narrator's folder for every claim of theirs that names her.

## A withdrawal at the desk

One consent record, the desk's, read on both sides. `export --format
folders` writes `.standing.json` beside the claims: which files may still
leave, by each claim's narrator and every narrator its docket names. When
a narrator revokes, the export refuses and writes no claim, as it always
has, but it rewrites that list over the last export, and osier's `refresh`
brings in only what the list names. So the narrator is gone from the box
and its index at the next refresh, though the reader's grant over their
folder still stands and nobody has sealed anything: narrowing waits on no
seal. A list that can't be read lets nothing of the folder in. (osier
76890dc; a test here runs it end to end.)

## Not yet

- **A grant is still given twice.** The desk's publication grant lets a
  claim leave the desk; the reader's grant in consent-register lets it into
  the box, and the reader seals it again from what the desk recorded. A
  withdrawal no longer waits on the second (below); a grant still does, by
  design, since widening waits on the reader's seal. The desk could export
  its grants for the reader to propose in one go, as the Squirrel exports
  its tree.
- **An answer the reader wrote and sealed** stays on the box's record in
  their own words, as every sealed answer does; `stale-answers` says which
  leaned on a claim since withheld. (A bite row keeps only where each
  passage was and its hash, and the question's hash, never their words.)
