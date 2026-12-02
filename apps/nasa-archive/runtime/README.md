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
outside every box. `ask` is the kernel's answer, unchanged. `run` runs an
add-on from the base on the box. [runtime.py](runtime.py)'s docstring has
the rest.

## The base

[base.json](base.json) names what every member's box runs, each with its
reason, and [willow.pin.json](willow.pin.json) pins it: Willow's commit and
every file of what runs, by SHA-256. `willow_pin.py` refuses a Willow whose
files differ; `python willow_pin.py repin --add NAME` is the one way to add
one. The base is not yet signed: there is no registrar yet.

## The check

    WILLOW=~/github/Willow python check.py

The pin, `ruff check`, `ruff format --check`, and the tests, on this
machine. `willow_pin.py`, `check.py` and `ruff.toml` are osier's, unchanged.
