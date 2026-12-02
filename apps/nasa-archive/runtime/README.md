# NASA's runtime

The North America Scootering Archive as Willow boxes: one for each member,
laid from the archive with the add-ons NASA was rebuilt from
([../box/README.md](../box/README.md)), and run on the member's own machine,
with no model and no server. Early, and not yet released: what isn't done is
under "The runtime" in [../docs/OPEN.md](../docs/OPEN.md). Every file is in
[FILES.md](FILES.md).

## The lines

1. **One willow per member.** There is no shared box. Each member keeps
   their own: the archive's files, what they add, their record and their
   key, on their own machine.
2. **Between members, only sealed answers travel,** by Willow's `share`:
   signed, checkable by whoever holds them, never the box. Two memories
   that disagree are both kept, side by side (`kept-clash`).
3. **A story is shown only by its narrator's grant** (`consent-register`):
   a nickname beside a name, who was there, what happened to them. The
   archive's own files say none of it.

## Running it

    export WILLOW=~/github/Willow        # Willow's git; the pin says which commit runs
    python willow_pin.py check
    python runtime.py start --box ~/nasa-boxes/nasa --key ~/nasa-key/nasa.key --archive ..
    python runtime.py ask   --box ~/nasa-boxes/nasa who organized the Pharaohs 30th
    python runtime.py run   --box ~/nasa-boxes/nasa people
    python runtime.py run   --box ~/nasa-boxes/nasa place-names --at ../web/data/geo.json

`start` mirrors the archive (the rally records and the site's data, one
record a passage, and the rally notes the site's pages hold only in their
script) into a pile beside the box, then lays the box with the kernel's own
`init`. The kernel writes the seal key; nothing here reads it. Keep the key
outside every box. [runtime.py](runtime.py)'s docstring has the rest.

**Fast, from osier and the provider.** `start` builds an index of the box,
kept beside it (index-cache), and `ask` answers from it in one program, as
osier's runtime does: the kernel's own passages and record row, in 0.1 s on
the archive's 1,176 files where the kernel reading the folder takes 0.8.
Willow's scripts run with their compiled code kept (the provider's
`LAUNCH`), so the kernel isn't compiled again on every run.

**What `ask` says beside each answer.** Each passage carries `lacks`, the
question's words it doesn't hold: "amerivespa 2004 moab" serves Moab's
2004 rally, lacking "amerivespa". What `ask` and `run` print goes through
privacy's scrub, emails, phone numbers, ID numbers and keys withheld and
counted; a map's point is a location to it, and is withheld too.

**The baseline**, beside the archive's own add-ons: backup and
restore-drill, tip-pin, box-health, fixity and what-changed, digest and
seals-waiting, why-not and stale-answers, timeline, first-mention,
coming-up and on-this-day, each run by `run`.

## The base

[base.json](base.json) names what every member's box runs, each with its
reason, and [willow.pin.json](willow.pin.json) pins it: Willow's commit and
every file of what runs, by SHA-256. `willow_pin.py` refuses a Willow whose
files differ; `python willow_pin.py repin --add NAME` is the one way to add
one. The base is not yet signed: there is no registrar yet. The index,
`lacks`, privacy's scrub and `run`'s reading of a card are osier's runtime's,
unchanged, as `LAUNCH` is the provider's.

## The check

    WILLOW=~/github/Willow python check.py

The pin, `ruff check`, `ruff format --check`, and the tests, on this
machine. `willow_pin.py`, `check.py` and `ruff.toml` are osier's, unchanged.
