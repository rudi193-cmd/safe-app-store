# Changelog — The Squirrel

## Unreleased

- **An elder's words kept from machines** (2026-12-05): on osier d357c76,
  a grant may say `--not-to cloud` or `--not-to assistants`, the elder's
  own or that of anyone their story names; `suggest` asks no model that
  would be given those words, and the Provider never serves them.
- **The tree lists who a story may be about** (2026-12-05): `@squirrel:
  export known` (gated as an export, so Jeles is denied it) writes every
  person in the tree with the other names they go by, as Willow's
  consent-register `known --from` reads them; sealed by the keeper, a
  story mentioning any of them waits on that person's say. On osier
  7f6e9aa. The runtime's tests take a story about Hazel from in the box,
  to held back by the tree's listing, to let in by her sealed death.
- **A story waits on the people it names** (2026-12-05): on osier
  d023d23 (Willow main 8d5de2a), each person an elder's answer names holds it back until their
  own grant, their sealed death, or the keeper's sealed word that it
  isn't about them. The runtime's tests take a story about cousin Tobias
  from held back to asked, by his own grant.
- **An elder's words come in only by their grant** (2026-12-05): on osier
  dcc482d, a narrator's answers come into the keeper's box only through
  `bring --as narrators`, and only what their consent-register grant lets
  out; a grant can wait until after their death, which the keeper seals,
  and a withdrawal reaches the box at `refresh`. The runtime's tests take
  Gran Acorn's answer from held back, to waiting on her death, to asked.
- **Living people stay home** (2026-12-05): a `living` mark on a person
  (`edit person ID living yes|no|clear`), and unmarked, a rule from the
  dates (no death or burial, born under 110 years ago, or no dates at all).
  `export gedcom` and `export all` keep a living person's name and place in
  the tree and leave out their dates, places, bio, memorial, sources,
  events, media and stash; the GEDCOM says `RESN privacy`. `with living`
  (`--with-living`) takes everything. The journal still leaves as written.
- **`export all`** (2026-12-02): everything the Squirrel keeps, as plain
  files: the GEDCOM, every family table as JSON Lines (the stash with its
  confidence, sources, events, media), and the journal. Gated as an export,
  never written over. `@squirrel: export all`, or `python export_all.py`.
- **A runtime on osier** (2026-12-02): `runtime/`, the Squirrel as an osier
  house: the export mirrored into a keeper's Willow box, Jeles's voice, an
  elder's questions. No runtime code of its own; osier by its pin.

## 2.1.0 — 2026-07-16 · the front-facing release

The flagship bar, cleared: zero Willow, zero Postgres, zero network.

### Storage
- SQLite is the default backend — one file in `$SQUIRREL_HOME` (default
  `~/.squirrel`), auto-migrated on first connection, 779-archive source
  registry seeded from the repo. Postgres is now the opt-in Willow mode
  (`SQUIRREL_BACKEND=postgres` / `WILLOW_DB_URL`).
- The 23-cube lattice was excised — `DOMAINS`/`TEMPORAL_STATES`/depth,
  the `*_lattice_cells` tables, `place_in_lattice`/`_validate_lattice`,
  and the `WILLOW_CORE`/`user_lattice` import machinery (including the
  boot-time fake-module shim). willow-2.0 retired that model for
  canonical lanes; nothing live in the app wrote or read the cells, so
  "zero Willow" is now literal rather than "zero except a defunct import."

### Security (the stack, in the order it was wired)
- **Gate** — `sap/core/gate.py` backed by willow-gate: HMAC-bound actors
  `journal` (Steady: read/write/export) and `jeles` (Rookie: read-only,
  export denied by the trust table). `SAP_AUTHORIZED=1` grants nothing.
- **Receipts** — every tool call logged locally in the willow-data-vault
  schema; `@squirrel: receipts` reads the trail.
- **Vault** — Fernet secret store + provisioned box (0700, keys 0600);
  secrets enter by terminal prompt, never through the journal.
- **Consent + the divider** — the Privacy page: ONLINE, THE AI, THE
  TRAIL, GO QUIET. Wikipedia demoted to a deep link; the app makes zero
  outbound calls (localhost Ollama excepted), enforced by test.
- **Chokepoint** — no PII SQL outside `db/`, proven by test; GEDCOM
  export, binder, and person edits rerouted through gated functions.

### First run
- `@squirrel: demo load` / `demo clear` — the fictional Acorn line:
  nine persons, full three-generation pedigree, stash fragments.
- `@squirrel: status` reports vault and Jeles availability honestly.

### Docs
- `docs/front-door.md`, `docs/walkthrough.md`, screenshots in
  `docs/media/` taken from the app running cold in a fresh container.

## 2.0.0 — 2026-04-15 · Level 2 rebuild
Full-stack build per the April design: three-file stack, command
grammar, four era skins, GEDCOM import/export, binder, web views,
stories room. Postgres storage; SAP gate stub.

ΔΣ=42
