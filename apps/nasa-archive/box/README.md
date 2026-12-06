# NASA, rebuilt from willow pieces

The archive's files laid as willow boxes, and two stacks: one asks willow
which add-on does each thing NASA does, the other runs those add-ons over
NASA. The images are left out everywhere: each rally's `photos.json` (links
to its photos), `downloader/resolved_urls.json` and `phase2_progress.json`
(image addresses and download progress), and the favicons.

## The boxes

| Box | Laid from | What it is for |
|---|---|---|
| rallies, story, code | [rallies.txt](rallies.txt), [story.txt](story.txt), [code.txt](code.txt), read in place | asking the archive's raw files |
| willow | willow's `adapters`, `docs`, `constitution`, `ui` and its top-level files, read in place | asking willow which piece does what |
| nasa | the rally JSON as passages (below) as its pile, story and code read in place, [nasa-words.txt](nasa-words.txt) | the rebuild: NASA asked through willow's add-ons |
| nasa-pile | the same passages as its pile, nothing else | the add-ons that walk one folder (see Gaps) |

The rally JSON is turned into passages, one record each, by willow add-ons;
the pages' own words and the data they keep in their scripts by web-pages:

    gather.py --from NASA/data     --to WORK/json/archive --keep .json --skip photos.json
    gather.py --from NASA/web/data --to WORK/json/site    --keep .json --skip search_index.json
    json_paths.py mirror --from WORK/json --to WORK/mirror
    web_pages.py  mirror --from NASA/web  --to WORK/mirror/site/web --data

    kernel.py init --box BOXES/nasa --pile WORK/mirror \
      --from story=@box/story.txt --from code=@box/code.txt --words WORDS --key KEY
    kernel.py init --box BOXES/nasa-pile --pile WORK/mirror --words WORDS --key KEY
    ln -s NASA/web/data/geo.json BOXES/nasa-pile-geo.json    # the map's points, linked, for place-names --at

The words list must be owner-only (`install -m600 nasa-words.txt WORDS`).
One key approves answers in every box; keep it outside all of them.

## The stacks

    stack.py --box BOXES/willow    --stack willow-stack.md --to RUN
    stack.py --box BOXES/nasa-pile --stack nasa-stack.md   --to RUN

## NASA's features, piece by piece

What `willow-stack.md` found, and what `nasa-stack.md` did with it on the
2026-12-02 run.

| NASA did | Willow piece | On NASA |
|---|---|---|
| rally records | gather, json-paths | works: 1,164 files, one rally a passage |
| the hand-written rally notes | web-pages `--data` (built for this; willow branch `ccr-bcec81f5-m1l1no`) | the notes live only in `window._RALLY_DATA` in `web/rally.html` and `web/rallies.html`, which no box could see; now one rally a passage: "Just the Tiph Ogden" serves the Pharaohs 30th Anniversary, organized by Fat Bastard and Just the Tiph |
| where each rally was | place-names (built for this; willow branch `ccr-bcec81f5-m1l1no`), with `--at` the map's own geo.json; places (GeoJSON) | 176 places from the archive's own files, Moab first (203 lines). With `--at`, 98 get a point (Moab at 38.5735, -109.5482, from 11 rallies) and 23 are regions. Regions show where the map is wrong: New York spans 3,100 km because "Garden City - Shaken Not Stirred" (New York) carries Garden City, Utah's point, and Brooklyn, Sleepy Hollow and Saranac Lake sit on Manhattan's. Ogden and Paliza have no point: geo.json names neither. Bella, Dam and Grange, `city:` values a model guessed from rally names, have none either. No map drawn |
| the calendar | coming-up, calendar-out, calendar | runs; empty: the only entry is a placeholder |
| a rally's history | fuzzy-dates (reads month dates as of willow branch `ccr-bcec81f5-m1l1no`), timeline, first-mention | fuzzy-dates dates every rally to its month, 1997-05 to 2014-05; timeline and first-mention still go by whole days: see Gaps |
| correct the record | duplicates, contradictions, kept-clash | duplicates found `bbs_scraper.py` twice (root and `scraper/`), and repeated notable_facts; contradictions found one (15 years vs 16) |
| who was there | people (refined for this; willow branch `ccr-bcec81f5-m1l1no`) | the four its rally notes credit: Sweetpea, Dudley, Fat Bastard and Just the Tiph, a name of several words kept whole; not the clubs credited beside them (Pharaohs, Secret Society), not a host (Ogden, Phoenix), not its code; a narrator's "I met Lupe" seats Lupe |
| before it disappears | before-copy, wayback, warc, web-pages; fixity, backup, restore-drill | fixity hashed 1,164 files; the scrape side not yet run |
| browse and share | browse, static-search | not yet run |
| claims, stories, corrections | propose and seal (the kernel), digest | digest runs; nothing waiting yet |
| oral history | memoir (built for this; willow branch `ccr-bcec81f5-m1l1no`) | asks [oral-history.txt](oral-history.txt) a question at a time; a follow-up quotes the narrator and shows the rallies that hold what they said |
| consent for a story | consent-register (built for this; willow branch `ccr-bcec81f5-m1l1no`) | a narrator's grant over their folder, sealed by the archive's keeper; export lets out only what it covers |
| search by meaning | the words list, with synonyms (WordNet, an embedder to order it), stems, typos, abbreviations and nicknames to fill it; latent for the code | covered; nicknames reads a quoted nickname beside a name as of willow branch `ccr-bcec81f5-m1l1no`, and no longer reads the rally "Mummy Mayhem" as someone's mum; the archive's own files tie no nickname to a name. Synonyms needs WordNet's files on the machine |

## Gaps

- **Add-ons that walk one pile folder crashed on a box that reads from
  several places** on the 2026-12-02 run: coming-up, timeline, fixity,
  box-health and digest stopped with a traceback from `kernel.folder`
  (CONST-VI-9) instead of refusing. Hence `nasa-pile`. Fixed in willow
  (issue #383, closed 2026-12-05 by #411): on a box laid with `--from`
  those five run, and so do abbreviations, approved-only, merkle and table.
  `nasa-pile` stays in the commands above because that run used it; the
  stack hasn't been run over `nasa` since.
- **A rally's month is read; its day is not, and isn't known.**
  fuzzy-dates reads `date_rally: 2003-05` as EDTF `2003-05`. timeline and
  first-mention go by the kernel's whole days, so they still date
  Amerivespa by `enriched_at` (2026-03-15, when a model enriched the
  record), the only whole day in its passage: the record's provenance sits
  beside the rally's facts, and json-paths can't leave a key out.
- **The two rally pages carry the same data**, so `--data` writes it twice
  (`rally.html` and `rallies.html`, byte for byte); a bite serves the first.
  duplicates names the pair. The notes' sources are being found, to stand
  beside them.
- **json-paths can't skip a file**, so the images are kept out by gathering
  first, which copies the JSON (9.9 MB) into a pile.
- **Meaning is reached through the words list.** A narrator's "beehives"
  finds the archive's "hives" once nasa-words.txt has the line; synonyms
  proposes such lines from WordNet for every word of a question no file
  holds, to read before keeping.

## Oral history

One narrator, one folder of their own. memoir asks NASA's questions, one a
week (`--every 0` for a sitting), and keeps each answer as a dated file:

    memoir.py ask    --to NARRATOR --questions oral-history.txt --box BOXES/nasa-pile
    memoir.py answer --to NARRATOR --questions oral-history.txt --text "Amerivespa 2004 in Washington. We rode down from Philly in the rain."
    memoir.py ask    --to NARRATOR --questions oral-history.txt --box BOXES/nasa-pile --every 0

    memoir: populated, question 2 of 12: What do you remember about the ride there?
    ## you said
      2026-12-02-what-rally-was-your-first-one.md               Amerivespa 2004 in Washington. We rode down from Philly in the rain.
    ## in the box
      archive/data/rallies/2004-06-amerivespa/meta.json.txt:21  Held in the nation's capital, Washington D.C.

Name the narrator's folder as a source of the NASA box and their stories
are asked with the rallies. A prompt shows only when the archive holds half
of a sentence's words; nasa-words.txt is where a narrator's words meet the
archive's, and synonyms writes its lines.

## Consent

A narrator's stories leave their folder only by a grant they gave, sealed by
whoever holds the archive's key. Lay the box with the narrators' folders as
a source, then:

    consent_register.py grant  --box BOXES/nasa --narrator "Ada Okafor" --files narrators/ada \
        --may named --held-by "NASA archive" --until 2031-12-31
    kernel.py seal --box BOXES/nasa proposal:<sha256>           # the keeper, with their key
    consent_register.py export --box BOXES/nasa --files narrators --as named

`--may` is `keep` (kept, never shown), `publish` (shown without their name),
`named` (with it), or `none` (taken back). The newest sealed grant over a
folder stands; the old one stays on the record. Export prints only what a
standing grant lets out and names every file it refused.

## Sharing between members

The Pharaohs' history isn't in one database; it's in a lot of people's
memories. So nothing here gathers it into one. Each member keeps their own
box and their own key. What passes between them is a sealed answer, never a
folder, and two who remember it differently both stay on the record.

| Need | Piece | State |
|---|---|---|
| tell it | memoir: a question at a time, the answers in your own folder | built for NASA |
| claim it | the kernel's propose and seal, with your key; claim-check shows which of your files hold a claim's parts, and which parts no file names | built |
| share it | share: sealed answers sent to a member's key, checkable by them and by whoever they forward it to, without the folder | built |
| correct it | share `--replaces`: a correction follows the path the first answer took, a hop at a time; the first seal stays on everyone's record | built |
| answer someone | a proposal of your own that cites the answer they sent, sealed by you, and sent back | built (propose, share) |
| disagree | kept-clash: the answers members sent you, side by side, one thing given two dates or one word two meanings, each with who sealed it; neither is picked | built |
| say who may show it | consent-register: each narrator's grant over their own folder | built for NASA |
| two members vouch for one fact | witness: a second person's seal beside yours | idea |
| let a member ask part of your box | grant: their key, a path and a time, passed on only narrower, never your seal key | idea |

Between two members:

    share.py id      --to ME.id                                    # once each
    share.py send    --box MYBOX --id ME.id --answer proposal:<sha256> --for THEIR_KEY --to founding.pkg
    share.py receive --box THEIRBOX --id THEM.id --package founding.pkg
    kept_clash.py    RECEIVED/                                     # every package kept, side by side

The founding day is the worked case: December 23, 24 or 25, 1993, at the
Hill Street Coffee House. If one member's sealed memory says the 23rd and
another's the 24th, kept-clash sets them side by side, each with whose seal
it carries, and no one overwrites anyone.
