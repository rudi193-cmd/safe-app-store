# Open

What Homestead · Health doesn't do yet, as a household's health record
kept for the future, in a very basic sense: the same step back as NASA's
and the Squirrel's (`apps/nasa-archive/docs/OPEN.md`,
`apps/the-squirrel/docs/OPEN.md`). Each is a question for the owner.
Ideas no house has taken up yet are in the store's
[ideas](../../../docs/ideas.md).

**Read against the canonical repo**, homestead-affairs/homestead-health
at 0.2.3 (e73dc60), not this copy: it has what this copy doesn't (dose
entry by the household, intake, a command line, a server, the Nestor
seams). The store can't push there, so this list is written here; issues
belong on the canonical repo. Its plan's own open bites are in its
`docs/PLAN-affairs-face.md` and aren't copied here.

A household's health record outlives the household's arrangement: the
children grow up and leave, the parents grow old, and the record is wanted
most when the person who kept it isn't there to say.

## What it holds

- **One kind of record.** The immunizations pack is the only pack. The
  emergency card has fields for allergies, current medications and blood
  type, but nothing keeps their history: what was taken when and stopped
  why, what was diagnosed, what surgery, what reaction. A record a new
  doctor can be handed is most of those. Which pack comes second is open.
- **The family's history.** "Grandmother had diabetes; her brother's heart
  went at fifty" is what every intake form asks and no one can answer
  later. It belongs to the dead and the living at once. The Squirrel keeps
  the tree; nothing joins a condition to a forebear, and the rung that
  would hold it isn't named. Whether health keeps it, the Squirrel keeps
  it, or neither (since it says something about the living), is open.

## The child who grows up

- **Handing a grown child their own record.** The roster knows minor from
  adult (L4 from L3), and the reference lane says adolescents take on more
  of their own care. Nothing hands a child their record when they come of
  age: an export of their own whole history, to them, after which the
  household's copy is theirs to keep or close. In most places their record
  becomes theirs to control at 18; the household app has no act for that
  moment.

## After the keeper

- **No backup or restore in the module, and no heir.** Everything is held
  through `homestead.keep` on one machine. Whether the engine backs it up
  wasn't checked here. Willow has the keeping (backup, restore-drill,
  three-two-one: three verified copies, one away from home), for a Willow
  box; whether the engine's store and Willow's keeping meet, or the engine
  has its own, is the question. Nothing in this module names who opens the record
  when the keeper can't (a spouse, an adult child, a health proxy), or
  hands them a page saying where it is and how to open it.
- **The emergency card is the one artifact meant to leave**, and the only
  copy anyone else has. Whether a printed card, kept with a will or
  advance directive, is part of the design is open.

## Using it for real

- **"Synthetic data only" still stands in the README.** Its condition was
  the export and its log (bite 5) built and audited; both are, by the
  README's own account. Whether a real household may now put real records
  in is the owner's call, and the README should say which.
- **The reference snapshot ages.** The CDC/ACIP schedule is pinned by
  edition and date, updated only by the operator's deliberate act. Nothing
  says it is stale; a household that never updates it keeps the old
  schedule forever. When to warn, and how loudly, is open.

## The two copies

- **The store copy and the canonical repo have diverged**, as this
  copy's README says. Two places to record that: `stores/python/promoted/homestead-health.json`
  names `rudi193-cmd/homestead-health` as the repo, and the canonical
  README still says it is "incubating here toward promotion to
  rudi193-cmd/homestead-health", while the code lives at
  homestead-affairs/homestead-health.
