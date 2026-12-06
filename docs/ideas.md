# Ideas, while thinking out loud

A running list, started 2026-12-06. Nothing here is built or decided; each
line says what it would reuse and what would be new, so an idea isn't lost
and isn't built twice. When one is taken up, it moves to where its work is
and this line points there.

What a house doesn't do yet, and what waits on its owner, is that house's
own list, not this one: [NASA](../apps/nasa-archive/docs/OPEN.md),
[the Squirrel](../apps/the-squirrel/docs/OPEN.md),
[Field Notes](../apps/field-notes/docs/OPEN.md) and
[Homestead · Health](../apps/homestead-health/docs/OPEN.md). An idea taken
up by a house leaves what is still open there.

## Voice input

Sean's notes from a session with Gemini (2026-12-06), on two-person
life-story interviews: the need beyond accuracy is telling the interviewer's
questions from the narrator's answers, all on one's own machine. Its three
routes: noScribe (a desktop app, faster-whisper and pyannote, a review
editor, offline); WhisperX (a command line, faster-whisper, alignment and
pyannote diarization, which needs a Hugging Face token and the model's
terms on first run); and a separate track per speaker (split the stereo,
transcribe each, merge by time: no diarization, exact). It also suggests
timestamps in the .txt for checking quotes, and a list of names fixed by
find-and-replace afterwards.

**The house already knew.** Willow's planned list
(`adapters/planned.json`) has `transcripts` (audio to dated text with
faster-whisper, the model downloaded once), `turns` (a transcript's speaker
turns as lines cited by speaker and time, the narrator's words apart),
`narrator-review` (a narrator's corrections to their own transcript, each
sealed by them, the original kept) and `wis` (transcribed by a Willow
Inference Server on one's own network). `wake-gate` is built and already
runs faster-whisper on the machine, its versions pinned.

- **Fit:** a track per speaker for the desk (two clip-on mics into one
  stereo recorder: exact, no token, no network), `transcripts --channels
  interviewer=left narrator=right`; noScribe's .txt read by `turns` for
  anyone who wants an app; WhisperX only with the registrar's `--let` for
  the token and the weights pinned (`weights-pin`).
- **Who's who without guessing:** the speaker whose lines match the
  curator's sealed question list (interview-prep) is the interviewer.
- **Names:** the sheet and fuzzy-people know the folder's names; given to
  Whisper as hint words before, and anything still wrong goes through
  `narrator-review`, never a silent find-and-replace of their words.
- **Consent:** the recording and transcript are the narrator's, made on
  the machine, and come into a box only by their grant.
- **Taken up 2026-12-06:** `turns` is built in Willow (branch
  `ccr-868f3d8b-y05ity`, adapters/stdlib/turns): every route's .txt read a
  turn a line by time and speaker, the interviewer named by the sealed
  questions, `--only` for the narrator's words. `transcripts` is built
  too (adapters/deps/transcripts): faster-whisper with a model folder
  already on the machine, never fetched; `--channels` a track a speaker,
  a mono recording never split in two; without it, a 0.7 s pause ends a
  line (Gemini's mono suggestion); `--words` the names the folder knows.
  NASA and the Squirrel hold `turns` in their base and may add
  `transcripts`; the Intake Desk holds neither, since its box takes only
  what the desk let out. A label "Narrator" reads as one more person
  named, so the narrator's label is their name.
- **Tested on public oral histories 2026-12-06** (three Truman Library, two
  NASA JSC PDFs read by `pdf`, one Navy medicine recording with its typed
  transcript). Before the fixes, `turns` skipped all five transcripts (a
  title block before the first turn), would have left 40-84% of most
  answers past the kernel's line limit, and named the narrator as
  interviewer in four of five; `transcripts` took the quieter narrator for
  silence and heard none of his answers. After: all five read, nothing
  past the limit, 95-100% of each kept (only title and page clutter
  dropped), the right interviewer named or none; every test phrase heard
  in the recording, a line a sentence. What is still open moved to the
  houses that took it up: the Squirrel's
  [The elders' own words](../apps/the-squirrel/docs/OPEN.md#the-elders-own-words)
  and NASA's
  [People and their stories](../apps/nasa-archive/docs/OPEN.md#people-and-their-stories).
- **More formats and recordings, 2026-12-06.** Ten public transcripts
  of other kinds: a Truman press conference (`[2.] Q.` and `THE
  PRESIDENT.`), a Supreme Court argument (cover, line numbers and index),
  OCR'd typescripts (`INT:`, initials, all capitals) and the ten read
  before. Nine read, nothing past the line limit, 93-100% kept; the court
  transcript keeps 59%, the index it should drop, with a little left. The
  tenth, a typescript with no speaker labels at all, is refused, as it
  should be: nothing says who spoke. Three recordings beside their typed
  transcripts: every test phrase heard in one; 86% of the typed words in
  another, the misses mostly local names (what `--words` is for); a 1972
  interview heard well, accent and all. That one was an MP3 whose two
  sides differ only by the coding's noise, which `--channels` would have
  written twice under two names; one tape saved lossy is now one track.
- **What it could do for the Internet Archive.** 75 public-domain oral
  histories there have audio and no transcript, about 234 hours (a farm
  life series, a county's voices, a 1985 mill museum series, Navy
  medicine). A sample from the mill series, with the series' names as
  `--words`, got the interviewer's name and the tape's number right where
  the bare model guessed. A machine transcript is a draft: a person reads
  it against the tape before it is shared, the recent ones need their
  narrators' leave, the base model hears English only, and uploading is
  the owner's call.

## HR personnel records

Sean's idea. Records about other people, kept because the law or the
contract says so, not because they consented.

- **Reuses:** `pii-audit` and `privacy` (ID, health and bank numbers);
  consent-register's `sensitive` (health, union and the other special
  kinds), `forget` and `about --person`; fuzzy-people (one employee across a
  form, a payslip and an email); `renewals`, `coming-up`, `hours`, `clauses`,
  `handover`.
- **New:** a retention schedule the organisation writes (each kind of record
  kept so long after someone leaves, then put to the HR lead's seal to be
  forgotten; no period in the code, since they differ by place); files kept
  apart by who may see them (medical and discipline apart from the general
  file), as separate boxes, the way the desk keeps the curator's box apart;
  an employee's own file, answered from what the records say of them.
- **Careful:** consent isn't why most of it is kept, so the house mustn't
  say it is; grants only cover what goes beyond HR (a reference, a story).
- **Already in the store:** the rung model in
  [homestead-rungs.md](homestead-rungs.md) (how much of a record shows, on
  which surface) is the shape for who sees which part.
- **Open:** whose HR (a small business, the historical society's
  volunteers, a product); where (Nebraska and US federal, or GDPR too).

## Personal records

Claude's, from the same conversation. **The house already knew:**
[homestead-affairs-face.md](homestead-affairs-face.md) (2026-08-04) is this,
*Homestead · Affairs, the affairs you handle yourself*, with
[homestead-rungs.md](homestead-rungs.md) for sensitivity.

- **Reuses:** `renewals`, `warranties`, `subscriptions`, `car`,
  `home-upkeep`, `pets`, `coming-up`, `budget` (and the Private Ledger
  house), `privacy`, `pii-audit`.
- **New:** a house putting them together, papers read where they're kept,
  a monthly look at what's due; and a folder for the executor, shut while
  the person lives, opened by a sealed death to the one they named, with
  consent-register's `grant --after death`, which exists.
- **Open:** whether it is the Homestead · Affairs face built on osier, or a
  house of its own.
