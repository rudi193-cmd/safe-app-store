# Every file

Every file in the runtime, and what it is. `tests/test_files.py` fails if
this list and the folder ever disagree. Caches and anything hidden are left
out. [README.md](README.md) is the front page. The runtime itself is
osier's, by [osier.pin.json](osier.pin.json).

```
README.md                the front page: the three lines, the policy and the registry, running it, Riggs, the provider
FILES.md                 this file
osier.pin.json           the osier this runs on: its commit, and which file is the base
base.json                what every member's box runs, what a member may add, each with its reason, and NASA's house
personas/riggs.md        Riggs, the archive's voice, as a Willow persona card: the old app's public Riggs and its five principles
questions.txt            NASA's questions for a narrator, memoir's list: a `then:` line follows the one above it
tests/conftest.py        a small archive made up for the tests, a member's install laid from it by osier, and a stand-in model server
tests/test_nasa.py       the house signed in; the archive mirrored and asked; place-names with the map; Riggs asks NASA's questions
tests/test_files.py      FILES.md is the folder
```
