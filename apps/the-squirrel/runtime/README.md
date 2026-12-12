# The Squirrel's runtime

A family's tree as a Willow box on the keeper's own machine: the tree, the
stash and the journal mirrored in from the Squirrel's export, Jeles at the
desk, and an elder's own words taken a question at a time. It runs on
[osier](https://github.com/rudi193-cmd/osier), by its pin; **there is no
runtime code here**, only what is the Squirrel's own:

| File | What it is |
|---|---|
| [squirrel.json](squirrel.json) | the base every keeper's box runs, what a keeper may add, and the house: the mirror, the voice, the interviewer's job, the questions |
| [personas/jeles.md](personas/jeles.md) | Jeles the Librarian, as a Willow persona card |
| [questions.txt](questions.txt) | the questions for an elder, memoir's format |
| [osier.pin.json](osier.pin.json) | the osier this runs on, by commit |
| [tests/](tests/) | the demo Acorn family exported, mirrored and asked |

NASA's runtime ([../../nasa-archive/runtime](../../nasa-archive/runtime)) is
the same shape: osier was NASA's runtime made general, so a fix there is a
fix here.

## The lines

1. **One box per keeper.** Each keeper's tree, stash, journal, record and
   key stay on their own machine.
2. **Between relatives, only sealed answers travel,** by Willow's `share`:
   a branch sent to a cousin, checkable by them, never the box. Two
   memories that disagree are both kept (`kept-clash`).
3. **Whose key is whose is said by someone the family trusts**, the
   registrar, and checked.

## Running it

    export WILLOW=~/github/Willow OSIER=~/github/osier

    # the keeper, from the Squirrel: everything it keeps, as plain files
    python export_all.py --to ~/acorns-export        # or, in the journal: @squirrel: export all

    # the registrar (often the keeper too), once
    python $WILLOW/adapters/stdlib/share/share.py id --to registrar-id
    python $OSIER/addons.py policy --to policy.json --id registrar-id --org "The Acorns" \
        --base runtime/squirrel.json

    # each keeper
    python $OSIER/runtime.py start --box ~/acorns/box --key ~/acorns-key/box.key \
        --archive ~/acorns-export --policy policy.json --registrar KEY
    python $OSIER/runtime.py ask --box ~/acorns/box who were Hazel Acorn\'s parents
    python $OSIER/runtime.py interview ask --box ~/acorns/box --to ~/stories/gran
    python $OSIER/runtime.py suggest --box ~/acorns/box what happened to the biscuit tin
    python $OSIER/runtime.py backup --box ~/acorns/box --to /media/usb

**The export** ([../export_all.py](../export_all.py)) is the bridge
docs/OPEN.md asked for: `tree/tree.ged` (the bones), `tables/*.jsonl`
(every row of persons, relationships, sources, the stash with its
confidence, branches, events, media) and `journal/Squirrel.md`. It is gated
as an export: the keeper's, never Jeles's.

**The mirror** is three Willow readers, run by osier at `start`:
family-tree reads the GEDCOM a person a paragraph ("Hazel Acorn (@I1@):
born 1902 in Cedar Grove; father Alder Acorn (@I2@)…"), json-paths the
tables a row a passage, markdown the journal. json-paths leaves out keys
most rows share (Willow's rule, so a question isn't answered by every row),
so a table row is its values; the tree's paragraph is where "born" and
"father" are said.

**Fast.** `start` lays the Acorns in about half a second; `ask` answers
from the kept index (`python $OSIER/bench.py run --box BOX "question"`).

**Jeles** speaks `suggest` and `interview`, local first: a model in this
process, then one on this machine, and the cloud only when the keeper names
it for a question and the registrar let it in with a reason. Every reply
waits for the keeper's seal, and Jeles's follow-up question goes in an
elder's list only by the keeper's `keep`. Jeles drafts no follow-up until
the elder has said which models may (`interview models --to
~/stories/gran --may none|local|any`, kept in their folder); until then
memoir's own list goes on, and what their grant keeps from machines holds
too.

**Hazel, Aunt Hazel and Hazel Acorn.** `run fuzzy-people find --to FILE`
says which names in the tree, the stash, the journal and what was dropped
in may be one person, and why, the births beside them weighed with their
doubt (born 1902 fits "born about 1900"; 1951 doesn't, and those two are
never joined). FILE is consent-register's `known --from` listing: the
keeper cuts what isn't so and seals it, and a grant, a death or a hold
under one name is the person's under all. No birth year goes in for
them: a listing born 110 years back counts as one who has died, so that
is the keeper's to add from a record they trust. `fuzzy-people apart`
seals two names as two people, and the elder's interview asks about the
ones still open.

**An elder's interview, recorded.** Willow's `transcripts` (on the allowed
list: it needs faster-whisper and a Whisper model folder already on the
keeper's machine, and fetches and sends nothing) writes a recording as
lines by time, a track a speaker when each had a mic; `--words` with the
fuzzy-people file spells the family's names as the tree does. `bring
--reader turns --as narrators --option --questions --option
questions.txt --option --as --option "SPEAKER_01=Gran Acorn" --option
--only --option "Gran Acorn"` brings in the elder's turns alone, the
family's questions saying who asked them, and they wait on the elder's
grant like a written story. Name the elder's label by their name: a
label "Narrator" is one more person named, held back for their say.

**The elder corrects their own words.** The machine mishears: a name, a
town, a word in an accent. Read the transcript back to the elder, and
each line they want changed is a correction (`narrator-review fix`:
that line's words, what they should say, who asked, why), proposed in a
box laid over the transcript's folder with the elder's own key, so each
stands only by their seal, from their seal page. `narrator-review
mirror` writes the corrected copy beside the original, which is never
written; `bring` reads the corrected copy. A correction whose words a
new transcript no longer holds is said, never guessed.

**What the keeper drops in becomes an elder's questions on their seal.**
Start with `--from dropped=FOLDER` and the letters, clippings and photos
in it are read where they are kept. `run interview-prep draft --narrator
"Aunt Fern" --to FILE` writes questions from them and the tree (each
photo, the places and people named most, where dates disagree); the
keeper cuts what isn't so ("Mother" read as a name), `propose --from
FILE`, and seals it. `interview ask --questions
BOX/written/interview-prep/aunt-fern/questions.txt` then adds the new
questions after the Squirrel's own, once each; a list not sealed is
refused.

**An elder's words come in only by their grant.** memoir keeps their
answers in their own folder; the box reads them only through `bring
--reader markdown --as narrators`, and osier lets in only the files a
standing grant in consent-register lets out. Until then each is named,
held back, with the grant that lets it in:

    python $WILLOW/adapters/stdlib/consent-register/consent_register.py grant --box ~/acorns/box \
        --narrator "Gran Acorn" --files brought-in/markdown-narrators/gran --may named \
        --held-by "The Acorns" [--after death]
    python $WILLOW/kernel.py seal --box ~/acorns/box proposal:…     # the keeper's own seal
    python $OSIER/runtime.py refresh --box ~/acorns/box

"Not while I'm alive" is `--after death`: kept, and shown once the keeper
seals her death (`consent_register.py died --person "Gran Acorn" --on
DATE --said-by WHO`). A withdrawal (`--may none`) goes from the box at the
next `refresh`. Nothing held back is in the box, so neither `ask`, Jeles,
the Provider nor a shared answer can carry it.

**A story about a cousin is the cousin's too.** Each person an elder's
answer names (as Willow's people add-on finds them) holds it back, `it
names Tobias, who hasn't had their say`, until Tobias gives his own grant
(`grant --narrator Tobias --files FOLDER --may named --as subject`), his
death is sealed (`died`), or the keeper seals that the story isn't about
him (`not-about --person Tobias --files FILE --said-by WHO`): another
Tobias, the dog. Each is sealed by the keeper, then `refresh`.

**The tree says who the family is.** A story says "we went to see Hazel",
or "Bud", not always the way the people add-on finds a name. The journal's
`@squirrel: export known` writes everyone in the tree, one a line, with the
other names each goes by (their given name, and a nickname written in
quotes in the tree: `Joseph "Bud" Hale`). The keeper hands it to the box:

    python $WILLOW/adapters/stdlib/consent-register/consent_register.py known --box ~/acorns/box \
        --from ~/Desktop/squirrel_known_20261205.txt --said-by "the tree"

and seals each listing. From the next `refresh`, a story mentioning any of
those names waits on that person's say, as above. Given again later, the
file proposes only who is new or changed.

**Never to a machine.** Gran may want the family to read her answers and
still not want them handed to a model: her grant says `--not-to cloud`
(a model on this machine may still help) or `--not-to assistants` (no
model at all, and not an assistant through the Provider). So may anyone
her story names, in their own grant. The keeper's own `ask` still reads
them.

## The check

    WILLOW=~/github/Willow python $OSIER/house_check.py runtime

osier at its pin, Willow at osier's, squirrel.json made into a local
policy, ruff, and these tests (they need the Squirrel's own requirements).

## Not yet

- **Living people** stay home by the export: a living cousin comes into
  the box as a name in the tree and nothing more (export_all's docstring
  has the rule). What they say in the journal goes as written. See
  [../docs/OPEN.md](../docs/OPEN.md).
- **Photos** are paths in `media`; the files aren't copied into the export.
