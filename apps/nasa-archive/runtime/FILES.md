# Every file

Every file in the runtime, and what it is. `tests/test_files.py` fails if
this list and the folder ever disagree. Caches and anything hidden are left
out. [README.md](README.md) is the front page.

```
README.md               the front page: the three lines, running it, the base, the check
FILES.md                this file
ruff.toml               lint rules: Willow's, for Python 3.9 (osier's, unchanged)
check.py                the check a change is held to: the pin, ruff, the tests (osier's, unchanged)
willow_pin.py           the Willow this runs on, held to its pin; repin and follow move it (osier's, unchanged)
willow.pin.json         the pin: Willow's commit and every file of what runs, by SHA-256
base.json               what every member's box runs, each with its reason
runtime.py              a member's box: start, ask, run
tests/test_runtime.py   start, ask and run on a small archive made up for it
tests/test_files.py     FILES.md is the folder (osier's, unchanged)
```
