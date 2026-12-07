# Findings: the first trial, 2026-12-06

These are Willow's existing add-ons, run on the Franklin proof of concept
([testdata/franklin](testdata/franklin/FRANKLIN_POC.md)), on Willow main
c57ed852. `python trial.py` runs it all again. Nothing of pitch-qa itself is built
yet.

There are no real sources here: no Cutler, no Lacépède, no Peale records. So
claim-check was run against two made-up files
([testdata/synthetic-sources](testdata/synthetic-sources/)). They state some of
the pitch's facts in period wording.

## What the pitch's own checks say today

| # | Check | Result |
|---|---|---|
| 1 | Logline is 50 words or fewer | **Fails: 54 words** |
| 4 | Quotes are real | Only two "quotes" found, both book titles ("Histoire naturelle des serpents", "Les Ecarts de la nature"), both "not there" |
| 5 | Figures match | pair-drift finds **0 figures in the summary**: they're spelled out ("nine of sixteen", "within four years") |
| 6 | Conflicting dates surfaced | contradictions finds **none**: "4 lines with a date or an amount read" |

The file itself lists three conflicts: the Peale sale, the 1851 fire, and 68
million. Check 6 surfaced none of them. Check 5 can't see that the logline's
"both died within four years" (1790 and 1793) and Act I's "both dead by 1793"
are two claims.

## Open question 2: does claim-check handle dates and names?

It works, but only if it is handed the claim's facts and not the sentence.

**It matches words exactly.** Each pair here counts as two different parts:

| Pitch | Source | Result |
|---|---|---|
| died | departed this life | `lacks died` |
| 17 | 17th | `lacks 17` |
| showed | shewed | `lacks showed` |
| jar | vial | `lacks jar` |
| Lacépède | Lacepede | `no file has lacépède` |

"Franklin died April 17, 1790" came back *some parts*, lacking `died, 17`. The
line it was checked against says exactly that, in old wording.

**Pitch prose never matches.** "provides", "eyewitness", "description" and
"documented" are the pitch's words, not the sources'. A whole sentence always
lands in *no file has*.

**A file's name counts.** `cutler-synthetic.txt` "holds" *cutler*, though its
text never says it. A source named for its author will always seem to back
that author's name.

## Why the add-ons miss

- **contradictions** reads only numeric dates: 2026-06-12, or 19/06/2026 with
  a day over 12. "April 17, 1790", "1848-49" and "1851" aren't dates to it.
- **pair-drift**'s figures are currency, percent, scale words, units, or three
  or more digits. Spelled-out numbers ("nine", "four years") aren't figures.
- **quotes** takes any four or more words in double quotes, so titles count.

## What it changes in the spec

1. **Check 3 hands claim-check the facts, not the sentence**: names, dates,
   places and numbers. The research box gets a words list for period spellings
   (died = departed; showed = shewed). Willow's `accents` add-on writes the
   lines for unaccented spellings. Ordinals ("17th") still need handling.
2. **Check 6 needs a reader for written-out dates and bare years.** Two ways:
   teach `contradictions` itself, which is Willow's and would help every
   history user, or have pitch-qa compare years using `fuzzy-dates`, which
   already reads "about 1880".
3. **Check 5 also reads spelled-out numbers.**
4. **Check 4 skips titles**: anything in italics or listed in SOURCES.md.
5. **Lines tagged `[chat]` are listed as unverified leads and never count as
   a source.** The file says why: they come from a satire project.
6. **Two boxes, not one.** pair-drift needs PITCH.md and RESEARCH.md in a box.
   But if RESEARCH.md is in the box claim-check searches, every claim backs
   itself. So: a sources box for claim-check, quotes and contradictions, and a
   pitch box for pair-drift. That answers half of open question 1: the sources
   box can be shared across pitches, and no pitch folder goes in it.

## Not checkable, for a person

- "the exact same moment in history" (1787 against 1789).
- Whether 68 million is the total or the undigitized count.
- Check 11: whether the mystery is genuine.

## The runtime

Every add-on the spec reuses is in Willow, reads only, and uses no network:
claim-check, quotes, misquote, pair-drift, contradictions and ref-check.
**None is in osier's base policy or its allow list.** osier's research-lab
example has claim-check and quotes, but not the rest. A pitches house would
list them in a base of its own, as the Squirrel and the desk do, and leave
osier's base alone.

Readers for the research box, also in Willow:

- `pdf` and `ocr` for PDFs and scans;
- `web-pages` and `webarchive` for saved pages;
- `ris` and `bibtex` for Zotero exports;
- `zotero` for the `zotero.sqlite` database itself, not an export.
