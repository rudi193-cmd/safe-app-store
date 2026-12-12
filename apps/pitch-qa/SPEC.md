# pitch-qa: draft spec

A willow add-on that checks a pitch package against its own quality standard
and against the pitch's sources. It only reads. It reports, and Sean decides.

Status: draft for review. Nothing here is built.

## Purpose

The Hollywood Pitches project requires that every pitch is ready only when its
claims have primary sources, its gaps are flagged, and it meets a short quality
checklist. Today that check is manual. pitch-qa runs the mechanical parts of it
against the pitch folder and the research folder, and lists what it cannot judge.

## Input

A pitch folder in the project's layout:

    pitches/<slug>/PITCH.md
    pitches/<slug>/RESEARCH.md
    pitches/<slug>/SOURCES.md
    pitches/<slug>/EXPERT_LEADS.md

plus a research box: a willow folder holding the primary sources (scans, saved
pages, Zotero export, transcripts). The pitch folder is read; the research box
is the set of files that claims are checked against.

## Checks

Each check maps to one item in the project's ready checklist.

| # | Ready item | Check | Reused or new |
|---|---|---|---|
| 1 | Logline is 50 words or fewer | Count words in the logline section of PITCH.md | New, trivial |
| 2 | Three-act structure complete | Headings for Act I, II and III exist and each has content | New, trivial |
| 3 | Every factual claim has a primary source | Each sentence in RESEARCH.md that states a date, name, place or number is run through claim-check against the research box; a claim with no "all parts" passage is listed under "no file has" | claim-check |
| 4 | Quotes are real | Each quoted passage in PITCH.md and RESEARCH.md is checked against the research box | quotes, misquote |
| 5 | Figures in the logline and pitch match the research | Figures in PITCH.md checked against RESEARCH.md | pair-drift |
| 6 | Conflicting dates are surfaced, not hidden | Dates for the same event across sources listed side by side | contradictions |
| 7 | At least one expert lead with a publication | EXPERT_LEADS.md has a row whose publication field is non-empty and whose name appears in SOURCES.md or the research box | New, a lookup |
| 8 | At least three filming locations | Rows in the location table of PITCH.md counted | New, trivial |
| 9 | Format recommendation is specific | Format line is one of: documentary, docuseries, narrative feature, or a stated combination | New, trivial |
| 10 | Research gaps explicitly flagged | RESEARCH.md has a gaps section with at least one entry, or states that none were found | New, a heading check |
| 11 | Mystery is genuine, not manufactured | Not checked. Listed for human review | None |

Checks 1, 2, 8, 9 and 10 are string and table checks on the pitch files. Checks
3 to 6 reuse existing add-ons. Check 7 is a lookup.

## Output

A report at the top of the pitch folder, PITCH_QA.md, generated fresh each run,
with:

- one line per ready item: pass, fail, or "needs a person";
- for each unsourced claim (check 3), the sentence, and the parts no file names;
- for each quote that does not match (check 4), the quote and the closest passage;
- the count of unflagged gaps, if any.

Nothing is edited. The report is a proposal. Under the project's Dual Commit
rule, the pitch becomes ready only when Sean ratifies it, so the report ends
with a line stating that and leaving the ratification field blank.

## Reuses

- claim-check: the core of check 3. Its "no file has" list is the gap list.
- quotes and misquote: check 4.
- pair-drift: check 5.
- contradictions: check 6.
- ref-check: confirms links inside the pitch package still resolve.

## Does not do

- Judge whether a mystery is genuine (check 11).
- Search the web or fetch sources. The Osier base policy does not allow online
  add-ons yet, so every source must already be in the research box.
- Write or fix any pitch text. The project's rule is that gaps are flagged, not
  filled.
- Decide whether a source is reliable. It shows where a claim is backed and
  where it isn't.

## Open questions

1. Should the research box be one folder per pitch, or one shared box for all pitches?
2. Does claim-check handle dates and proper names well enough in practice? Test on
   the Franklin RESEARCH.md before committing to it.
3. Should the expert-lead check require the publication to be in the research box,
   or only named in SOURCES.md?
4. Is PITCH_QA.md the right place for the report, or should it go to the pipeline
   file (pipeline/stories-in-development.md)?

## Build order

1. Write the four trivial checks (1, 2, 8, 9) and the gap heading check (10).
   Test on the Franklin pitch as it stands.
2. Wire claim-check into check 3 and run it on the Franklin RESEARCH.md. Expect
   most claims to be flagged, which is the honest result for a draft.
3. Add quotes and pair-drift.
4. Add contradictions and the expert lookup.
5. Package as an add-on in the adapters/stdlib layout, with a README and tests,
   and an allow-list entry for the Osier policy.
