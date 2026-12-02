# Open

What the Squirrel doesn't do yet, as a family's archive kept for the
future, in a very basic sense. Each is a question for the owner before it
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
  parent. It leaves behind everything else the Squirrel keeps: the stash
  (the fragments, with their confidence), the sources attached to each
  person, the events, the media, and the journal itself. "Your tree was
  always yours; that's just the receipt" (front-door.md) is true of the
  tree, not of what was found about it. GEDCOM has places for them
  (`SOUR`, `NOTE`, `OBJE`, `EVEN`); whether they go out, and how the
  confidence grades are carried, is open.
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

- **The source type `oral` exists, and no way to take one.** The people
  who remember are old, and nothing sits with them. Willow's memoir
  (a question at a time, the answers kept in their own words, its pace
  theirs) and the interviewer built for NASA (one follow-up at a time,
  kept only by the person's say) are the pieces; a family's question list
  isn't written.
- **Their consent, and its terms.** A grandparent's story about a living
  cousin is not only the grandparent's. Willow's consent-register keeps
  that someone agreed; who may hear it, and whether it waits until after a
  death, isn't kept anywhere yet.

## Living people

- **No one is marked living.** The usual rule when a tree is shared is to
  withhold living people's details; the Squirrel has no such mark, so an
  export carries a living cousin's birth date and place as fully as a
  great-grandparent's. A `living` mark (or a rule from the dates), and an
  export that withholds them unless asked, is open.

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
  format-rot. They keep a Willow box, and the Squirrel's tree is a
  SQLite file no box reads. The gap is the bridge, not the keeping:
  the tree, stash and journal as files a box reads (the journal is
  markdown already; Willow's family-tree reads GEDCOM), or a box laid
  over `~/.squirrel`.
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
