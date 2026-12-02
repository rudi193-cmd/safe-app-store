# Field Notes: the runtime

A person's notebook as a Willow box on their own machine: every note the
Field Notes TUI keeps, one markdown file a note by the app's
[`export_notes.py`](../export_notes.py), mirrored in at start and again at
refresh; Hanz, the app's own voice, asking one small question a day about
what they noticed; and the keeping a notebook needs to outlast its writer.
It runs on [osier](https://github.com/rudi193-cmd/osier), by its pin; **there
is no runtime code here**:

| File | What it is |
|---|---|
| [notebook.json](notebook.json) | the base the box runs, what the person may add, and the house: the mirror, the voice, the question's job, the questions |
| [personas/hanz.md](personas/hanz.md) | Hanz, from the app's [personas.py](../personas.py) word for word, as a Willow persona card |
| [questions.txt](questions.txt) | the question for the day, memoir's format |
| [osier.pin.json](osier.pin.json) | the osier this runs on, by commit |
| [tests/](tests/) | a made-up notebook in the TUI's own table, exported, mirrored, refreshed, asked, and a day's question |

What is the notebook's own:

1. **The interview is daily and small.** NASA's and the Squirrel's ask about
   a life; the Office's weekly, about judgment. Hanz asks once a day what
   they noticed, and the follow-up is about the detail, never what it
   meant.
2. **The archive is the person's plain text.** docs/OPEN.md said "Plain
   text. Yours forever." wasn't true while notes were rows in SQLite.
   `export_notes.py` makes it true, in a folder they own, and that folder is
   what the box reads.
3. **A notebook's best reader is its writer, later.** `on-this-day` is in the
   base: what was noticed on this date in earlier years.

## Running it

    export WILLOW=~/github/Willow OSIER=~/github/osier

    python export_notes.py --to ~/notebook           # again after writing

    python $WILLOW/adapters/stdlib/share/share.py id --to ~/notebook-id
    python $OSIER/addons.py policy --to ~/notebook-policy.json --id ~/notebook-id \
        --org "Field Notes" --base runtime/notebook.json
    python $OSIER/runtime.py start --box ~/notebook-box/box --key ~/notebook-key/box.key \
        --archive ~/notebook --policy ~/notebook-policy.json --registrar KEY
    python $OSIER/runtime.py refresh --box ~/notebook-box/box      # after each export
    python $OSIER/runtime.py run --box ~/notebook-box/box on-this-day
    python $OSIER/runtime.py interview ask --box ~/notebook-box/box --to ~/notebook/days

## The check

    WILLOW=~/github/Willow python $OSIER/house_check.py runtime

## Not yet

- **A note deleted in the app goes from the export, and so from the box at
  the next refresh** (the TUI deletes; docs/OPEN.md). An earlier backup of
  the box still holds it.
- **Two notebooks.** The export reads the TUI's table only, not the
  Postgres backend's typed notes (docs/OPEN.md).
