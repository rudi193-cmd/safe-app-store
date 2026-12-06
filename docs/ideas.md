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

## Video, and the game side beside the archives

Sean's idea, 2026-12-06: scooter rally videos on YouTube for NASA, and TV
news as a source for many things. Set beside it, as he asked, the game
side of the house ([die-namic-games](https://github.com/rudi193-cmd/die-namic-games),
and its blueprints here: the-table, ai-game-master): it met consent,
minors, forgetting and who seals before the archives did, from the other
direction. Nothing below is built for this yet.

**What the house already reads, put to video.** Asked of Willow's add-on
list on 2026-12-06:

- `subtitles` reads .srt and .vtt as lines by time: a YouTube video's
  captions, or a TV news recording's, come in with no transcribing.
- `transcripts` hears a video's sound once it is taken out as audio: the
  seven Seward interviews were Library of Congress videos.
- `takeout` reads a member's YouTube history: which rally videos they
  watched, and when. An odd index of what exists, and it is their own.
- `screenplay` reads scenes, characters and lines: the shape a news
  segment or an actual-play session has.
- `turns` already reads a press conference's labels.
- `scrub` strips a video's hidden details before it is shared.

**What none of it does.** No add-on reads a video file's own details (the
date and place a member's phone wrote into a rally clip); the photos'
metadata stops at pictures. Nothing fetches a public recording with its
licence checked, its hash kept and its source named. Die-Namic's
`decks/fetch_decks.py` is that shape for card art: public domain or CC0
only, an honest client name and a gentle pace, a NOTICE, never committed.
The Seward recordings were fetched by hand to the same rules. TV news is
the hard one: the Internet Archive's TV recordings carry full captions,
but they are restricted (a fetch is refused, 401); the way in is the TV
News Archive's own search, or an arrangement. YouTube's own terms govern
anything taken from it, and that is the owner's call.

**Who seals.** The game side says it in one line: the machine proposes, a
named human seals canon, and no seal is ever a machine's
(apps/ai-game-master/CLAUDE.md). Its notebook adds who: the device keeping
score tonight seals tonight's scores. The archives came to the same place
by another road: the keeper seals a grant or a death; the narrator seals
corrections to their own words (`narrator-review`, in a box over their own
folder). A video's subject is a third case: nobody in a rally crowd holds
a key.

**Two true things meeting.** The GM's heads-up ("on Nov 14 your table made
this true…: Mine stands now · Keep the old one · Both are true · Let me
reword it") is narrator-review's problem met first: a narrator's
correction can contradict another narrator, or the archive. Die-Namic
answered it with Willow's `contradictions`, shown before the person
decides, never after. narrator-review could ask the same before a
correction is sealed. Not built.

**Minors.** Each side has a piece and none has the whole:

- The game side writes no player down: "no attendance, no per-person
  record, nothing a child couldn't erase" (the-table's StorySession
  design), and it turned back a draft that logged the kids' nights,
  because a ledger's virtues are a weapon when the sealer (a parent) and
  the subject (a child) are two people with a power gap
  (apps/the-table/docs/homestead-table-vision.md).
- The Intake Desk's `--minor` refuses a student volunteer's own grant and
  takes a parent's or guardian's; consent-register's `--given-by` records
  whose word a grant was; `libs/subject-consent` is the guardian-consent
  primitive (COPPA, under 13), fail-closed.
- `turns --only` keeps the questions out, so a grandchild who interviews a
  grandparent isn't brought into the box: the game side's "players never
  recorded", reached by accident. Their voice is still in the recording
  and the full transcript.

A minor as narrator, closed 2026-12-06 in Willow: consent-register's
`grant --given-by WHO --of-age DATE` is a parent's or guardian's grant
that ends on the day the child comes of age, so their files are held
until they give their own; the keeper gives the day, since the age is the
law's where they live (19 in Nebraska). A sealed listing's `--born` year
that makes the narrator under 18 anywhere refuses their own grant, and
one given for them without the day. And narrator-review's corrections are
salted and asked about by file, never by their words, with a `forget
--file PATH` that lists what to delete, as consent-register's does for a
person: "nothing a child couldn't erase", for the corrections at least.

The Intake Desk's `--minor` credit grant (a student volunteer's) ends the
same way since 2026-12-06: `--of-age DATE`, kept by `libs/subject-consent`
0.0.3 as a grant's `ends` day, and the volunteer form asks a date of birth.

Still open: a listing gives only a
year, so a narrator in the year they turn 18 is the keeper's day to give;
and rally videos and news footage hold children in crowds, with no grant
from anyone.

**Keeping and forgetting.** The archives keep everything and correct
beside it; the table forgets the play on purpose and keeps only what a
person seals. Both are right for their room. `wake-gate` (nothing before
the wake word is transcribed, kept or sent) is the table's rule put into
audio, so a game night could be recorded the archive's way only by
everyone's grant, and the default stays the table's: not at all.

**Safety against privacy.** Homestead's kitchen found that the cover
which hides a count of one (k ≥ 2) silences a safety flag exactly when
one person is at risk, and split the two: the flag is about the dish, the
who stays covered. The archives have the same split waiting: a death or a
living person's details held back, against a reader who needs to know a
recording exists at all.

**What's in flight elsewhere, and what it means here** (checked
2026-12-06 by merging this branch with Willow's open #425, #432, #433 and
#435 in a scratch tree):

- #432 makes every reader's mirror fit the kernel (a long line wrapped, a
  big file in parts) and tests it at shrunk limits. `turns` failed that
  test; it now writes through the same `write_parts`, and with that every
  add-on this work added passes its own tests and the contract on the
  merged tree. Its pdf fixes (ligatures, form values) help the NASA JSC
  and typed-transcript PDFs.
- #425 refuses a seal key kept in a folder the box reads. The houses keep
  every key outside, and narrator-review's card now says so.
- #433 and #435 scrub what leaves the machine (a cloud model's chat, a
  share package). Neither catches what the Seward tapes hold: a street
  address and a seven-digit phone number read aloud ("1418 North Columbia
  Avenue", "643-2271") pass `privacy` untouched, as its card says of
  addresses. An address and local-phone rule, for transcripts before
  anything leaves, is the gap.
- Open issues this work touches: Willow #434 (a write that fails counted
  as a skip): `turns` and `narrator-review` now refuse and name it, not
  the whole contract. Willow #89 (a line past 500 characters never read):
  `turns` wraps its own lines; the kernel's cut stays. Willow #424 (a bite
  row keeps the served file's path): not helped. consent-register's and
  narrator-review's questions name a file, so a passage of it served keeps
  its path in the chain; their cards say to name files by number, and the
  fix is the kernel's. safe-app-store #78 and #118 (NASA's manifest and
  entry point): `apps/nasa-archive/runtime/` is a house that runs and
  passes `house_check`, a true answer to what NASA is, but the manifest
  and catalog still say otherwise.
- osier's `bring-holds-up` (a lock and atomic writes for what `bring` keeps
  beside the box) has no pull request yet; it would keep a narrator's
  folder whole when two `refresh` runs meet.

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
