# Every file

Every file in the runtime, and what it is. `tests/test_files.py` fails if
this list and the folder ever disagree. Caches and anything hidden are left
out. [README.md](README.md) is the front page. "osier's" and "the
provider's" mean the file is that repository's, unchanged.

```
README.md                the front page: the three lines, the policy and the registry, running it, the provider
FILES.md                 this file
ruff.toml                lint rules: Willow's, for Python 3.9 (osier's)
check.py                 the check a change is held to: the pin, ruff, the tests (osier's)
willow_pin.py            the Willow this runs on, held to its pin; repin and follow move it (osier's)
willow.pin.json          the pin: Willow's commit and every file of what runs, by SHA-256
provider.pin.json        the Model-Context-Provider the provider verb points at a box: its commit
base.json                what every member's box runs, and what a member may add, each with its reason
addons.py                the catalog read from Willow's cards, the signed policy, and a member adding an add-on by their seal (osier's)
registry.py              the registrar's signed list of whose key is whose: open, bind, rotate, revoke, who (osier's)
scene.py                 the registry's whole story with made-up people, as osier tells it for a firm (osier's)
personas/riggs.md        Riggs, the archive's voice, as a Willow persona card: the old app's public Riggs and its five principles
questions.txt            NASA's questions for a narrator, memoir's list: a `then:` line follows the one above it
runtime.py               a member's box: start (the archive mirrored in), bring, ask, run, suggest, interview, receive, backup, provider
bench.py                 how long a question takes, timed and compared as pyperformance does (the provider's)
tests/conftest.py        a small archive made up for the tests, a member's install laid from it, and a stand-in model server
tests/test_nasa.py       what NASA adds: the archive mirrored, backup, the provider at its pin
tests/test_runtime.py    start, bring, ask, run, suggest, receive (osier's, with NASA's add-ons named)
tests/test_addons.py     the catalog, the policy, local first, adding by seal (osier's, with NASA's add-ons named)
tests/test_registry.py   the registry's rules (osier's)
tests/test_suggest.py    suggest: Riggs's voice, local first and the cloud second, against a stand-in model server on 127.0.0.1
tests/test_interview.py  interview: memoir asks, Riggs drafts one follow-up by a stand-in server, the member keeps or drops it
tests/test_bench.py      bench.py's timing and pyperformance's t-test (the provider's)
tests/test_files.py      FILES.md is the folder (osier's)
```
