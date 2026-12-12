# The Nightstand: the runtime

A person's nightstand as a Willow box on their own machine, by Willow's own
[`nightstand`](https://github.com/willow-memory/willow/tree/main/adapters/stdlib/nightstand)
add-on: the app's three rules (at most one thing in hand, the bite not the
thing, nothing deleted), each move a row on the box's record. It runs on
[osier](https://github.com/rudi193-cmd/osier), by its pin; **there is no
runtime code here**:

| File | What it is |
|---|---|
| [nightstand.json](nightstand.json) | the base the box runs and what the person may add; its house is empty |
| [osier.pin.json](osier.pin.json) | the osier this runs on, by commit |
| [tests/](tests/) | an evening and a morning through osier's `run`, the app's own nightstand moved over, a backup |

The other houses each bring something in: an archive mirrored, a voice, an
interview. This one brings nothing in, on purpose. **The box is the
nightstand.** There is no archive (`start --archive` is refused), no voice
and no interview: what a heavy evening needs is somewhere to put things
down, not someone to talk to. What the box adds is what the app lacks: a
checked backup and a restore drill, and the person's own notes and journal
readable beside the nightstand, if they bring them.

## Running it

    export WILLOW=~/github/Willow OSIER=~/github/osier

    # once: the person is their own registrar
    python $WILLOW/adapters/stdlib/share/share.py id --to ~/nightstand-id
    python $OSIER/addons.py policy --to ~/nightstand-policy.json --id ~/nightstand-id \
        --org "The Nightstand" --base runtime/nightstand.json
    python $OSIER/runtime.py start --box ~/nightstand/box --key ~/nightstand-key/box.key \
        --policy ~/nightstand-policy.json --registrar KEY

    # at night
    python $OSIER/runtime.py run --box ~/nightstand/box nightstand down --weight heavy "the tax return"
    # in the morning
    python $OSIER/runtime.py run --box ~/nightstand/box nightstand one
    python $OSIER/runtime.py run --box ~/nightstand/box nightstand pick one "find last year's forms"

**From the app.** [`../move_to_box.py`](../move_to_box.py) prints the lines
that set down, in the box, what is still on the app's nightstand, oldest
first, each with its weight. It reads `nightstand.db` read-only and runs
nothing; done and archived things stay in it.

**Where the box differs from the app** is Willow's card's to say: a bite is
required to pick something up, and `done` is only from in hand. The dates,
pick-up counts and which thing was held don't move over.

## The check

    WILLOW=~/github/Willow python $OSIER/house_check.py runtime
