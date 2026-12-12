# kitchen-pudding: the runtime

A family's recipes as a Willow box on a keeper's own machine: every recipe
kitchen-pudding keeps, each correction beside its original, mirrored in at
start and again as the keeper cooks and corrects; Hob putting the cook's
hands into words; and what lets the recipes outlast the cook. It runs on
[osier](https://github.com/rudi193-cmd/osier), by its pin; **there is no
runtime code here**, only what is the kitchen's own:

| File | What it is |
|---|---|
| [kitchen.json](kitchen.json) | the base every keeper's box runs, what a keeper may add, and the house: the mirror, the voice, the interviewer's job, the questions |
| [personas/hob.md](personas/hob.md) | Hob, the kitchen's keeper of what the cook's hands know, as a Willow persona card |
| [questions.txt](questions.txt) | the questions for a family's cook, memoir's format |
| [osier.pin.json](osier.pin.json) | the osier this runs on, by commit |
| [tests/](tests/) | made-up recipes written by kitchen-pudding's own `RecipeStore`, mirrored, refreshed, asked, printed and interviewed about |

The same shape as NASA's, the Squirrel's and the Office's runtimes. What is
the kitchen's own:

1. **The interview is about hands, not memory.** NASA's and the Squirrel's
   ask a narrator what happened; Hob asks a cook what "until it looks right"
   looks like, so an `assumed` pinch can become a sentence someone else can
   follow. Hob never suggests a quantity.
2. **The archive is read as it is kept,** no export: the recipes are already
   JSON, and json-paths reads them (docs/PRODUCT_PLAN.md said the bridge
   was short; it was one step). It changes whenever the keeper cooks, so
   `refresh` mirrors it in again.
3. **After the cook** (docs/PRODUCT_PLAN.md, "Keeping it for the future"):
   a checked backup, a restore drill and three-two-one in the base;
   `print` for a page a relative keeps with no software; `share` for a
   sealed answer sent between relatives, and `kept-clash` when two versions
   of a dish disagree; `photos` and `ocr` allowed, for the card itself.

## Running it

    export WILLOW=~/github/Willow OSIER=~/github/osier

    # the registrar, once (often the keeper)
    python $WILLOW/adapters/stdlib/share/share.py id --to registrar-id
    python $OSIER/addons.py policy --to policy.json --id registrar-id --org "The Ottleys" \
        --base runtime/kitchen.json

    # each keeper, from the folder kitchen-pudding keeps its recipes in
    python $OSIER/runtime.py start --box ~/kitchen/box --key ~/kitchen-key/box.key \
        --archive ~/.willow/store/kitchen-pudding --policy policy.json --registrar KEY
    python $OSIER/runtime.py refresh --box ~/kitchen/box      # after adding or correcting
    python $OSIER/runtime.py ask --box ~/kitchen/box gran\'s soda bread
    python $OSIER/runtime.py run --box ~/kitchen/box print --to bread.html --large gran\'s soda bread
    python $OSIER/runtime.py interview ask --box ~/kitchen/box --to ~/kitchen/gran

## The check

    WILLOW=~/github/Willow python $OSIER/house_check.py runtime

osier at its pin, Willow at osier's, kitchen.json made into a local policy,
ruff, and these tests (they import kitchen-pudding's own store).

## Not yet

- **A correction names its ingredient by place.** The log says `index: 2`,
  not `salt`, so "who corrected the salt" serves Aunt Mae's correction with
  `lacks: salt` (a test holds this as it is). A Willow reader that replays
  the log over its recipe, as `oakenscroll` folds the Office's events,
  would put each correction under its ingredient's name; that is Willow's
  to build, not this house's.
- **Whose recipe it is** has no field in kitchen-pudding yet; the cook's
  answers to Hob are where it is said for now.
