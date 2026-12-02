# The NASA boxes

Three willow boxes over this archive, each a list of the files it reads where
they are: nothing is copied. The images are left out: each rally's
`photos.json` (links to its photos), `downloader/resolved_urls.json` and
`phase2_progress.json` (image addresses and download progress), and the
favicons.

| Box | List | What it reads |
|---|---|---|
| rallies | [rallies.txt](rallies.txt) | 1,158 rallies' `meta.json`, the index, both calendars, clubs, geo |
| story | [story.txt](story.txt) | what the archive is for: README, SPEC, the SAFE OS proposals, contributing, sponsors, Riggs's profile and personas, the rally submission forms |
| code | [code.txt](code.txt) | the scrapers, the pipeline, the Astro site, the static web pages, the oral-history function and its database |

Lay them with willow's kernel (any checkout; WILLOW names it). The key is
made the first time and approves answers; keep it outside every box.

    for b in rallies story code; do
      python $WILLOW/kernel.py init --box BOXES/$b --from $b=@$PWD/apps/nasa-archive/box/$b.txt --key KEY
    done
    python $WILLOW/kernel.py bite --box BOXES/rallies "amerivespa california"

A rally's `meta.json` has no blank line, so each rally is one passage: a bite
serves whole rallies. To add a rally to the box, add its line to
`rallies.txt`; the box reads the list where it is.
