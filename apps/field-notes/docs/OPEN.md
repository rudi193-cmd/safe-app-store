# Open

What Field Notes doesn't do yet, as a person's notebook kept for the
future, in a very basic sense: the same step back as NASA's and the
Squirrel's (`apps/nasa-archive/docs/OPEN.md`,
`apps/the-squirrel/docs/OPEN.md`). Each is a question for the owner.
Ideas no house has taken up yet are in the store's
[ideas](../../../docs/ideas.md).
Gathered 2026-12-02 from `app.py`, `notes_db.py` and `fieldnotes_paths.py`.

A notebook kept for years is a diary in all but name: the person who reads
it last is usually not the one who wrote it.

## "Plain text. Yours forever." isn't true yet

- **The notes are rows in SQLite, not text.** The TUI keeps each note's
  title and body in a database (`field-notes.db`, under the vault root by
  `vault_paths`; the README's `~/.willow/field-notes.db` is the old
  place). There is no export, so "plain text" needs a SQLite reader to
  get back. One markdown file per note in a folder the person owns would
  be plain text in fact, and a Willow box could read that folder as it is
  (Willow's `notes` and `markdown` readers).
- **An edit overwrites, and a delete is gone.** `save_note` rewrites the
  body in place and `delete_note` removes the row: no history of what a
  note said before, and no way back from a wrong key. The store's own law
  is "archive, don't delete", and the Willow-backed `notes_db.py` already
  marks a note deleted (`is_deleted`) instead. The TUI doesn't.

**Begun, 2026-12-02:** `export_notes.py` writes each note the TUI keeps as
a markdown file of its own, in a folder the person owns (rewritten whole
each time; the database is opened read-only), and [`runtime/`](../runtime/)
is a house on osier that reads that folder as a box, with a backup, a
restore drill and three-two-one. The edit-overwrites and delete-is-gone
points below still stand: the export follows the TUI.

## Two notebooks in one folder

- **The TUI and the Willow backend keep different notes.** The TUI has
  title and body. `notes_db.py` has a type (observation, thought, quote,
  task, weather, location), tags, a place with coordinates, the weather,
  and `binder_ingested_at` for The Binder. Nothing moves a note from one
  to the other, so "feeds into The Binder" (README) is true only of the
  backend the TUI doesn't use. Which is the notebook is open.
- **No tests** of the TUI. `tests/test_export_notes.py` holds the export.

## After the writer

- **No backup, and no heir.** One file on one machine. Nothing says to
  keep a copy elsewhere. Willow has the keeping (backup, restore-drill,
  three-two-one, fixity), for a box; notes kept as markdown files in a
  folder (above) would be a box's pile as they stand, and kept by all of
  it with nothing written here. No add-on names an heir, and nothing here
  names who should have the notebook,
  or which notes are private (`lattice_cells.is_sensitive` exists in the
  backend; the TUI has no mark). A notebook is often handed on whole, or
  burned whole; the app can't do either on purpose.
