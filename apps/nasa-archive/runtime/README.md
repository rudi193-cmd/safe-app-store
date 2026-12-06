# NASA's runtime

The North America Scootering Archive as Willow boxes: one for each member,
laid from the archive with the add-ons NASA was rebuilt from
([../box/README.md](../box/README.md)), and run on the member's own
machine, with no model and no server. It runs on
[osier](https://github.com/rudi193-cmd/osier), Willow for a group of
people, by its pin ([osier.pin.json](osier.pin.json)), with
[Model-Context-Provider](https://github.com/rudi193-cmd/Model-Context-Provider)
pointed at the box for an assistant and a seal page. **There is no runtime
code here**, only what is NASA's own: [base.json](base.json) (the base, what
a member may add, and the house: how the archive is mirrored in, Riggs's
voice, the interviewer's job, the questions), [personas/riggs.md](personas/riggs.md),
[questions.txt](questions.txt) and the tests. This folder was osier's
runtime copied whole until 2026-12-02; that runtime became osier's, made
general, and the Squirrel's ([../../the-squirrel/runtime](../../the-squirrel/runtime))
is the same shape. Early, and not yet released: what isn't done is under
"The runtime" in [../docs/OPEN.md](../docs/OPEN.md). Every file is in
[FILES.md](FILES.md).

## The lines

1. **One willow per member.** There is no shared box. Each member keeps
   their own: the archive's files, what they bring in, their record and
   their key, on their own machine.
2. **Between members, only sealed answers travel,** by Willow's `share`:
   signed, checkable by whoever holds them, never the box. Two memories
   that disagree are both kept, side by side (`kept-clash`).
3. **Whose key is whose is said by someone the members trust, and checked,
   never assumed** (the registry). And a story is shown only by its
   narrator's grant (`consent-register`): the archive's own files say none
   of it.

## The policy and the registry

osier's. A registrar (the archive's keeper, or whoever the
members choose) makes a `share` identity, never a seal key, and signs two
things with it:

- **the policy** (`addons.py policy --base base.json`): the base every
  member's box runs and what a member may add by their own seal, every
  add-on pinned by its files' SHA-256 at the Willow osier runs, and NASA's
  house with them, signed;
- **the registry** (`registry.py`): each member's name bound to their
  `share` key, a name never moved quietly, a key revoked with its reason.

The base is the archive's own add-ons and a baseline (backup, tip-pin,
box-health, fixity, digest, why-not and the rest). The allowed list is how
a member brings their own memories in: mail, chats, texts, Facebook's and
Instagram's exports, photos' metadata, scans, transcripts of an oral
history, a ride's GPX, pages saved from scoot.net, a citation library.
A member may also check a claim or a quote against the archive. Nothing
in either reaches past the machine or hands a passage to an assistant.

## Running it

    export WILLOW=~/github/Willow OSIER=~/github/osier    # the gits; the pins say which commits run
    python $OSIER/house_check.py .

    # the registrar, once
    python $WILLOW/adapters/stdlib/share/share.py id --to keeper-id
    python $OSIER/addons.py policy --to policy.json --id keeper-id --org NASA --base base.json
    python $OSIER/registry.py open --to registry.jsonl --id keeper-id --org NASA

    # each member
    python $OSIER/runtime.py start --box ~/nasa/box --key ~/nasa-key/nasa.key --archive .. \
        --policy policy.json --registrar KEEPERKEY --registry registry.jsonl
    python $OSIER/runtime.py ask   --box ~/nasa/box who organized the Pharaohs 30th
    python $OSIER/runtime.py run   --box ~/nasa/box people
    python $OSIER/runtime.py bring --box ~/nasa/box --reader chats --as phone --from ~/exports/whatsapp
    python $OSIER/runtime.py receive --box ~/nasa/box --package answer.pkg
    python $OSIER/runtime.py backup --box ~/nasa/box --to /media/usb

`start` mirrors the archive (the rally records and the site's data, one
record a passage, and the rally notes the site's pages hold only in their
script) into the pile, lays the box with the kernel's own `init` (the
kernel writes the seal key; nothing here reads it), makes the member's
`share` identity beside the box and prints its key for the registrar to
register, copies a first-day words list, and builds the index. `bring`
takes in a member's own files by a reader the policy holds, or one they
added by their seal. `receive` checks an answer another member sealed and
sent, and says by the registry who signed it. osier's runtime.py's
docstring has the rest.

**Fast.** `ask` answers from the kept index in one program (osier's):
0.07 s a question on the archive's 1,176 files, where the kernel reading
the folder takes 0.8. Willow's scripts run with their compiled code kept
(the provider's `LAUNCH`). `python $OSIER/bench.py run --box BOX
"question"` times it, and `bench.py compare` says whether a change made it
faster.

**What `ask` says beside each answer.** Each passage carries `lacks`, the
question's words it doesn't hold: "amerivespa 2004 moab" serves Moab's
2004 rally, lacking "amerivespa". What `ask` and `run` print goes through
privacy's scrub; a map's point is a location to it, and is withheld too.

## Riggs, local first and the cloud second

    python $OSIER/runtime.py suggest --box ~/nasa/box what broke on the way to Moab

The old app's Riggs comes over as a Willow persona card,
[personas/riggs.md](personas/riggs.md): the public Riggs's voice and the
five principles (Names Given Not Chosen, Someone Always Stops, Grief Makes
Space, Corrections Not Erasure, Recognition Not Instruction), compiled by
`persona-card` with its hash on the member's record. `suggest` asks a
model in that voice, in the old app's order, local first:

1. a model loaded in this process (`--weights`, a file the policy pins);
2. a model server on the member's machine (Ollama, LM Studio, llama.cpp's
   server), found on its own port;
3. the cloud, only when the member names it for the question (`--cloud URL
   --model NAME`), and only when the registrar let it in, with the reason
   signed into the policy, and the member added it by their seal:

       python $OSIER/addons.py policy --to policy.json --id keeper-id --org NASA \
           --allow openai-compatible --let let.json   # {"let": {"openai-compatible": "why"}}

Each is given only what the kernel's bite served, answers only from it,
and cites it; a reply that cites nothing is proposed to no one, and one
that does waits for the member's seal. Riggs never answers for the
archive: a member does, by sealing.

## A narrator's grant

A narrator's answers come into a member's box only by their grant, the
same rule as the Squirrel's (osier's `bring --as narrators`): their folder
is read beside the box, and only what a standing grant in consent-register
lets out goes where the box reads, so `ask`, Riggs, the Provider and a
shared answer never carry the rest. markdown, which reads memoir's
answers, is in what a member may add (by their own seal: `addons.py add
markdown`), then:

    python $OSIER/runtime.py bring --box ~/nasa/box --reader markdown --as narrators --from ~/stories/sam
    python $WILLOW/adapters/stdlib/consent-register/consent_register.py grant --box ~/nasa/box \
        --narrator Sam --files brought-in/markdown-narrators/sam --may named --held-by NASA [--after death]
    python $WILLOW/kernel.py seal --box ~/nasa/box proposal:…        # the member's own seal
    python $OSIER/runtime.py refresh --box ~/nasa/box

People die wherever an archive keeps their words: a grant `--after death`
is kept and shown once the member seals the narrator's death
(`consent_register.py died --person Sam --on DATE --said-by WHO`). A
withdrawal goes from the box at the next `refresh`. A story names other
riders, and each holds it back until they have had their say: their own
grant (`--as subject`), their sealed death, or the member's sealed word
that the story isn't about them (`not-about`). A rider who will have
their words read by members but never handed to a model says so in
their grant: `--not-to cloud` (Riggs may still draft on this machine) or
`--not-to assistants` (no model at all, and not an assistant through the
Provider).

## Riggs interviews

    python $OSIER/runtime.py interview ask    --box ~/nasa/box --to ~/stories/sam
    python $OSIER/runtime.py interview models --box ~/nasa/box --to ~/stories/sam --may local
    python $OSIER/runtime.py interview answer --box ~/nasa/box --to ~/stories/sam --text "..."
    python $OSIER/runtime.py interview keep   --box ~/nasa/box --to ~/stories/sam

Willow's `memoir` does the asking: one narrator, their own folder, a
question at a time from [questions.txt](questions.txt) (copied into their
folder the first time, theirs after), each answer kept as a file in their
own words. Under a follow-up, their earlier answer is quoted and the
archive's lines near it are shown, a prompt for the memory. The pace is
theirs: a question a week, or a line in their list sets it (`every: 1`
a question a day, `every: 0` whenever they ask), and it stays set.

After each answer Riggs drafts one follow-up to what they said, by the
same tiers as `suggest` (this process, a server on this machine, the cloud
only when named, and then their words go with it), and only the ones the
member said may: `interview models --may none|local|any`, kept in their
folder. Until they say, no model drafts, and memoir's own list goes on.
What their grants keep from the cloud or from every model holds too, and
the archive passages he is shown leave out files kept from his tier. He is shown the
question, the answer and at most three of the archive's passages near it,
as `ask` serves them, and told to ask, never to tell. His question waits;
`keep` puts it in their list under the question answered, marked as his
(`keep --text` in the member's own words), and memoir asks it next. `drop`
lets it go. Nothing Riggs says goes in a list, or a box, but by the
member's keep.

## What a member drops in

    python $OSIER/runtime.py start --box ~/nasa/box ... --from dropped=~/nasa-drop
    python $OSIER/runtime.py run --box ~/nasa/box interview-prep draft   --narrator Sam --to ~/sam-draft.txt
    python $OSIER/runtime.py run --box ~/nasa/box interview-prep propose --narrator Sam --from ~/sam-draft.txt
    python $OSIER/runtime.py interview ask --box ~/nasa/box --to ~/stories/sam \
        --questions ~/nasa/box/written/interview-prep/sam/questions.txt

Letters, flyers and photos a member drops in a folder are read where they
are kept, beside the archive. Willow's `interview-prep` drafts questions
from both: each photo by name, then the places and people named most (the
narrator left out), then where two papers give one thing different dates.
The member edits the draft (`people` takes a capitalised word for a name
now and then) and seals it with the kernel's own `seal`; nothing is asked
before. Given to `interview ask`, the sealed list adds its new questions
at the end of the narrator's, once each; NASA's own stay as they were,
at the member's pace. A list not sealed, or changed since, is refused.
place-names finds a place by its shape ("Coldbrook, NE"), so a town
written alone in a letter may not be asked about.

## Names that may be one person

    python $OSIER/runtime.py run --box ~/nasa/box fuzzy-people find --to ~/wren.txt
    python $OSIER/runtime.py run --box ~/nasa/box consent-register known --from ~/wren.txt --said-by "the member"

A letter says Wren, the archive Wren Halloway. Willow's `fuzzy-people`
says which names may be one person and why (a first name only one full
name has, a nickname's family word, an initial, one letter apart), and
never joins two whose births can't meet. Its file is consent-register's
listing: the member cuts what isn't so, and seals it; then a grant, a
death or a hold under one name is the person's under all of them, and
the pair is not suggested again. `fuzzy-people apart` seals two names as
two people. interview-prep asks the narrator about the ones still open.

## A recorded interview

    pip install -r $WILLOW/adapters/deps/transcripts/requirements.txt   # once, and only for this
    python $WILLOW/adapters/deps/transcripts/transcripts.py mirror --from ~/recordings --to ~/kit-transcript \
        --model ~/models/whisper-turbo --channels "Interviewer=left; Kit=right" --words ~/wren.txt
    python $OSIER/runtime.py bring --box ~/nasa/box --reader turns --as narrators --from ~/kit-transcript \
        --option --questions --option questions.txt --option --only --option Kit

A rally story told aloud comes in as Kit's own words. Willow's
`transcripts` (on the allowed list: it needs faster-whisper, and a
Whisper model folder already on the member's machine; nothing is
fetched, nothing sent) writes the recording out as lines by time; with a
mic each, a stereo track a speaker, every line under the name of who
said it, never a guess. `turns`, in the base, reads that transcript, or
one WhisperX or noScribe wrote: the questions on NASA's list (or the
member's sealed one) say who interviewed, and `--only` keeps Kit's turns,
so the questions put to Kit stay out. Kit's label is Kit's name (`--as
S01=Kit` for a labelled transcript): a label "Narrator" would be one
more person the story names, held back for their say. Then it waits, as
any narrator's words do, for Kit's grant.

    python $WILLOW/kernel.py init --box ~/kit-review --from heard=$HOME/kit-transcript --key ~/kit.key  # Kit's own key
    python $WILLOW/adapters/stdlib/narrator-review/narrator_review.py fix --box ~/kit-review \
        --file heard/tape-1.txt --line 12 --was "an 80" --to "the Navy" --by Kit --why misheard
    python $WILLOW/adapters/stdlib/narrator-review/narrator_review.py mirror --box ~/kit-review \
        --from ~/kit-transcript --to ~/kit-corrected

Kit corrects Kit's own words. Read back, each line the machine misheard is
one correction, that line's words and what they should say, proposed in a
box over the transcript with Kit's key: it stands only by Kit's seal, on
Kit's seal page. `mirror` writes the corrected copy; the transcript the
machine wrote is never changed, and the record keeps what each line said
before. `bring` then reads `~/kit-corrected`.

## The provider

    PROVIDER=~/github/Model-Context-Provider python $OSIER/runtime.py provider --box ~/nasa/box

Model-Context-Provider is used as it is, at the commit osier's
provider.pin.json names, never copied. `provider`
runs its set-up check on the member's box, which says what to paste to let
an assistant (Claude Code, Cursor) ask the box over MCP, and prints the
line that starts the seal page, where the member's own click carries out
the kernel's seal. It starts nothing itself.

## The check

    WILLOW=~/github/Willow python $OSIER/house_check.py .

osier at its pin, Willow at osier's, base.json made into a local policy,
ruff (osier's rules), and these tests, on this machine.
