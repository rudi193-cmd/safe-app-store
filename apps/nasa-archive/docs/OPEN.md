# Open

What NASA, the North America Scootering Archive, doesn't do yet, what is
wrong in it now, and what waits on a decision. Each is a question for the
owner before it is built. Ideas no house has taken up yet are in the
store's [ideas](../../../docs/ideas.md). Gathered 2026-12-02 from the store's issues,
[README.md](../README.md), [SPEC.md](../SPEC.md), and the rebuild from
Willow pieces mapped in [box/README.md](../box/README.md), whose Gaps
section keeps the rebuild's own and isn't copied here.

## The app as the store sees it

- **The manifest describes another app** (issue #118, 2026-07-29, still
  true). `safe-app-manifest.json` says "Explore and download NASA open
  datasets — imagery, mission telemetry, earth science". NASA is a
  backronym; the app is a scooter-rally archive.
- **It can't launch** (issue #78, 2026-07-23). The manifest's entry point
  is `pipeline.main:app`, and there is no `pipeline/main.py` and no
  `app.py`, so `make run app=nasa-archive` fails. The catalog no longer
  claims `stable`: it and the store's keeping record say `stalled`. What
  the entry point should be, now that NASA is being rebuilt from Willow
  pieces, is the decision.
- **Three projects in one folder.** SPEC.md says so itself: the rally and
  photo archive, a ScooterBBS revival, and a landing page over both. And
  two frontends with no stated relation: an Astro site in `site/` and
  hand-written pages in `web/`. Which stays, and whether ScooterBBS gets a
  repo of its own (SPEC question 3), is open.

## The archive itself

- **The photos aren't kept yet.** README.md puts it between Phase 1 (the
  scoot.net mapper, run) and Phase 2 (every image downloaded and hosted).
  Until Phase 2, scoot.net going down loses them.
- **Two counts of the photos.** `docs/SPONSORS.md` says 388,815;
  `data/index.json` says 382,946 mapped. Which is the count, or what the
  5,869 are, isn't said.
- **The scraped rallies stop in 2014.** Only the hand-written notes go
  later (the Pharaohs' 25th, 30th and 35th). The index's High Rollers
  Weekend stops at 2012, and SPEC.md's "Immediate Priority" (a High Rollers 2026 entry, its
  photos from Facebook, its oral histories while they were warm) wasn't
  done. Whether the window is still open is the owner's to say.
- **The calendar holds only a placeholder**: "Example: Amerivespa 2026",
  region National, "replace with real entries via GitHub Issues". Its
  `region: National` is why place-names lists a place called National.
- **The patch gallery** (Phase 7): the index counts 391 patches; none is
  scanned (SPEC.md); 41 or more are photographed.

## What the records say wrong

Found by the rebuild's add-ons on 2026-12-02; each is the archive's to
correct, through its own corrections (claim, seal), not by a quiet edit.

- **Cities a model guessed.** Rally records enriched on 2026-03-15 give
  `city: Bella`, `city: Dam` and `city: Grange`, read off a rally's name
  (bellatreffen, damscooterride, asragrange). No point in the map names
  them.
- **The map's points.** In `web/data/geo.json`, "Garden City - Shaken Not
  Stirred" (2012, Garden City, New York) carries Garden City, Utah's point,
  so New York spans 3,100 km; Brooklyn, Sleepy Hollow and Saranac Lake sit
  on Manhattan's point, a geocoder's fallback.
- **Provenance beside the facts.** A rally record's `enriched_at` is the
  only whole day in it, so day-reading add-ons date Amerivespa 2004 to
  2026-03-15. The rally's own month is read (fuzzy-dates); its day isn't
  known.
- **One rally, two ages.** contradictions found 15 years against 16 for
  the same rally.
- **The same data twice.** `web/rally.html` and `web/rallies.html` carry
  the same `window._RALLY_DATA`, byte for byte, hand-written notes and all.

## People and their stories

- **The hand-written history has no source beside it.** The Pharaohs notes
  (Ogden 2023, organized by Fat Bastard and Just the Tiph; the 35th,
  proposed by Dudley for Paliza; Camp Scoot, organized by Sweetpea) exist
  only in the pages' script data. The owner is gathering the sources; a
  February 2026 database of patches and people was never found in git.
- **Memories differ, and none is overwritten.** The Pharaohs' founding day
  (December 23, 24 or 25, 1993) is one member's memory against another's. Willow's share and kept-clash hold both, side
  by side (box/README.md, Sharing between members). This answers SPEC
  question 6, "when two people tell different versions of the same rally";
  what members share by default is still open.
- **No narrator yet.** memoir asks, consent-register keeps each narrator's
  grant; no one has sat down to it. Other people's stories in the owner's
  notes (who died and how, who left the club and why) wait on their own
  narrators, or their families, and a grant.
- **A recorded interview, and what it still lacks** (2026-12-06; how it
  came about, and the test on public oral histories, are in the store's
  [ideas](../../../docs/ideas.md#voice-input)). A recording is transcribed
  on the member's machine (`transcripts`, on the allowed list) and a
  transcript read by `turns`, the narrator's turns alone, waiting on their
  grant. Since 2026-12-06 the narrator corrects their own transcript
  (`narrator-review`, in the base): one line's words each, made only once
  they seal it in a box over their own folder, the original kept; each
  is salted and asked about by its file, never its words, and `forget
  --file` lists what to delete when a narrator asks to go. A child's
  grant is given by a parent or guardian until the day they come of age
  (consent-register's `--of-age`). Still open: a one-track recording's lines have no speaker until someone marks
  them, and a correction is typed at a command line, not yet a page the
  narrator reads and taps; a speaker's label typed wrong is
  said, never joined, until `--as` joins it; the small Whisper model
  mishears ("join an 80" for the Navy), and a larger one isn't tried.
- **Nicknames and names.** Willow's nicknames add-on reads the scene's
  way now (2026-12-02): a nickname in quotes beside a name, only where a
  file writes the two together. What it writes is a words list, kept
  outside the box and readable only by its keeper, so a search for the
  nickname finds the name; nothing is published by it. Showing a nickname
  beside a person's own name is a publication, and goes out only by that
  person's grant (consent-register); no example here names a real member.
  The archive's files alone tie no nickname to a name. Since 2026-12-05
  the people add-on seats a name written with a quoted nickname, and the
  nickname, as two people, so a narrator's story naming either waits on
  them; that they are one person is the words list's, or the keeper's
  listing (`known`). Still open: a nickname of several words can't be a
  words-list line, which holds one word a side, so it is named, not kept.
- **Two Willow ideas the members would need**, not built: witness (a second
  member's seal beside yours) and grant (a member allowed to ask part of
  your box).

## The board

The owner's idea (2026-12-02): bring the forum back, and maybe call the
whole place the scootering bbs, for the scene's past and its future,
from everywhere. NASA's archive would sit behind it as its first
collection. Already here: SPEC.md's ScooterBBS revival (threads,
signatures, post counts), `scraper/bbs_scraper.py` (scooterbbs.com's old
posts, from the Wayback Machine), and `web/bbs.html`'s terminal look. Not
built: the board itself.

- **One small shared server that decides little.** It keeps posts and
  serves them. Each post is signed by its author's key (Willow's share),
  so the server can't forge or change one, and any member can keep a whole
  copy and bring the board back from it, as FidoNet's boards passed mail.
- **Only people post.** Two senses. Members only: a list of the keys that
  may post, signed and chained with its revocations, as osier's registry
  keeps. And people, not programs: a post sealed by its author's own key,
  by their own hand, which Willow's law already reserves to a person (code
  never seals). That keeps agents and scripts off the board; that a key's
  holder is a person is still the members' word.
- **A member brought in by a member.** A new key on the list by another
  member's vouching, as the scene already brings people in: Willow's
  witness idea (a second seal beside the first), not built.
- **The old board first.** scooterbbs.com's posts, from the Wayback
  scrape, as threads to read, each credited to where it came from.
- **The owner's questions:** whether anyone may read, or only members; who
  runs the server and keeps the list; how a post comes down when the
  record only adds (a signed notice that it was taken down, and Europe's
  erasure, below); and whether "the scootering bbs" names the board or the
  whole place. The name wants checking against *Scootering*, a long-running
  British scooter magazine; and a rename moves the app's id, which is its
  folder's name here (issue #118's fix goes with it).

## Beyond North America

Nothing in the rebuild is North American but the name and where the data
came from. Anyone can share with anyone: Willow's share carries a sealed
package from one person's key to another's, with no server between, so a
member in Europe and one in Utah trade answers as two in Utah do. What
still leans North American, and what crossing the ocean raises:

- **A region is two capitals.** place-names reads "Jemez Mountains, NM",
  which fits a US state or a Canadian province, not "Sintra, Lisboa" or a
  British county. Its other shapes ("held in", "moved to", a `city:`
  field) don't care where the place is.
- **The people add-on's verbs are English.** "disse" and "ligou" seat no
  one, so a narrator telling it in Portuguese fills no roster. Willow has
  words lists in 13 languages, Portuguese among them, and a translate
  add-on; the verbs aren't in them.
- **Dates are safe.** The kernel never guesses 03/04/2005's order, so a
  European day-first date is left undecided, not read as April.
- **The source was American.** scoot.net's galleries are the archive's
  first half; a European scene's would come from its own clubs' pages and
  its members' memories.
- **Asking across the water.** A member who wants to ask hundreds of
  people for their part needs two things not built: grant (a Willow idea:
  someone allowed to ask part of your box, for a path and a time) and a
  question that travels. memoir asks only the person at their own box; a
  question sent to someone, answered and sealed by them, would ride share
  the other way.
- **Erasure.** Under the GDPR a person in the EU may have their personal
  data erased. Willow's record only ever adds: a `none` grant stops an
  export, but the grant before it stays on the record, and a package
  already sent can't be called back. Nothing in Willow's docs says how the
  two meet. That is the owner's question before members in Europe keep
  each other's stories.

## What hasn't come over from the old app

Asked of the rebuild's own box (the story and the code, read where they
are) on 2026-12-02: what the app in this folder does, a feature at a time,
against what the runtime and box/README.md's map do now. What came over:
the rally records, the hand-written notes, people, places and the map's
points, the calendar, corrections kept side by side (kept-clash,
contradictions), a question a week (memoir), a narrator's grant
(consent-register), and sealed answers between members (share).

**The heart of it, not yet over:**

- **Riggs, the voice of the archive** (`personas.py`, `web/js/riggs.js`,
  `local_oral_chat.py`, `supabase/functions/oral-chat`): a persona who
  talks with a visitor about a rally, asks one follow-up at a time, and
  carries five principles: Names Given Not Chosen, Someone Always Stops,
  Grief Makes Space, Corrections Not Erasure, Recognition Not Instruction.
  Now over, in the runtime: persona-card speaks the card
  (runtime/personas/riggs.md), `suggest` answers in his voice, and
  `interview` has him ask one follow-up at a time through memoir, each
  kept only by the member. The principles are the rebuild's whether or
  not a model speaks them.
- **The oral history's shape** (`supabase/migrations/…_oral_history.sql`):
  not stories alone but what they hold, typed: bikes (make, model, year,
  the bike's own nickname, its story), bikes changing hands, rescues on
  the road (who stopped for whom, where, what broke), namings (the name a
  person was given, by whom, at which rally, and how), a club welcoming a
  person and who vouched, memorials (a rally dedicated to someone), club
  membership over the years, who was at which rally. And every fact with
  its source (public record, or oral history the narrator consented to)
  and a confidence. Willow keeps a story as text, a passage a line; none
  of these is a thing it knows. They are the archive's richest questions
  ("who rode that bike before me", "who stopped for whom on the way to
  Moab"), and each is a person's private story until its narrator grants it.
- **How sure a claim is** (`SAFE_OS_NASA_FULL.md`, Step 4): confirmed (two
  independent sources), probable (one reliable), community reported (a
  memory or a forum post), disputed, machine read (OCR, unchecked). Willow
  has sealed or not, and two memories kept side by side; the five tiers
  aren't mapped onto it.

**The photos:**

- **Downloading and keeping them** (`downloader/download.py`, Phase 2):
  each scoot.net image resolved, its EXIF read, a thumbnail and the full
  image kept. Nothing in the rebuild fetches them; Willow's photos reader
  (Pillow) reads what a member already has.
- **Looking at them**: the rally pages' galleries and the photo viewer
  (`photo-view.html`, `web/photo.html`). The box holds passages, not
  pictures, and nothing shows one.
- **Claiming one** ("tag yourself or someone you recognise", correct a
  name or a date: `contribute.astro`): a claim is the kernel's propose and
  seal, but nothing ties it to a photo.

**The rest of the old site:**

- **"The rallies you've been to"** (`user_rally_attendance`, the profile
  page): a member's own list. Not built; it would be the member's own
  sealed answer, kept in their box.
- **The patch gallery** (`patches.astro`, `web/patches.html`): nothing; no
  patch is scanned yet (above).
- **The clubs page** (`web/clubs.html`, `clubs.json`): the clubs are
  passages, and the people add-on drops a club credited beside a person;
  there is no clubs roster. Since 2026-12-08 `data/club-links/` holds which
  club put on which rally, one file a link, made by Willow's `hosted-by` and
  mirrored in at start: 15 said by a member (SweetPea: the Pharaohs'
  anniversaries, Camp Scoot's Atomic SC and Pharaohs years), and 90 seeded
  from the rallies' own names by `hosted-by seed` with `data/clubs.txt`,
  each marked "by its name", never as anyone's word. Ask finds "Atomic SC
  rallies" there; `hosted-by list` gives each club's rallies, and `hosted-by
  series --kind rally --waiting` the 168 of 178 rally series no one has
  given a club yet: what members are asked to say. `data/clubs.txt` was
  made from `clubs.json` and the SC names in the titles; three of
  clubs.json's are left out, each with its reason, and some on it may be a
  rally's name, not a club's (Bella Classic; No Border Limits was one, and
  is out): a member's
  word beside a seed is listed both ways when they differ. The scraped
  `hosting_club` and `related_clubs` fields, and descriptions saying a
  rally was "hosted by Scoot.net", are a model's guesses
  (`source_confidence: low`; scoot.net kept the galleries) and seed
  nothing. Still lacking: hosted-by isn't in the base until Willow has it
  and osier is repinned, so a member links by Willow's command line, not
  yet `runtime.py run`; the clubs page doesn't read the links; and the
  kernel's rank takes "put" for "Putt" ("which club put on Camp Scoot
  2007" finds King Tut Putt first; "which club ran" finds the link).
- **A drawn map** (`map.astro`, Leaflet): place-names says where each
  place is; nothing draws it. Leaflet's tiles come from the network.
- **Regions** (asking "rallies in the Inland Empire"): since 2026-12-08
  `data/regions.txt` says which region each place the archive names is in,
  California in the seven parts SweetPea agreed that day, and
  `data/places/` holds a file a place, a line a passage saying where it
  is, mirrored in at start, so ask finds Big Bear Lake and Oak Glen for
  the Inland Empire, and Boston for New England, though no rally of theirs
  says so. Made by Willow's place-names (`--regions data/regions.txt --to
  data/places`, from a box laid of this archive) on a branch not yet in
  Willow's main; until it is and osier is repinned, `data/places/` is made
  again by hand when the archive or the list changes. A place the list
  lacks has no region: adding it is a line in `regions.txt`. A town of the
  same name in two places is under each (Syracuse in New York and Utah,
  Niagara Falls and Whitby in Ontario as well, Centralia in Washington and
  Illinois), and a record's own state or country says which; where none
  does, the line says both. Where a record's state contradicts the list,
  the line says both and neither is taken (below).
- **Waiting on a member who was there** (what pulling the data apart for
  a member in Ohio found, 2026-12-08; SweetPea, in New Mexico, couldn't
  say, and no answer is recorded):
  - **Where the record and the list disagree**, each a model's guess in
    the record (`source_confidence: low`) or a name read wrong:
    the Gambier mini-rallies, 2002 and 2003 (the records say Ontario,
    Canada; the list has Gambier, Ohio, Kenyon College's town); ESRA at
    Beaver Run 2003 (the record says Colorado; the other ESRA years are
    Pennsylvania's Beaver Run); Your Scooter Sucks III (New Jersey, for
    Elm City, New Haven's name); Elm City Presents: You Asked For It
    (Baltimore); San Francisco Fall Classic and VoW White's Ferry Ride,
    where a club's name ("Golden Gate", "Virginia Vintage") was read as a
    place. And where the record doesn't settle which of two: Whitby
    Pre-Season 2005 (England or Ontario), Centralia Rally 2, Niagara
    (geo.json's line). `place-names --regions data/regions.txt` lists
    them all: "lines the record puts elsewhere", and "or".
  - **Names seen as places that no list holds** (`place-names --regions
    data/regions.txt --draft`): Bella, Dam and Grange (a model's `city:`
    guessed from a rally's name), Boffi Scooters (a shop), Brunswick, East
    London, Fist City and National; and Metropolitan Park, in Chile. Each
    is a member's to place, or to say is no place.
  - **Not sure, by the record's own word**: Sacramento ("likely near
    Sacramento", for Barrel of Monkeys) and Bend ("near Bend or possibly
    around Lake Tahoe", for Tallanasty), a model's hedges kept as hedges.
  - **705 of 1,158 rallies have no place at all**, the biggest High
    Rollers Weekend 2009 (6,337 photos), Gotham 2004 and 2005, WKRP 2005,
    Amerivespa 2005, Mile High Mayhem 2002 and Down & Dirty 2003 and 2004.
    A member who was there says where; nothing guesses it from the name.
  - **Ohio**: eleven rallies, seven in Cleveland, the Gambier two,
    Circleville Race Day 2003, the Amish Country Campout 2004; none has a
    club but Pride of Cleveland's, which is a shop. Ohio is one region on
    the list: "central Ohio" or "Mid-Ohio" finds Cleveland first, and
    where Mid-Ohio's line falls is for a member there to draw, as
    SweetPea drew California's. "Columbus" finds the Chicago Columbus Day
    Parade: no rally here was in Columbus, Ohio.
  - **Dates and ranking**, Willow's, not the archive's: every mention
    reads "undated", since a record's `date_rally: 2003-10` isn't read as
    a date, and ask's three passages are mostly raw records (url, slug,
    title), ranked above the place lines that say where.
- **The archive's own search page** (`archives/index.astro`, which asked a
  Willow server): the runtime's `ask`, on the member's own machine. A page
  of sealed answers anyone can search (static-search, Pagefind) isn't
  pinned.
- **Contributing through GitHub Issues** (`scraper/build_calendar.py`: a
  calendar entry, a story, a patch, filed as an issue and built into the
  data): not come over; a member's propose and seal, and share, are the
  rebuild's way, and an issue is a public post.
- **Accounts** (Supabase login, profile, user memory): replaced by design,
  one willow per member and a share identity, no account anywhere.

**Left behind on purpose**, each against the rebuild's lines:

- **Guessing**: `enrich_rallies.py` (a model wrote rallies' notable facts
  and cities, where Bella, Dam and Grange came from), `geocode_rallies.py`
  (a geocoder's points, the map's errors above).
- **A model reading the world for you**: `pipeline/pretraining.py`
  (podcasts transcribed, web pages and obituaries scraped, entities pulled
  out by a fleet model into the graph). An obituary is a family's; the
  graph takes it only by a narrator's grant.
- **The servers**: Astro and Cloudflare (wrangler, R2), Supabase,
  `archive_db`'s Postgres. Each member's box is the archive now; the board
  is the one shared server still wanted (above).

## For the members, and the fun of it

The owner's wish (2026-12-02): the members are in their fifties and
sixties, and Willow's add-ons have fun in them they would all enjoy. Each
below was tried on the archive that day, through the runtime's box.

**Works now:**

- **The day's word** (daily-word): a five-letter word game drawn from the
  archive's own words. Everyone asking the same archive gets the same word
  each day, so the whole club plays one puzzle and compares at the rally.
- **Big print** (print `--large`): any answer as a big, high-contrast
  page with its sources, to print. "Who organized the Pharaohs 30th" comes
  out as a clean page.
- **A question a week** (memoir): one question about the member's life,
  answered in their own words and kept in their own files. Needs the
  scene's own questions (below).
- **Crazy Eights** (play-crazy-eights): a card game, every card on the
  record.

**Fun, and not right on NASA's data yet:**

- **This month in rally history.** on-this-day finds nothing: the rally
  records give a month, not a day, the same gap first-mention and timeline
  have. A month mode (what rallied this month, back to 1997, read by
  fuzzy-dates) is a Willow change, and likely the favourite.
- **The quiz** (play-quiz) draws its blank from the site's own words ("The
  record of a ___ before it disappears") again and again, not the rally
  notes. It wants to quiz from the rallies.
- **Rally dates in a phone's calendar** (calendar-out) works, and the
  calendar holds only a placeholder (above).
- **Names and faces** (flashcards) fill only once members seal answers.
- **Asking out loud** (wake-gate) needs onnxruntime, numpy and
  faster-whisper installed, and a wake-word model: not for a first day.

**Missing: a front door.** Everything is a command line with flags. One
plain command (`today`) printing one page: this month in rally history,
the day's word, this week's question, what friends sent; big print as an
option on everything.

**The owner's questions:** which first (the proposal: this month in rally
history, then the front door, then the quiz from the rallies); and the
scene's questions for memoir ("your first scooter", "the rally you'd go
back to"), in the owner's own words.

## The runtime

[runtime/](../runtime/) is an osier house: NASA's base, Riggs and the
questions in base.json's `house`, run by osier's own runtime by its pin
(osier.pin.json), with Model-Context-Provider pointed at the box by
osier's. Until 2026-12-02 it was osier's runtime copied whole; that copy
became osier's, made general, so the Squirrel runs on it too. Begun
2026-12-02; what it doesn't do yet, or waits on a decision:

- **Who the registrar is.** The policy and the registry are signed by one
  `share` identity. Whether that is the archive's keeper, a club, or the
  members together (osier has one registrar; a group of equals would want
  more than one signature) is the owner's question, and the board's
  members list would be the same list.
- **The pins are on branches** (as of 2026-12-05). What the house was
  built on in December (web-pages `--data`, place-names, nicknames, the
  people add-on's credits, memoir's own pace, consent-register's grants
  and deaths) is on Willow's main and osier's. Since then osier.pin.json
  pins osier 992b17c on its branch `ccr-868f3d8b-y05ity`, and that osier
  pins Willow 5d3aecc8 on Willow's branch of the same name: the keeper's
  listing of names (`known`), a grant that keeps words from machines
  (`--not-to`), the narrator's say on models in an interview and a quoted
  nickname seated by people, none on either main yet. Willow squash-merges, so when it merges osier's
  `willow_pin.py follow` moves its pin, and this pin moves by hand after
  `house_check.py` passes.
- **One folder, never several.** `start` lays the box over its pile alone.
  What it waited on is done: Willow's add-ons no longer crash on a box
  that reads its files where they are kept (`--from`; Willow issue #383,
  closed 2026-12-05). Whether `start` should read the story and the code
  in place beside the mirror is now osier's to build, and the owner's to
  want.
- **The map's points are withheld.** privacy's scrub reads a point as a
  location, the map's or a member's home alike, so `run place-names --at`
  says where a place is as "withheld: location". Whether the archive's
  public rally points should pass, and how a member's own files' wouldn't,
  is the owner's question; run by its card, place-names shows them.
- **Dated by day, not by month.** first-mention and timeline find the
  Pharaohs 59 times, "undated": the records give a rally's month, and those
  add-ons read only whole days (box/README.md, Gaps).
- **osier's, as osier tells it.** osier's scene.py plays the registry's
  story for a made-up firm, Calder & Pike; NASA's own scene (a keeper,
  members, a memory sent and a key revoked) isn't written.
- **Riggs interviews, in the runtime, not in Willow.** `interview` is
  memoir with Riggs drafting one follow-up after each answer, kept in the
  narrator's list only by the member's `keep`. Three things are open.
  First, the drafting is osier's runtime's own, calling the model add-ons'
  functions (local-model's `models`, openai-compatible's `ask_model`,
  in-process's `answer`) by their files at the pin; it would belong in
  Willow as a card (a memoir `--ask-with` or a follow-up add-on) if Willow
  wants it.
  Second, memoir's `then:` follows the question above it that isn't
  itself a `then:`. So Riggs's question to an answer to a follow-up
  quotes the first answer, not the one he followed.
  Third, memoir asks a question a week, unless the narrator's list sets
  their own pace (`every: DAYS`, memoir's); after a kept follow-up, the
  next ask waits that long. Whether Riggs's turn should come sooner is the
  owner's call.
  Riggs drafts nothing until the member has said which models may
  (`interview models --may none|local|any`, since 2026-12-05), and what
  their grants keep from machines holds too. No sentence of a narrator's
  goes to the cloud unless they said `any` and the member names it for
  that answer; their words aren't scrubbed on the way, only the archive's.
- **The cloud sees what the bite served, unscrubbed.** openai-compatible
  sends the served passages as the kernel served them; privacy's scrub
  stands before what `ask` prints, not before what leaves. sent-log says
  afterwards what went where. Whether the cloud tier should take only
  sealed answers (approved-only) is the owner's question.
- **No model ran here.** The tiers are tested against a stand-in server on
  127.0.0.1; Willow's in-process card says small models (Qwen2.5 0.5B and
  1.5B) often don't cite, and then nothing is proposed. Which model the
  members run is open.
- **Not here:** browse (the box in a web browser, which listens on this
  machine), by the owner's word.

## Keeping it for the future

The owner's ask (2026-12-02): stepping back, as a community project, for
archiving and the future, what is missing in a very basic sense. Little of
it is software. It is what lets an archive outlive the people who started
it. Each is a question for the owner, and most for the members as well.

- **Who keeps it after the keeper.** Today the archive hangs on one
  person: one GitHub account, one registrar's key, one domain, one person
  who knows how it fits together. Nothing says what happens when they
  stop. The basics:
  - a second steward, holding their own keys and access;
  - a short written handover: where everything is, what it costs, who to
    call;
  - an institution that agrees to keep a copy, such as the Internet
    Archive, a university library's special collections, or a scooter or
    motorcycle museum.

  Community archives seldom end for want of software; they end when the
  keeper does. Who the second steward is, and which institution to ask,
  is open.
- **Whose it is, and on what terms.** Three separate gaps:
  - *The photos.* The 380,000-odd are the scoot.net photographers'. No
    rights statement is given for them, and there is no way to ask for one
    to be taken down or credited rightly. rightsstatements.org's "In
    Copyright – Rights-holder(s) Unlocatable or Unidentifiable" is the
    usual statement for such a gathering.
  - *The licence.* LICENSE and NOTICE.md put the copyright in one person's
    name. That holds for the code and the keeper's own writing, but not
    for the community's material, which isn't one person's to license.
    What the archive's own content is licensed under, and by whom, is
    open.
  - *The stories.* consent-register keeps what a narrator agreed to:
    kept, shown, shown with their name, until a date, or only after their
    death (since 2026-12-05, a death the member seals), and their words
    come into a member's box only by it. Libraries also use a one-page deed
    of gift: who may hear it, and what their family may ask of it later. A
    plain one for NASA's narrators isn't written.
- **A copy that needs none of this software.** Fifty years from now
  Python, Willow and this runtime may all be gone. The archive itself
  should be plain files with a plain readme anyone can open, kept in at
  least three places, one not run by the keeper. BagIt is the library
  standard for such a package. The runtime's base now holds Willow's
  keeping (2026-12-02): backup, restore-drill, three-two-one (three
  verified copies on two kinds of storage, one away), fixity, format-rot
  (formats that may stop opening), ro-crate (a package an institution or
  Zenodo can take in) and print (the paper copy). What none of them makes
  is plain files that stand without Willow; ro-crate is the nearest, its
  files plain and described, read by any RO-Crate tool.
- **The same few facts for every item.** Each photo, flyer, patch and
  story wants who, what, when, where, where it came from, and its rights:
  - dates allowed to be uncertain ("about 1998");
  - one list of names, so a rider's scene name is the same person across
    rallies, with a mark for those who have died (Names Given Not Chosen,
    Grief Makes Space). Since 2026-12-05 the base's `people` roster shows
    `died DATE` for anyone whose death a member sealed (consent-register's
    `died`: who, the day, who said so), and their lines open with it; a
    scene name and a given name are still two rows until nicknames joins
    them;
  - one plain record form a stranger can read (Dublin Core is the usual
    one).

  The rally records have some of this already. Photos, patches and
  stories have no common form yet.
- **A way to hand things in.** Members have shoeboxes of photos, flyers,
  zines, VHS tapes, patches and shirts. Nothing says how to scan them,
  who records who gave what, when and on what terms, or where the
  originals go after. A one-page "how to give something to the archive"
  and an intake record would do. Whether the archive takes originals at
  all, or only copies, is open.
- **Who decides.** A community archive meets disputes: rival clubs, an old
  feud, someone who wants a photo gone, a family who wants a memorial
  changed. Corrections Not Erasure is a start, but nothing says who makes
  the call, how a disagreement is settled, or what is public and what is
  for members only. A short charter, agreed by the members, is open.
- **Collecting now, not only the past.** The scene is alive: rallies every
  year, and the people who remember the eighties and nineties are in their
  sixties now. High Rollers 2026 (above) was one window. What's missing is
  the habit: someone at each rally with a recorder and the memoir
  questions, and younger riders brought in to carry it on.
- **A way in for people who don't use a terminal.** Everything in the
  runtime runs from a command line, which is a wall for most of the
  members it is for. The `today` front door and big print (above) and
  SPEC's question 2 (below) touch it; it stays the largest practical gap
  between what is built and who it is for.

## SPEC's open questions, as they stand

1. **Peer-to-peer technology** (WebRTC, libp2p, Hyperswarm): open. Willow's
   share moves sealed packages by any carrier; which carrier is the open
   part.
2. **How a non-technical person runs their own node**: open.
3. **ScooterBBS, same repo or split**: open (above).
4. **The domain**: open.
5. **High Rollers 2026**: open (above).
6. **The sync model**: conflict answered by share and kept-clash (above);
   what is shared by default, open.
7. **Identity without accounts**: resolved in SPEC.md (an email and
   password kept on the person's machine).
