# Open

What the Squirrel doesn't do yet, as a family's archive kept for the
future, in a very basic sense. Ideas no house has taken up yet are in the
store's [ideas](../../../docs/ideas.md). Each is a question for the owner before it
is built. Gathered 2026-12-02, by the same step back as NASA's
([apps/nasa-archive/docs/OPEN.md](../../nasa-archive/docs/OPEN.md),
"Keeping it for the future"), from the code as it stands: the journal's
commands, `db/`, `gedcom/exporter.py`, `sap/core/vault.py`,
[front-door.md](front-door.md) and [walkthrough.md](walkthrough.md).
Bugs are in [BUGS.md](BUGS.md) (none open); the gap ledger's own open
questions are in [design/gap-ledger.md](design/gap-ledger.md) §5 and
aren't copied here.

A family tree is a community archive with one keeper and a long future:
the people it is for are mostly not born yet. Little of what follows is
software.

## What leaves with you, and what doesn't

- **The export carries the bones, not the stories.** `export gedcom`
  writes each person's name, birth, death and burial, and who is whose
  parent. Since 2026-12-02 `export all` carries the rest beside it, as
  plain files: every family table as JSON Lines (the stash with its
  confidence, sources, events, media) and the journal
  ([export_all.py](../export_all.py)). Whether the GEDCOM itself carries
  them too (`SOUR`, `NOTE`, `OBJE`, `EVEN`), so other genealogy software
  sees them, and how the confidence grades go there, is still open.
- **Which record says so.** A source is attached to a person, never to a
  fact: nothing says the birth year came from the census and the place
  from a gravestone. Genealogy's standard is a citation per fact, so a
  grandchild can check it, or find where two records disagree. Willow's
  family-tree card reads GEDCOM that way ("which record says so"); the
  Squirrel doesn't keep it.
- **Dates that admit doubt.** Birth and death dates are free text, so
  "about 1880", "before 1902" and "1880" sort and compare as strings.
  Willow's fuzzy-dates keeps such dates with their doubt (EDTF). Open.

## The photos and the papers

- **A photo is a path, not a keeping.** `media` stores where a file was
  (`file_path`), not the file: move or lose it and the record points at
  nothing, and no fixity says it changed. And there is no journal command
  to attach one: `media` and `events` have tables and tests but nothing to
  add to them (the commands are add person, link, stash, bind, tree,
  show, search, find sources, import/export gedcom, gaps, receipts,
  status, demo, mode, skin). Whether the Squirrel copies a family's
  scans into the box, and how a photo and a story get in from the
  journal, is open.
- **Who is in the photo.** The shoebox's real puzzle: faces with no
  names, and the one aunt who knows. Nothing records "unknown, back row,
  third from left" as a gap the ledger tracks, or asks someone about it.

## The elders' own words

- **The source type `oral` exists; the journal still takes none.** The
  people who remember are old. The keeper's box can now sit with them
  (osier's `interview`, a question at a time from the family's list in
  runtime/questions.txt, its pace theirs), and a recording can come in
  (below); the journal's own `oral` source has no way in from either.
- **A recorded interview, and what it still lacks** (2026-12-06; how it
  came about, and the test on public oral histories, are in the store's
  [ideas](../../../docs/ideas.md#voice-input)). A recording is transcribed
  on the keeper's machine (`transcripts`, on the allowed list) and a
  transcript read by `turns`, the narrator's turns alone, waiting on their
  grant. Since 2026-12-06 the narrator corrects their own transcript
  (`narrator-review`, in the base): one line's words each, made only once
  they seal it in a box over their own folder, the original kept; each
  is salted and asked about by its file, never its words, and `forget
  --file` lists what to delete when a narrator asks to go. A child's
  grant is given by a parent or guardian until the day they come of age
  (consent-register's `--of-age`). Still open: a one-track recording's lines have no speaker until someone marks
  them, and a correction is typed at a command line, not yet a page the
  narrator reads and taps; a speaker's label typed wrong is
  said, never joined, until `--as` joins it; the small Whisper model
  mishears ("join an 80" for the Navy), and a larger one isn't tried.
- **Their consent, and its terms.** Since 2026-12-05 an elder's words
  come into the keeper's box only by their grant (osier's `bring --as
  narrators`), a grant can wait until after their death (`--after death`,
  shown once the keeper seals the death), and a withdrawal reaches the box
  at `refresh`. A grandparent's story about a cousin waits on the
  cousin too: their own grant, their sealed death, or the keeper's sealed
  word it isn't about them. The tree lists the family (`export known`,
  given names and quoted nicknames too), so a story naming anyone in it
  waits, whether the people add-on finds the name or not. What is still
  open: someone the tree doesn't have, or a name it doesn't hold ("my
  brother" is listed only by the keeper, `known --in` a narrator's
  folder), holds nothing beyond the grandparent's grant; and who may hear
  it is kept only for machines (`--not-to cloud` or `assistants`): a
  circle of people (the family, not the public) isn't.

## Living people

- **Marked, and kept home** (2026-12-05). A person is treated as living
  by the keeper's mark (`@squirrel: edit person ID living yes|no|clear`),
  or, unmarked, when the tree holds no death or burial and no birth year
  110 or more years back; with no dates at all, living, the cautious side.
  Both exports keep a living person's name and place in the tree and
  nothing else: no dates, places, bio or memorial, `RESN privacy` in the
  GEDCOM, and their sources, events, media and stash rows left out, unless
  the keeper asks `with living`. So a keeper's box, and any answer shared
  from it, holds none of it either.
- **The 110-year line is the owner's** (2026-12-05): a person born 110
  or more years back is taken to have died, with no record of it needed.
  It lets an elder's story out too: `export known` ends such a person's
  line `born YEAR` (never a living person's year, and for two of one name
  only when both are past it), and once the keeper seals the listing, a
  story naming them comes in at `refresh` with no death sealed. A death the
  tree records with a year ends the line `died YEAR` the same way; a death
  known only by a burial or a place, with no year, still waits on the
  keeper's own `died`.
- **What is still open.** The journal leaves as written: it is free text,
  and a line typed about a living cousin goes with it. Whether a person
  with no dates whose child died long ago should still count as living
  (the rule doesn't look at relatives), and whether the living's names
  should leave too (some trees write "Living Acorn") are the owner's.

## Sharing with family

- **One keeper, one machine.** Genealogy is done by cousins: one has the
  letters, another the Bible, a third did the census years. There is no
  way to send a branch to a cousin, take theirs in, or say where two
  trees disagree. GEDCOM import is one way: each person in a cousin's
  file comes in as a fragment in the stash, to be bound by hand, and
  their relationships don't come in at all.
  Willow's share (a sealed package by any carrier), fair-merge and
  kept-clash are the pieces; which a family uses is open.

## After the keeper

- **Deleting the folder is a complete exit, and so is losing it.** The
  whole archive is `~/.squirrel` on one machine, and nothing says to keep
  a copy elsewhere. Willow already has the keeping: backup (a checked
  zip), restore-drill (proof it restores), three-two-one (three verified
  copies, two kinds of storage, one away from home), fixity and
  format-rot. They keep a Willow box, and the Squirrel's tree was a
  SQLite file no box reads. The bridge is built (2026-12-02): `export all`
  writes the tree, stash and journal as files, and
  [runtime/](../runtime/README.md) mirrors them into a keeper's box on
  osier, where those add-ons are its base. What is open is when: nothing
  exports on its own, so the box is as fresh as the last export.
- **The key that never leaves the house.** The vault's key is made
  locally and never copied, by design (sap/core/vault.py). That is right
  against an agent carrying it out, and it means that when the machine
  dies, or its owner does, what the vault holds goes with them. What the
  vault holds is little today (the operator's fingerprint), but anything
  put there later will need an heir. How a key is handed on (written
  down and kept with a will, split between two relatives, or nothing kept
  there that an heir would need) is open.
- **Who gets the tree.** A family archive is inherited. Nothing names an
  heir, or leaves them a page saying what this is, where it is, how to
  open it, and what to do with it. No Willow add-on does this either:
  `handover` is where a project stands, for the next worker, not a
  letter to an heir. It is the one piece of the keeping the house hasn't
  built.
- **A copy that needs none of this software.** Fifty years on, Python and
  the Squirrel may be gone. A GEDCOM file survives (genealogy software has
  read it for forty years); the stories, photos and journal don't, until
  they leave in plain files too. A printed family book (each person's
  page: dates, sources, photos, stories) is the copy every relative can
  keep; Willow's print makes such a page. A deposit for a library or a
  genealogical society (RO-Crate, which Willow's ro-crate makes) is
  another. Neither exists yet.

## A way in

- **The journal's grammar.** The web page is friendly, but adding a family
  is typing commands (`link Hazel Acorn → parent → Alder Acorn`). The
  relative most likely to keep the tree after the keeper may never learn
  it. A form to add a person and a parent, beside the journal, is open.

## Promotion

- **The repo it was promoted to isn't the host's yet.** `promotion.json`
  names `rudi193-cmd/the-squirrel` with `host_repointed: false` (7 of 9
  gates), and the store's keeping record says `gated`. Whether the
  Squirrel moves out of the playground is the store's decision, recorded
  under `stores/python/`.

ΔΣ=42
