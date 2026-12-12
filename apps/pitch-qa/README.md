# pitch-qa

Checks a Hollywood Pitches package against its own ready checklist and against
its sources. It only reads, and it reports. Sean decides.

**Status: seeded.** A spec and one trial. Nothing is built yet.

- [SPEC.md](SPEC.md): the draft spec, as written.
- [FINDINGS.md](FINDINGS.md): what Willow's existing add-ons did with the
  Franklin pitch, and the spec changes that follow.
- [trial.py](trial.py): that trial, run again (`WILLOW=~/github/Willow python trial.py`).
- [testdata/](testdata/): the Franklin proof of concept, kept as written, and
  two made-up sources clearly marked as made up.

## The shape it is heading for

Most of it is Willow add-ons that already exist, put in the right order. The
new code is small:

- the simple checks (logline length, three acts, locations, format, gaps
  section);
- the expert lookup;
- picking out the facts in each research sentence to hand to claim-check.

The add-on itself belongs in Willow (`adapters/stdlib/pitch-qa`), by Willow's
own rules. This folder becomes the house that runs it: a runtime with its own
policy listing the add-ons, on osier's pin, like `the-squirrel/runtime` and
`intake-desk/runtime`.

A report goes in as a proposal. A pitch is ready only when Sean seals it, which
is the project's Dual Commit rule. Nothing here seals.

## Nearby in the store

[`source-trail`](../source-trail/) also verifies claims, but through
willow-2.0's `core/source_trail.py` and Postgres. Nothing here reuses it.

## Next

1. The simple checks, tested on the Franklin pitch. Its logline already fails
   at 54 words.
2. A reader for written-out dates and bare years, for check 6: in
   `contradictions` (Willow), or pitch-qa's own, using `fuzzy-dates`.
3. claim-check on the facts of a sentence, with a period words list.

Open questions 1, 3 and 4 in the spec are still open.
