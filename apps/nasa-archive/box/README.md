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

The rally JSON is turned into passages, one record each, by two willow add-ons:

    gather.py --from NASA/data     --to WORK/json/archive --keep .json --skip photos.json
    gather.py --from NASA/web/data --to WORK/json/site    --keep .json --skip search_index.json
    json_paths.py mirror --from WORK/json --to WORK/mirror

    kernel.py init --box BOXES/nasa --pile WORK/mirror \
      --from story=@box/story.txt --from code=@box/code.txt --words WORDS --key KEY
    kernel.py init --box BOXES/nasa-pile --pile WORK/mirror --words WORDS --key KEY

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
| where each rally was | places (GeoJSON); `web/data/geo.json` is a plain array, so json-paths | read as records; no map drawn |
| the calendar | coming-up, calendar-out, calendar | runs; empty: the only entry is a placeholder |
| a rally's history | timeline, first-mention | runs, misdated: see Gaps |
| correct the record | duplicates, contradictions, kept-clash | duplicates found `bbs_scraper.py` twice (root and `scraper/`), and repeated notable_facts; contradictions found one (15 years vs 16) |
| who was there | people | misreads: names Willow, Keep, Scotch; the rally files name clubs, not people |
| before it disappears | before-copy, wayback, warc, web-pages; fixity, backup, restore-drill | fixity hashed 1,164 files; the scrape side not yet run |
| browse and share | browse, static-search | not yet run |
| claims, stories, corrections | propose and seal (the kernel), digest | digest runs; nothing waiting yet |
| oral history | memoir, hermes | planned ideas only |
| consent for a story | consent-register | planned idea only |
| search by meaning | meaning | planned idea only |

## Gaps

- **Add-ons that walk one pile folder crash on a box that reads from several
  places.** coming-up, timeline, fixity, box-health and digest stop with a
  traceback from `kernel.folder` (CONST-VI-9) instead of refusing. Hence
  `nasa-pile`. A fix belongs in willow.
- **A rally's date isn't read as a date.** `date_rally: 2003-05` and `year:
  2003` carry no day, so timeline dates Amerivespa by `enriched_at`
  (2026-03-15, when a model enriched it) and first-mention calls 123
  mentions undated. Month-precision dates (fuzzy-dates' EDTF) or a full date
  line per rally would fix it.
- **json-paths can't skip a file**, so the images are kept out by gathering
  first, which copies the JSON (9.9 MB) into a pile.
- **Oral history, consent and meaning search are ideas, not add-ons.** They
  are the heart of what NASA wanted to add, and the first things to build.
