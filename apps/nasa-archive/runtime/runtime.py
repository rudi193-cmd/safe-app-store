"""runtime.py: a member's NASA box, from what it is made of. Python 3.9+.

osier's runtime (github.com/rudi193-cmd/osier, runtime.py at 608ee19d), with
NASA's archive mirrored in at `start`, Willow's scripts run with their
compiled code kept, and three verbs from Model-Context-Provider: `backup`,
`provider`, and `read` for bench.py. What osier says of an organisation,
here is said of NASA: the registrar is whoever the members trust to say
whose key is whose, and the policy is the base every member's box runs.

    python runtime.py start --box BOX --policy FILE --registrar KEY --key FILE
                            --archive NASA
                            [--pile FOLDER] [--from NAME=FOLDER|NAME=@LIST ...] [--words FILE]
                            [--registry FILE]
    python runtime.py receive --box BOX --package FILE [--registry FILE]
    python runtime.py bring --box BOX [--policy FILE --registrar KEY] --reader NAME
                            --as LABEL --from FOLDER [--from FOLDER ...]
                            [--option ARG ...]
    python runtime.py ask   --box BOX QUESTION...
    python runtime.py run   --box BOX NAME [ARGS...]
    python runtime.py suggest --box BOX [--policy FILE --registrar KEY] [--weights FILE]
                              [--local URL] [--cloud URL --model NAME] [--voice FILE]
                              QUESTION...
    python runtime.py interview ask    --box BOX --to FOLDER [--questions FILE] [--every DAYS]
    python runtime.py interview answer --box BOX --to FOLDER --text WORDS
                              [--policy FILE --registrar KEY] [--weights FILE]
                              [--local URL] [--cloud URL --model NAME] [--voice FILE]
    python runtime.py interview skip   --box BOX --to FOLDER
    python runtime.py interview keep   --box BOX --to FOLDER [--text WORDS]
    python runtime.py interview drop   --box BOX --to FOLDER
    python runtime.py backup  --box BOX --to FOLDER
    python runtime.py provider --box BOX

**The archive.** `start` also mirrors NASA's archive (`--archive`, the app's
folder, only read) into the pile, in `PILE/nasa-archive/`, by the add-ons
NASA was rebuilt from: the rally records and the site's data by gather and
json-paths, one record a passage (not the photo list or the site's own
search index), and the hand-written rally notes out of the site's pages by
web-pages `--data`. A pile that holds `nasa-archive/` already, or lies in
the archive, is refused.

**`start`** makes a person's install, the first time, from the organisation's
policy: it checks the policy is signed by the registrar for the Willow this
runs, lays the box with the kernel's own `init` (which writes the person's
seal key at `--key`; nothing here reads it), records the install beside the
box, checks every add-on in the base holds, builds the index, and says what
to do next. The pile, where `bring` writes its mirrors, is `--pile` or a new
folder beside the box (`BOX-files`). A folder the person already keeps is
read where it is, never copied, by naming it as the pile (`--pile ~/notes`).
`--from` (several places, each read where it is kept) is refused for now:
on such a box, Willow's `share` can't send and `digest`, `coming-up`,
`pii-audit` and `stale-answers` stop, each asking `kernel.folder` for one
folder (Willow at the pinned commit); it comes back when they can. Without `--words`, when the base holds
`starter-words`, its first-day list is copied beside the box (`BOX-words.txt`,
readable only by the person) to start from. A box that is there already is
refused: a box is laid again beside, never over.

`start` also makes the person's `share` identity beside the box
(`BOX-id`; never the seal key), when the base holds `share`, and prints its
key for the registrar to register by the person's name.

**`receive`** takes in an answer a colleague sealed and sent, the Grove's
homecoming rule: the carrier is the person's (a thumb drive, a file sent
to oneself; nothing is fetched), and nothing is trusted until it is checked
here. `share receive` checks every layer and the chain, and writes a
`received` row whatever it found; then the registry (`--registry`, kept
with the install after) says whose each layer's key is, by its signed
rotations too, or that it is no one's the registrar named, or revoked. A
received answer is never the person's approval. 0 when it held and every
signer is registered; 42 when either is not; 2 refused.

**`bring`** takes the install's policy and registrar from what `start`
recorded, unless they are given (a box that isn't an install yet needs
both; a registrar other than the install's is refused). It turns the person's own files (a mail export, a Slack export, a
folder of office documents) into a text mirror the box reads. Only a reader
the install holds is run: one in the policy's base, or one the person added
by their seal, whose files are still the pinned ones (`addons.py readers`),
by the command its card gives. Nothing is chosen from a table in this code.

`--option` hands the reader one more argument of its own, as its card
gives it (`--option --messages` for git-history: commit messages without
their diffs). A flag the reader's card doesn't name is refused, and so are
`--from`, `--to` and `--box`, which bring decides. The options are part of
the bringing: the same folders with other options are another bringing.
With options, folders are read one at a time, since parallel-read takes
none.

Each folder is mirrored whole into `PILE/brought-in/NAME-LABEL/FOLDERNAME/`,
by the reader itself. More than one folder goes through `parallel-read`, one
worker a core, when the install holds it (it is in the base): the same bytes
as one after another, in a fraction of the time. Then the box's index is
brought current by `index-cache --box`, beside the box, so the next question
doesn't wait on reading the folder.

A mirror is never written over unless it is the same bringing again (the
same reader and label, from the same folders), as kept in
`BOX.runtime/brought-in.json`; a reader's re-mirror then overwrites each file
with its original's text again. A folder inside what the box reads already,
or inside the mirror, or holding it, is refused.

**Every `ask` checks the install first**: the policy `bring` named (kept
in `BOX.runtime/install.json`, its registrar fixed once written) must check,
and every add-on in its base must still be the files it pinned; otherwise
nothing is answered. When the install holds `privacy`, what prints goes
through privacy's own `scrub`: the same passages, with phone numbers,
emails, account, card and ID numbers and keys withheld, and counted.

**`run`** runs one add-on the install holds that isn't a reader (todo,
digest, secrets-audit, licenses, decisions…), checked the way `ask` checks:
the policy, and the add-on's files still the pinned ones. The command is the
first its card gives, from the pinned Willow; the person's ARGS follow it,
and `--box` is the install's, put after the card's verb when it has one
(`run --box BOX decisions chose ...`). A `--box` of the person's is
refused. What it prints goes through privacy's scrub when the install holds
privacy, the counts said after; its exit code is the add-on's.

Each passage `ask` prints carries **`lacks`**: the question's content words
it doesn't hold, by the kernel's own matching and the box's words list. The
kernel serves a passage holding half the words, and on a broad folder that
half is often the ordinary ones ("new", "get"): "which laptop does a new
hire get" served a commit line about a new game, `lacks: hire, laptop`.
Nothing served changes; the miss is said.

**`ask`** is the kernel's own bite, answered from the kept index, in this one
program: index-cache brings the index current (reading only files that
moved), batch-ask's scan narrows which passages the kernel's own `rank`
looks at, and the kernel writes its own bite row. It prints what
`kernel.py bite` prints, the same JSON, passages and exit code, so whatever
is asked can still be proposed and sealed. A sealed answer is served first,
as the kernel serves it. When the index can't be used it is the kernel's
bite, which says why. No model, no assistant and no network is involved:
the same bite Willow's claude-code and browse add-ons make from an index,
with neither of them.

**`suggest`** has a model suggest an answer, in Riggs's voice, which waits
for the member's seal like any other: local first, the cloud second, as
the old app's oral chat asked (a model on the machine, then a free cloud
tier). Each tier is given only the passages the kernel served, under
Willow's rule to answer only from them and cite each, and a reply that
cites nothing is proposed to no one. In turn, stopping at the first that
suggests:

1. **In this process**, with `--weights`: Willow's `in-process`, the
   weights loaded inside its own process (no server, no port), its claim
   naming them by SHA-256. Only when the install holds `in-process`, and
   only on a weights file the policy pins (`addons.py policy --models`):
   its size first, then its SHA-256. That hash is kept beside the box with
   the file's details (size, times, inode), so a model of gigabytes is read
   again only when those moved; a file seen changing within two seconds of
   its hashing is read again regardless. (osier's, unchanged.)
2. **A model server on this machine**: Willow's `local-model`, when the
   install holds it: Ollama, LM Studio, llama.cpp's server and the rest,
   found on their own ports (or `--local URL`, on this machine only). A URL
   off this machine is refused before a word goes out.
3. **The cloud**, only when the member names it for this question
   (`--cloud URL --model NAME`, its key from `OPENAI_API_KEY`), and only
   when the install holds `openai-compatible`: an add-on that leaves the
   machine, which a policy takes only by the registrar's `--let`, its
   reason signed in, and a member adds only by their own seal. What goes
   is what the bite served, as the kernel served it: privacy's scrub
   doesn't stand between them. Willow's `sent-log` says afterwards what
   left, and to where.

**The voice** is Riggs's ([personas/riggs.md](personas/riggs.md)), or
`--voice FILE`: a Willow persona card, compiled by `persona-card` the first
time and whenever it changes, its SHA-256 on the member's record, and put
before the rule (never in place of it), its hash in each suggestion's
claim.

**`interview`** is Willow's `memoir` with Riggs as the interviewer: one
narrator, their own folder (`--to`), a question at a time and their answers
kept there in their own words, a file each. Their list is `questions.txt`
in that folder, copied the first time from NASA's ([questions.txt](questions.txt))
or `--questions FILE`, and never written over. `ask` is memoir's, with the
box: under a follow-up, their answer is quoted and the archive's lines near
it shown, a prompt for the memory. The pace is the narrator's: a question
a week, or what a line `every: DAYS` in their list sets (`every: 1` a
day, `every: 0` whenever they ask), or `--every DAYS` for one ask. `skip`
passes a question by.

`answer` keeps their words by memoir, then Riggs drafts one follow-up to
what they said, by the same tiers as `suggest` (this process, a server on
this machine, then the cloud only when named for this answer, which takes
their words with it). He is shown the question, their answer and at most
three of the archive's passages near it, each as `ask` serves it, privacy's
scrub and all, and told to ask, never to tell. His question waits in their
folder (`.riggs-waiting.json`) and goes in their list only by the member's
own `keep` (or `keep --text` in their own words), as a `then:` line under
the question answered, marked as Riggs's, so memoir asks it next with their
answer quoted. `drop` lets it go. A question isn't a claim about the
archive, so nothing here is proposed or sealed; the answers stay the
narrator's, in their folder, until a box reads it like any other.

The index is kept in `BOX.runtime/index`, mode 700: it holds the folder's
text, so it is as private as the folder.

Exit codes, the kernel's: `bring` 0 something was mirrored, 42 nothing was
or the policy doesn't check, 2 refused; `ask` the bite's own.

**`backup`** is Model-Context-Provider's: Willow's backup of the box, and
beside it a zip of what this runtime keeps beside the box (`install.json`,
`brought-in.json`, `weights.json`; never the index, which is made again,
nor the share identity, a secret). Each copy is checked byte for byte
before it is kept, and one that fails is deleted. A folder holding the seal
key is refused, as Willow's backup refuses it.

**`provider`** points Model-Context-Provider at the box: its doors (an AI
assistant asks the box over MCP, never seals), its seal page (the member's
own click carries out the kernel's seal) and its set-up. The provider is
used as it is, by its pin (provider.pin.json: its commit, held to its git,
as willow_pin holds Willow), from `PROVIDER` (else a sibling folder named
Model-Context-Provider). This runs its `set_up.py --box BOX`, which only
checks and prints, and prints the line that starts the seal page for the
member to run. It never starts the seal page, writes a client's settings,
or opens anything.

**Never:** seals; reads a seal key; goes online, but for `--cloud` when the
member names it and the install holds it; starts the seal page; writes
anything but the archive's mirror, the mirrors `bring` makes, the index,
what is kept beside the box, a backup where it is told, a narrator's
folder by memoir and Riggs's waiting question, and, through the kernel's
bite, the box's record.
"""

from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import time
import io
import json
import re
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import willow_pin  # noqa: E402

WILLOW = willow_pin.default_root()
ALIVE, ESCALATE, REFUSED = 0, 42, 2
KERNEL = WILLOW / "kernel.py"
INDEX_CACHE = WILLOW / "adapters" / "stdlib" / "index-cache" / "index_cache.py"
PARALLEL = WILLOW / "adapters" / "stdlib" / "parallel-read" / "parallel_read.py"
BROUGHT = "brought-in"
ARCHIVE = "nasa-archive"  # where start mirrors the archive, in the pile
PROVIDER_PIN = HERE / "provider.pin.json"

#: `python SCRIPT ARGS`, but with the script's compiled code kept between
#: runs (Model-Context-Provider's runtime.LAUNCH, unchanged): Python compiles
#: a script it is handed from its source every time, and keeps a module's.
#: This loads the script as `__main__` from its file, by the loader that
#: reads and writes __pycache__, so the kernel isn't compiled on every run.
LAUNCH = (
    "import importlib.util as u,os,sys;"
    "p=sys.argv[1];sys.argv=sys.argv[1:];"
    "os.path.isfile(p) or (print(sys.executable+': can'+chr(39)+'t open file '+repr(p),"
    "file=sys.stderr),sys.exit(2));"
    "sys.path[0]=os.path.dirname(os.path.abspath(p));"
    "s=u.spec_from_file_location('__main__',os.path.abspath(p));m=u.module_from_spec(s);"
    "sys.modules['__main__']=m;s.loader.exec_module(m)"
)


def refuse(why: str) -> int:
    print(f"refused: {why}", file=sys.stderr)
    return REFUSED


def run(script: Path, *argv, cwd: Path | None = WILLOW) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-c", LAUNCH, str(script), *map(str, argv)],
                          capture_output=True, text=True, stdin=subprocess.DEVNULL,
                          cwd=cwd, check=False)  # fmt: skip


def script_of(name: str) -> Path | None:
    """An add-on's script, as the first command line of its card names it."""
    card = WILLOW / "adapters" / "stdlib" / name / "README.md"
    try:
        text = card.read_text(encoding="utf-8")
    except OSError:
        return None
    m = re.search(rf"python3? adapters/stdlib/{re.escape(name)}/(\S+\.py)", text)
    return card.parent / m.group(1) if m else None


def mirror_archive(archive: Path, to: Path) -> str | None:
    """Mirror NASA's archive into TO; say what refused, or None."""
    gather, paths, pages = (script_of(n) for n in ("gather", "json-paths", "web-pages"))
    if None in (gather, paths, pages):
        return "the pinned Willow lacks gather, json-paths or web-pages"
    with tempfile.TemporaryDirectory() as tmp:
        json_in = Path(tmp) / "json"
        steps = [
            (gather, "--from", archive / "data", "--to", json_in / "archive",
             "--keep", ".json", "--skip", "photos.json"),
            (gather, "--from", archive / "web" / "data", "--to", json_in / "site",
             "--keep", ".json", "--skip", "search_index.json"),
            (paths, "mirror", "--from", json_in, "--to", to),
            (pages, "mirror", "--from", archive / "web", "--to", to / "site" / "web",
             "--data"),
        ]  # fmt: skip
        for script, *argv in steps:
            got = run(script, *argv)
            if got.returncode != ALIVE:
                return f"{script.name} refused: {(got.stderr or got.stdout).strip()}"
    return None


def beside(box: Path) -> Path:
    """Where the runtime keeps what is the box's but not in it."""
    d = box.parent / (box.name + ".runtime")
    d.mkdir(exist_ok=True)
    return d


def index_of(box: Path) -> Path:
    return beside(box) / "index"


def keep_index(box: Path) -> str:
    """Bring the box's index current; say what index-cache said."""
    at = index_of(box)
    got = run(INDEX_CACHE, "--box", box, "--to", at)
    if at.is_dir():
        os.chmod(at, 0o700)
    return (got.stdout or got.stderr).strip()


def inside(a: Path, b: Path) -> bool:
    """a is b, or inside it."""
    return a == b or b in a.parents


def config(box: Path) -> dict | None:
    try:
        cfg = json.loads((box / "kernel.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return cfg if isinstance(cfg, dict) else None


def read_places(cfg: dict) -> list[Path]:
    """The folders the box reads: its pile, and each source that is a folder."""
    out = [Path(cfg["pile"]).resolve()] if "pile" in cfg else []
    out += [Path(v).resolve() for v in cfg.get("sources", {}).values()
            if not v.startswith("@")]  # fmt: skip
    return out


def brought(box: Path) -> list[dict]:
    f = beside(box) / "brought-in.json"
    try:
        rows = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return rows if isinstance(rows, list) else []


# ── bring ────────────────────────────────────────────────────────────────────
def do_bring(o: dict) -> int:
    import addons  # the policy and the catalog, only when bringing

    box = Path(o["--box"]).resolve()
    name, label = o["--reader"], o["--as"]
    froms = [Path(f).resolve() for f in o["--from"]]
    if not label.replace("-", "").replace("_", "").isalnum():
        return refuse("--as is a short name: letters, digits, - and _")
    if len({f.name for f in froms}) != len(froms):
        return refuse("two --from folders have the same name")
    if not all(f.is_dir() for f in froms):
        return refuse("each --from is a folder")
    cfg = config(box)
    if cfg is None:
        return refuse(f"{box} is not a box")
    if "pile" not in cfg:
        return refuse(f"{box} has no pile folder to mirror into; lay it with --pile")
    pol, why = addons.read_policy(Path(o["--policy"]), o["--registrar"])
    if why:
        print(f"the policy doesn't check: {why}")
        return ESCALATE
    held, why = addons.holding(box, pol)
    if why:
        return refuse(why)
    _, why = install(box, Path(o["--policy"]), o["--registrar"])
    if why:
        return refuse(why)
    script = addons.readers(held).get(name)
    if script is None:
        return refuse(
            f"{name} isn't a reader this install holds; addons.py list says what it may add"
        )

    mirror = Path(cfg["pile"]).resolve() / BROUGHT / f"{name}-{label}"
    for f in froms:
        if any(inside(f, p) for p in read_places(cfg)):
            return refuse(f"{f} is in what the box reads already")
        if inside(f, mirror) or inside(mirror, f):
            return refuse(f"{f} and the mirror hold one another")
    opts = o.get("--option") or []
    card = (script.parent / "README.md").read_text(encoding="utf-8")
    for a in opts:
        if a in ("--from", "--to", "--box"):
            return refuse(f"--option {a}: bring says where a reader reads and writes")
        if a.startswith("-") and not re.search(
            rf"(?<![\w-]){re.escape(a)}(?![\w-])", card
        ):
            return refuse(f"--option {a}: {name}'s card names no such option")
    this = {"reader": name, "as": label, "from": sorted(map(str, froms))}
    if opts:
        this["options"] = opts
    rows = brought(box)
    if mirror.exists() and this not in rows:
        return refuse(f"{mirror} is there already, from another bringing")

    made = not mirror.exists()
    mirror.mkdir(parents=True, exist_ok=True)
    if len(froms) > 1 and "parallel-read" in held and not opts:
        got = run(PARALLEL, "--reader", name, *[a for f in froms for a in ("--from", f)],
                  "--to", mirror)  # fmt: skip
        codes, how = [got.returncode], "through parallel-read"
        said = [got.stderr.strip()] if got.returncode == REFUSED else []
    else:
        codes, said = [], []
        for f in froms:
            got = run(script, "mirror", "--from", f, "--to", mirror / f.name, *opts)
            codes.append(got.returncode)
            if got.returncode == REFUSED:
                said.append(got.stderr.strip())
        how = "one at a time" if len(froms) > 1 else ""
    if REFUSED in codes:
        if made:  # only this run's own output is in it: none is left to block the next
            shutil.rmtree(mirror)
        return refuse(f"{name} refused: {'; '.join(said)}")
    if this not in rows:
        (beside(box) / "brought-in.json").write_text(
            json.dumps(rows + [this], indent=1) + "\n"
        )
    if ALIVE not in codes:
        print(f"{name} found nothing to read in {', '.join(f.name for f in froms)}")
        return ESCALATE
    print(f"brought in {len(froms)} folder{'s' * (len(froms) > 1)} with {name}"
          f"{' ' + how if how else ''}, to {mirror}")  # fmt: skip
    print(f"index: {keep_index(box)}")
    return ALIVE


# ── start ────────────────────────────────────────────────────────────────────
def do_start(o: dict) -> int:
    import addons

    box, key = Path(o["--box"]).resolve(), Path(o["--key"]).resolve()
    if box.exists():
        return refuse(f"{box} is there already; a box is laid again beside, never over")
    if key.exists():
        return refuse(f"{key} is there already; a new box has a new key")
    ident = box.with_name(box.name + "-id")
    if ident.exists():
        return refuse(f"{ident} is there already; a new install has a new identity")
    if o.get("--registry") and not Path(o["--registry"]).is_file():
        return refuse(f"{o['--registry']} is not a file")
    if o["--from"]:
        return refuse("--from is refused for now: share, digest, coming-up, pii-audit "
                      "and stale-answers in the base can't read a box laid from "
                      "several places yet; name your folder with --pile, read where "
                      "it is")  # fmt: skip
    if not box.parent.is_dir():
        return refuse(f"{box.parent} is not a folder")
    pol, why = addons.read_policy(Path(o["--policy"]), o["--registrar"])
    if why:
        print(f"the policy doesn't check: {why}")
        return ESCALATE
    cards = addons.catalog()
    off = sorted(n for n, files in pol["required"].items()
                 if not addons.holds(cards, n, files))  # fmt: skip
    if off:
        return refuse(f"the base doesn't hold: {', '.join(off)} changed since the "
                      "policy pinned it")  # fmt: skip
    pile = (
        Path(o["--pile"]).resolve()
        if o.get("--pile")
        else box.with_name(box.name + "-files")
    )
    made_pile = not pile.exists()
    if not made_pile and not pile.is_dir():
        return refuse(f"{pile} is not a folder")
    archive = Path(o["--archive"]).resolve()
    if not (archive / "data").is_dir() or not (archive / "web").is_dir():
        return refuse(f"{archive} isn't NASA's archive: no data/ and web/ in it")
    if inside(pile, archive) or inside(box, archive):
        return refuse(f"{pile} is inside the archive; the archive is only read")
    if (pile / ARCHIVE).exists():
        return refuse(
            f"{pile / ARCHIVE} is there already; a pile takes the archive once"
        )
    words = Path(o["--words"]).resolve() if o.get("--words") else None
    made_words = None
    if words is None and "starter-words" in pol["required"]:
        words = box.with_name(box.name + "-words.txt")
        if words.exists():
            return refuse(f"{words} is there already; name it with --words to use it")
        starter = cards["starter-words"].folder / "starter.py"
        got = run(starter, "copy", "--to", words)
        if got.returncode != ALIVE:
            return refuse(f"starter-words refused: {got.stderr.strip()}")
        made_words = words
    pile.mkdir(exist_ok=True)
    said = mirror_archive(archive, pile / ARCHIVE)
    argv = ["init", "--box", box, "--pile", pile, "--key", key]
    for f in o["--from"]:
        argv += ["--from", f]
    if words is not None:
        argv += ["--words", words]
    got = None if said else run(KERNEL, *argv)
    if said or got.returncode != ALIVE:  # nothing of this run is left behind
        shutil.rmtree(pile / ARCHIVE, ignore_errors=True)
        if made_words is not None:
            made_words.unlink(missing_ok=True)
        if made_pile and not any(pile.iterdir()):
            pile.rmdir()
        if box.is_dir() and not (box / "record.jsonl").exists():
            shutil.rmtree(box, ignore_errors=True)
        return refuse(said or f"the kernel refused the box: {got.stderr.strip()}")
    install(box, Path(o["--policy"]), o["--registrar"])
    remember(box, archive=str(archive))
    held, why = checked(box)
    if why:
        return refuse(why)
    mine = ""
    if "share" in held:  # the identity others send to; never the seal key
        got = run(held["share"].folder / "share.py", "id", "--to", ident)
        mine = got.stdout.split()[0] if got.returncode == ALIVE and got.stdout else ""
        if mine:
            remember(box, id=str(ident))
    if o.get("--registry"):
        remember(box, registry=str(Path(o["--registry"]).resolve()))
    said = keep_index(box)
    readers = addons.readers(held)
    print(f"{pol['org']}'s install at {box}")
    print(f"  the base: {len(pol['required'])} add-ons, all holding; "
          f"{len(pol['allowed'])} you may add")  # fmt: skip
    print(f"  your seal key is {key}: keep it; nothing here reads it")
    print(f"  your files' mirrors go in {pile}")
    if o["--from"]:
        print(
            f"  read where they are: {', '.join(f.split('=', 1)[0] for f in o['--from'])}"
        )
    if words is not None:
        print(
            f"  your words list is {words}{' (a first-day copy; edit it)' if made_words else ''}"
        )
    print(f"  index: {said}")
    if mine:
        print(f"  your share identity is {ident}: keep it. Give your registrar this "
              f"key to register, by your name:\n    {mine}")  # fmt: skip
    print("\nNext:")
    me = Path(sys.argv[0]).name if sys.argv and sys.argv[0] else "runtime.py"
    for n in readers:
        print(f"  python {me} bring --box {box} --reader {n} --as NAME --from FOLDER")
        print(f"      {n}: {held[n].line}")
    print(f"  python {me} ask --box {box} your question")
    runs = sorted(n for n, c in held.items() if c.role in ("page", "tools"))
    if runs:
        print(f"  python {me} run --box {box} NAME   # one of: {', '.join(runs)}")
    print(
        f"  python {me} receive --box {box} --package FILE   # an answer another member sent"
    )
    print(
        f"  python addons.py list --box {box} --policy {o['--policy']} --registrar ..."
    )
    if "tip-pin" in held:
        print("  tip-pin: write where your record ends somewhere this machine's "
              "willow can't reach (its card says how)")  # fmt: skip
    return ALIVE


# ── receive ──────────────────────────────────────────────────────────────────
def do_receive(o: dict) -> int:
    box, pkg = Path(o["--box"]).resolve(), Path(o["--package"]).resolve()
    if not pkg.is_file():
        return refuse(f"{pkg} is not a file")
    held, why = checked(box)
    if why:
        return refuse(why)
    if "share" not in held:
        return refuse("share isn't in this install")
    inst, _ = install(box)
    if not inst.get("id"):
        return refuse("this install has no share identity; start makes one")
    if o.get("--registry"):
        if not Path(o["--registry"]).is_file():
            return refuse(f"{o['--registry']} is not a file")
        remember(box, registry=str(Path(o["--registry"]).resolve()))
        inst, _ = install(box)
    if not inst.get("registry"):
        return refuse("no registry to say whose a key is: name it with --registry")
    # the check at home: every layer and the chain, by share; a row whatever it found
    got = run(held["share"].folder / "share.py", "receive", "--box", box,
              "--id", inst["id"], "--package", pkg)  # fmt: skip
    sys.stdout.write(got.stdout)
    sys.stderr.write(got.stderr)
    if got.returncode == REFUSED:
        return REFUSED
    # and whose each key is, by the registry the registrar signs
    who = run(HERE / "registry.py", "who", "--reg", inst["registry"],
              "--registrar", inst["registrar"], "--package", pkg)  # fmt: skip
    print("who signed it, by the registry:")
    for line in (who.stdout + who.stderr).strip().splitlines():
        print(f"  {line}")
    if who.returncode == REFUSED:
        return REFUSED
    return ALIVE if got.returncode == ALIVE and who.returncode == ALIVE else ESCALATE


# ── ask ──────────────────────────────────────────────────────────────────────
def load(path: Path, name: str):
    """A module of the pinned Willow, by its file."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def indexed(box: Path, text: str, at: Path) -> dict | None:
    """The kernel's bite from the kept index, or None when the index can't
    answer for this box (then the kernel reads the folder and says why).
    The passages are the kernel's own: scan only narrows which ones its
    `rank` looks at; the row is the kernel's `append`, as its bite writes."""
    kernel = sys.modules["kernel"]
    cache = load(INDEX_CACHE, "willow_index_cache")
    scan = load(WILLOW / "adapters" / "stdlib" / "batch-ask" / "scan.py", "willow_scan")
    with (
        contextlib.redirect_stdout(io.StringIO()),
        contextlib.redirect_stderr(io.StringIO()),
    ):
        if cache.main(["--box", str(box), "--to", str(at)]) != ALIVE:
            return None
    os.chmod(at, 0o700)
    cfg = kernel.config(box)
    alias, listed = {}, {}
    if "words" in cfg:  # asked with their words, as the kernel's bite asks
        alias, sha, why = kernel.read_words(Path(cfg["words"]), box)
        if why is not None:
            return None
        listed = {"words_sha256": sha}
    rows, breaks = kernel.read(box / "record.jsonl")
    k = kernel.bite_key(text)
    if breaks or k is None:
        return None
    ts = kernel.now()
    for subj, row in kernel.sealed(box, rows).items():  # a sealed answer first
        prop, asked, why = kernel.standing(box, rows, subj, row)
        if why is None and asked == k:
            kernel.append(box, ts, "bite", bite_key=k, answered_by=subj, served=[])
            return {"state": "sealed", "answer": prop["data"], "by": subj}
    served = scan.Index(at).rank(text, alias, None)
    refs = [{"id": c["id"], "where": f"{c['path']}:{c['line']}",
             "echo": kernel.echo(text, c["text"])} for c in served]  # fmt: skip
    kernel.append(box, ts, "bite", bite_key=k, served=refs, **listed)
    answers = [r for r in refs if not r["echo"]]
    state = "populated" if answers else "echo" if refs else "empty"
    return {"state": state, "bite_key": k,
            "served": [{**r, "text": c["text"]} for r, c in zip(refs, served)]}  # fmt: skip


def install(box: Path, policy: Path | None = None, registrar: str | None = None):
    """The install this box is: {policy, registrar}, kept beside the box.
    Given both, it is written, the first time; the registrar never changes
    after (a new one is a new install), the policy may, signed by it."""
    f = beside(box) / "install.json"
    try:
        was = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        was = None
    if policy is None:
        return was, None
    if was and was.get("registrar") != registrar:
        return (
            None,
            "this box's install has another registrar; a new one is a new install",
        )
    now = {**(was or {}), "policy": str(policy.resolve()), "registrar": registrar}
    if now != was:
        f.write_text(json.dumps(now, indent=1) + "\n")
    return now, None


def remember(box: Path, **fields) -> None:
    """Add to what the install keeps (its share identity, its registry)."""
    f = beside(box) / "install.json"
    was = json.loads(f.read_text(encoding="utf-8"))
    f.write_text(json.dumps({**was, **fields}, indent=1) + "\n")


def checked(box: Path):
    """(what the install holds, why not): the policy checks and every add-on
    in its base still holds. Asked every time; about 0.07 s."""
    import addons

    inst, _ = install(box)
    if not inst:
        return None, "this box isn't an install yet: bring names its policy"
    pol, why = addons.read_policy(Path(inst["policy"]), inst["registrar"])
    if why:
        return None, f"the policy doesn't check: {why}"
    held, why = addons.holding(box, pol)
    if why:
        return None, why
    off = sorted(set(pol["required"]) - set(held))
    if off:
        return None, (f"the base doesn't hold: {', '.join(off)} changed since the "
                      "policy pinned it")  # fmt: skip
    return held, None


def withheld(doc: dict, held: dict) -> dict:
    """What prints, through privacy's own scrub when the install holds it:
    the same passages, personal data and keys withheld, and counted."""
    if "privacy" not in held:
        return doc
    privacy = load(held["privacy"].folder / "privacy.py", "willow_privacy")
    found: dict = {}
    for s in doc.get("served", []):
        listed = privacy.password_list(s["where"].rsplit(":", 1)[0])
        s["text"] = privacy.scrub(s["text"], found, listed)
    if "answer" in doc:
        doc["answer"] = privacy.scrub(doc["answer"], found)
    doc["withheld"] = dict(sorted(found.items()))
    return doc


def do_run(box: Path, name: str, args: list[str]) -> int:
    """One add-on the install holds, by the command its card gives, on this
    box; what it prints through privacy when the install holds it."""
    import addons

    held, why = checked(box)
    if why:
        return refuse(why)
    card = held.get(name)
    if card is None:
        return refuse(f"{name} isn't an add-on this install holds; "
                      "addons.py list says what it may add")  # fmt: skip
    if card.role == "reads" and card.mirror:
        return refuse(f"{name} reads files in: runtime.py bring --reader {name}")
    how = addons.command(card)
    if how is None:
        return refuse(f"{name}'s card shows no command to run")
    script, verb_first, takes_box = how
    if any(a == "--box" or a.startswith("--box=") for a in args):
        return refuse("run says which box: the install's own")
    if takes_box:
        at = 1 if verb_first and args and not args[0].startswith("-") else 0
        args = [*args[:at], "--box", str(box), *args[at:]]
    got = run(script, *args, cwd=None)  # its paths are the member's
    out, err = got.stdout, got.stderr
    if "privacy" in held:
        privacy = load(held["privacy"].folder / "privacy.py", "willow_privacy")
        found: dict = {}
        out, err = privacy.scrub(out, found), privacy.scrub(err, found)
        if found:
            err += "withheld by privacy: " + ", ".join(
                f"{n} {k}" for k, n in sorted(found.items())) + "\n"  # fmt: skip
    sys.stdout.write(out)
    sys.stderr.write(err)
    return got.returncode


def lacking(box: Path, question: str, doc: dict) -> dict:
    """Beside each passage served, the question's content words it doesn't
    hold, by the kernel's own matching (`held_by`, with the words list the
    bite was asked with). What is served, and its order, are the kernel's;
    this only says what each passage is missing, so one that holds half the
    words, and not the one that matters, shows as that."""
    import kernel

    want = sorted(set(kernel.words(question)) - kernel.FUNCTION)
    cfg = config(box) or {}
    alias: dict = {}
    if "words" in cfg:
        got, _, why = kernel.read_words(Path(cfg["words"]), box)
        alias = got if not why and got else {}
    for s in doc.get("served", []):
        c = {"text": s["text"], "path": s["where"].rsplit(":", 1)[0]}
        s["lacks"] = [w for w in want if not kernel.held_by(w, kernel.toks(c), alias)]
    return doc


def read(box: Path, question: str) -> dict:
    """What `ask` prints, as a dict: the bite, `lacks` and privacy's scrub;
    a refusal as {"state": "refused", "why": ...}. bench.py times this."""
    sys.path.insert(0, str(WILLOW))
    import kernel

    held, why = checked(box)
    if why:
        return {"state": "refused", "why": why}
    doc = None
    if (box / "kernel.json").is_file():
        try:
            doc = indexed(box, question, index_of(box))
        except (OSError, ValueError):
            doc = None  # an index half there: the kernel reads the folder
    if doc is None:
        got = io.StringIO()
        with contextlib.redirect_stdout(got):
            code = kernel.main(["bite", "--box", str(box), question])
        try:
            doc = json.loads(got.getvalue())
        except ValueError:  # a refusal: the kernel's words, untouched
            return {"state": "refused", "why": got.getvalue().strip(), "code": code}
    return withheld(lacking(box, question, doc), held)


def do_ask(box: Path, question: str) -> int:
    doc = read(box, question)
    if doc["state"] == "refused":
        return refuse(doc["why"])
    print(json.dumps(doc, ensure_ascii=False))
    return ALIVE if doc["state"] in ("sealed", "populated") else ESCALATE


# ── suggest ──────────────────────────────────────────────────────────────────
def details(st: os.stat_result) -> list[int]:
    return [st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_ino]


def weights_sha(box: Path, f: Path) -> str:
    """The weights file's SHA-256, read again only when its details moved."""
    kept_at = beside(box) / "weights.json"
    try:
        kept = json.loads(kept_at.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        kept = {}
    st = f.stat()
    was = kept.get(str(f)) if isinstance(kept, dict) else None
    racy = was and st.st_mtime_ns >= was.get("at", 0) - 2_000_000_000
    if was and was.get("details") == details(st) and not racy:
        return was["sha256"]
    at = time.time_ns()
    h = hashlib.sha256()
    with f.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    kept = kept if isinstance(kept, dict) else {}
    kept[str(f)] = {"details": details(st), "sha256": h.hexdigest(), "at": at}
    kept_at.write_text(json.dumps(kept, indent=1) + "\n")
    return h.hexdigest()


RIGGS = HERE / "personas" / "riggs.md"


def voice_of(box: Path, held: dict, card: Path) -> tuple[Path | None, str]:
    """The compiled prompt of a persona card, kept beside the box, with its
    hash on the record by persona-card: compiled again only when the card
    changed. (None, why) when there is no voice to give."""
    if "persona-card" not in held:
        return None, "persona-card isn't in this install: no voice"
    script = held["persona-card"].folder / "persona_card.py"
    if run(script, "check", "--box", box, "--from", card).returncode == ALIVE:
        kept = beside(box) / f"{card.stem}.prompt"
        if kept.is_file():
            return kept, ""
    got = run(script, "--box", box, "--from", card)
    if got.returncode != ALIVE or "\n" not in got.stdout:
        return None, (got.stderr or got.stdout).strip()
    kept = beside(box) / f"{card.stem}.prompt"
    kept.write_text(got.stdout.split("\n", 1)[1], encoding="utf-8")
    return kept, ""


def tier(name: str, got: subprocess.CompletedProcess) -> int:
    """Say what a tier said; its exit code."""
    print(f"## {name}")
    sys.stdout.write(got.stdout)
    sys.stderr.write(got.stderr)
    return got.returncode


def prepared(o: dict):
    """What suggest and interview ask with, or why not: (box, held, voice,
    weights), each checked as osier's runtime checks it; an int refuses."""
    import addons

    box = Path(o["--box"]).resolve()
    if "--policy" in o:
        pol, why = addons.read_policy(Path(o["--policy"]), o["--registrar"])
        if why:
            print(f"the policy doesn't check: {why}")
            return ESCALATE
        held, why = addons.holding(box, pol)
    else:
        held, why = checked(box)
        pol = None
        if not why:
            inst, _ = install(box)
            pol, why = addons.read_policy(Path(inst["policy"]), inst["registrar"])
    if why:
        return refuse(why)
    card = Path(o.get("--voice") or RIGGS).resolve()
    if not card.is_file():
        return refuse(f"{card} is not a file")
    cloud = o.get("--cloud")
    if cloud and "openai-compatible" not in held:
        return refuse("the cloud isn't in this install: it comes in only by the "
                      "registrar's --let, and your own seal (addons.py add "
                      "openai-compatible)")  # fmt: skip
    weights = Path(o["--weights"]).resolve() if o.get("--weights") else None
    if weights is not None:
        if not weights.is_file():
            return refuse(f"{weights} is not a file")
        if "in-process" not in held:
            return refuse(
                "in-process isn't in this install; addons.py list says what it may add"
            )
        size = weights.stat().st_size
        pinned = {sha: m for sha, m in pol["models"].items() if m["bytes"] == size}
        sha = weights_sha(box, weights) if pinned else ""
        if sha not in pinned:
            return refuse(f"{weights.name} isn't a model the policy pins "
                          f"({len(pol['models'])} pinned, by sha256 and size)")  # fmt: skip
    voice, why = voice_of(box, held, card)
    if why:
        print(f"(no voice: {why})")
    return box, held, voice, weights


def do_suggest(o: dict) -> int:
    got = prepared(o)
    if isinstance(got, int):
        return got
    box, held, voice, weights = got
    cloud = o.get("--cloud")
    system = ["--system", voice] if voice else []
    q = o["question"]
    if weights is not None:
        script = held["in-process"].folder / "in_process.py"
        code = tier("in this process",
                    run(script, "ask", "--box", box, "--model", weights, *system, q))  # fmt: skip
        if code != ESCALATE:
            return code
    if "local-model" in held:
        script = held["local-model"].folder / "local_model.py"
        local = ["--url", o["--local"]] if o.get("--local") else []
        code = tier("a model server on this machine",
                    run(script, "ask", "--box", box, *local, *system, q))  # fmt: skip
        if code != ESCALATE:
            return code
    else:
        print("## a model server on this machine\nlocal-model isn't in this install")
    if not cloud:
        print("## the cloud\nnot asked: name it for this question with "
              "--cloud URL --model NAME")  # fmt: skip
        return ESCALATE
    script = held["openai-compatible"].folder / "openai_compatible.py"
    return tier("the cloud", run(script, "ask", "--box", box, "--url", cloud,
                                 "--model", o["--model"], *system, q))  # fmt: skip


# ── interview ────────────────────────────────────────────────────────────────
#: NASA's own questions, copied into a narrator's folder the first time
QUESTIONS = HERE / "questions.txt"
LIST = "questions.txt"  # the narrator's list, in their folder
WAITING = ".riggs-waiting.json"  # Riggs's question, waiting on the member
#: what Riggs is told about the job, after its card
INTERVIEW = (
    "You are interviewing a member of the scootering scene for the archive's "
    "oral history. Ask one short follow-up question about what they just "
    "said, in your own voice: one line, ending with a question mark. Ask only "
    "about what they said or what the archive's lines below hold; never tell "
    "them a fact, and say nothing but the question."
)
PASSAGES = 3  # the archive's lines Riggs is shown, at most
LONGEST = 200  # characters in a question Riggs drafts, at most


def memoir_of(held: dict):
    return load(held["memoir"].folder / "memoir.py", "willow_memoir")


def their_list(folder: Path, given: str | None) -> tuple[Path | None, str]:
    """The narrator's questions, in their folder: copied the first time from
    --questions or NASA's own; never written over by another list."""
    mine = folder / LIST
    if mine.is_file():
        if given and Path(given).resolve() != mine.resolve():
            return (
                None,
                f"{mine} is this narrator's list already; it is never written over",
            )
        return mine, ""
    src = Path(given) if given else QUESTIONS
    try:
        text = src.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        return None, f"the questions could not be read: {type(e).__name__}"
    mine.write_text(text, encoding="utf-8")
    print(f"(their questions: {mine}, from {src.name})")
    return mine, ""


def near(box: Path, said: str) -> list[dict]:
    """The archive's passages near what they said, a sentence at a time,
    through privacy as `ask` serves them: what Riggs is shown, and all."""
    out: list[dict] = []
    for sentence in re.split(r"[.!?\n]+", said):
        if len(out) == PASSAGES or not sentence.strip():
            continue
        doc = read(box, sentence)
        for s in doc.get("served", []):
            if s["where"] not in {x["where"] for x in out}:
                out.append(s)
                break
    return out


def drafted(reply: str) -> str:
    """The question in a reply: its first sentence ending in a question
    mark, or "" when it asks nothing (or rambles past LONGEST)."""
    for m in re.finditer(r"[^.!?\n]*\?", reply):
        q = m.group(0).strip().strip("\"'*-– ").strip()
        if q.endswith("?") and len(q) > 1:
            return q if len(q) <= LONGEST else ""
    return ""


def tiers(o: dict, held: dict, weights: Path | None):
    """Each model Riggs may ask, in order: (name, ask(chat) -> reply), or
    (name, why not). This process first, then a server on this machine,
    then the cloud, only when the member names it for this answer."""
    if weights is not None:
        ip = load(held["in-process"].folder / "in_process.py", "willow_in_process")
        try:
            model = ip.load(weights)
            yield "in this process", lambda chat: ip.answer(model, chat)
        except ImportError:
            yield "in this process", "llama-cpp-python isn't installed here"
    if "local-model" in held:
        lm = load(held["local-model"].folder / "local_model.py", "willow_local_model")
        urls = [o["--local"]] if o.get("--local") else []
        for _, url in lm.known(urls):
            offered = lm.models(url)
            if offered:
                yield (f"a model server on this machine ({url}, {offered[0]})",
                       lambda chat, u=url, m=offered[0]: lm.oc.ask_model(u, m, chat))  # fmt: skip
                break
        else:
            yield "a model server on this machine", "no local model server is running"
    else:
        yield "a model server on this machine", "local-model isn't in this install"
    if o.get("--cloud"):
        oc = load(held["openai-compatible"].folder / "openai_compatible.py",
                  "willow_openai_compatible")  # fmt: skip
        yield (f"the cloud ({o['--cloud']}, {o['--model']})",
               lambda chat: oc.ask_model(o["--cloud"], o["--model"], chat))  # fmt: skip
    else:
        yield "the cloud", ("not asked: name it for this answer with --cloud URL "
                            "--model NAME (your words go with it)")  # fmt: skip


def riggs_asks(o: dict, box: Path, held: dict, voice, weights, asked: str,
               said: str, folder: Path) -> int:  # fmt: skip
    """One follow-up from Riggs to what they said, kept in their folder to
    wait on the member: never put in their list but by `interview keep`."""
    shown = near(box, said)
    lines = [f"[{n}] {s['where']}: {' '.join(s['text'].split())[:300]}"
             for n, s in enumerate(shown, 1)]  # fmt: skip
    system = (
        Path(voice).read_text(encoding="utf-8") + "\n\n" if voice else ""
    ) + INTERVIEW
    user = (f"They were asked: {asked}\nThey said: {said}\n\n"
            + ("The archive holds, near what they said:\n" + "\n".join(lines)
               if lines else "The archive holds nothing near what they said."))  # fmt: skip
    chat = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    for name, ask in tiers(o, held, weights):
        print(f"## {name}")
        if isinstance(ask, str):
            print(ask)
            continue
        try:
            reply = ask(chat)
        except (OSError, ValueError, KeyError, IndexError, TypeError) as e:
            print(f"didn't answer: {type(e).__name__}")
            continue
        q = drafted(reply or "")
        if not q:
            print("Riggs asked nothing this time; memoir's own list goes on")
            return ESCALATE
        (folder / WAITING).write_text(json.dumps(
            {"follows": asked, "asks": q, "by": name}, ensure_ascii=False, indent=1
        ) + "\n", encoding="utf-8")  # fmt: skip
        b, f = shlex.quote(str(o["--box"])), shlex.quote(str(folder))
        print(f"Riggs would ask next: {q}")
        print(f"keep it: runtime.py interview keep --box {b} --to {f} "
              "[--text 'in your own words']")  # fmt: skip
        print(f"or let it go: runtime.py interview drop --box {b} --to {f}")
        return ALIVE
    return ESCALATE


def do_interview(act: str, o: dict) -> int:
    """memoir's interview of one narrator, in their folder, with Riggs: ask,
    answer (and Riggs drafts one follow-up), skip, keep or drop his draft."""
    if act in ("answer",):
        got = prepared(o)
        if isinstance(got, int):
            return got
        box, held, voice, weights = got
    else:
        box = Path(o["--box"]).resolve()
        held, why = checked(box)
        if why:
            return refuse(why)
    if "memoir" not in held:
        return refuse("memoir isn't in this install")
    folder = Path(o["--to"]).resolve()
    if not folder.is_dir():
        return refuse(f"{folder} is not a folder")
    mine, why = their_list(folder, o.get("--questions"))
    if why:
        return refuse(why)
    script = held["memoir"].folder / "memoir.py"
    talk = ["--to", folder, "--questions", mine]
    if act == "ask":
        every = ["--every", o["--every"]] if "--every" in o else []
        return tier("memoir", run(script, "ask", *talk, "--box", box, *every))
    if act == "skip":
        return tier("memoir", run(script, "skip", *talk))
    memoir = memoir_of(held)
    qs, why = memoir.questions(mine.read_text(encoding="utf-8"))
    if why:
        return refuse(f"{mine.name}: {why}")
    if act == "answer":
        i = memoir.next_one(qs, memoir.kept(folder))
        code = tier("memoir", run(script, "answer", *talk, "--text", o["--text"]))
        if code != ALIVE:
            return code
        return riggs_asks(
            o, box, held, voice, weights, qs[i][0], o["--text"].strip(), folder
        )
    waiting = folder / WAITING
    if not waiting.is_file():
        return refuse("Riggs has no question waiting for this narrator")
    draft = json.loads(waiting.read_text(encoding="utf-8"))
    if act == "drop":
        waiting.unlink()
        print(f"let go: {draft['asks']}")
        return ALIVE
    q = " ".join((o.get("--text") or draft["asks"]).split())
    lines = mine.read_text(encoding="utf-8").splitlines()

    def asks(line: str) -> str:
        s = line.strip()
        if not s or s.startswith("#"):
            return ""
        return s[len(memoir.THEN) :].strip() if s.lower().startswith(memoir.THEN) else s

    at = next((n for n, ln in enumerate(lines) if asks(ln) == draft["follows"]), None)
    if at is None:
        return refuse(f"{mine.name} no longer holds: {draft['follows']}")
    who = (
        "Riggs asked it"
        if q == draft["asks"]
        else "Riggs asked it; you put it in your words"
    )
    new = [*lines[: at + 1], f"# {who}, kept {time.strftime('%Y-%m-%d')}",
           f"{memoir.THEN} {q}", *lines[at + 1 :]]  # fmt: skip
    _, why = memoir.questions("\n".join(new))
    if why:
        return refuse(why)
    mine.write_text("\n".join(new) + "\n", encoding="utf-8")
    waiting.unlink()
    print(f"kept, to be asked next: {q}")
    return ALIVE


# ── backup ───────────────────────────────────────────────────────────────────
#: what the runtime keeps beside the box that a backup takes: never the
#: index (made again from the pile) and never a secret
KEPT = ("install.json", "brought-in.json", "weights.json")


def do_backup(box: Path, to: Path) -> int:
    """Willow's backup of the box, and a zip of what is kept beside it, each
    checked before it is kept (Model-Context-Provider's runtime.backup)."""
    held, why = checked(box)
    if why:
        return refuse(why)
    if not to.is_dir():
        return refuse(f"{to} is not a folder")
    inst, _ = install(box)
    if inst.get("id") and to.resolve() == Path(inst["id"]).parent:
        return refuse(
            f"{to} is where your share identity is; keep the backup elsewhere"
        )
    if "backup" not in held:
        return refuse("backup isn't in this install")
    got = run(held["backup"].folder / "backup.py", "--box", box, "--to", to.resolve())
    if got.returncode != ALIVE:
        return refuse((got.stderr or got.stdout).strip())
    made = re.search(r"willow-backup-\S+\.zip", got.stdout)
    zip_to = to / time.strftime("nasa-runtime-%Y%m%d-%H%M%S.zip", time.gmtime())
    if zip_to.exists():
        return refuse(f"{zip_to} is there already; never written over")
    files = [beside(box) / n for n in KEPT if (beside(box) / n).is_file()]
    with zipfile.ZipFile(zip_to, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f.name)
    with zipfile.ZipFile(zip_to) as z:
        same = sorted(z.namelist()) == sorted(f.name for f in files) and all(
            z.read(f.name) == f.read_bytes() for f in files
        )
    if not same:
        zip_to.unlink()
        return refuse("the runtime's copy didn't check out; deleted")
    print(f"the box: {made.group(0) if made else got.stdout.strip()}")
    print(f"beside it: {zip_to.name} ({', '.join(f.name for f in files)})")
    print("neither holds your seal key or your share identity: keep those apart")
    return ALIVE


# ── provider ─────────────────────────────────────────────────────────────────
def provider_root() -> Path:
    """Where Model-Context-Provider's git is: PROVIDER, else a sibling."""
    return Path(os.environ.get("PROVIDER", HERE.parent / "Model-Context-Provider"))


def provider_problem(root: Path) -> str | None:
    """Why the provider at ROOT isn't the pinned one, or None: its git must
    have the pinned commit, and its tracked files be that commit's."""
    try:
        commit = json.loads(PROVIDER_PIN.read_text(encoding="utf-8"))["commit"]
    except (OSError, ValueError, KeyError):
        return f"no provider pin at {PROVIDER_PIN}"
    if not (root / "runtime.py").is_file():
        return f"{root} isn't Model-Context-Provider: set PROVIDER to its git"
    for args in (
        ["cat-file", "-e", f"{commit}^{{commit}}"],
        ["diff", "--quiet", commit, "--"],
    ):
        got = subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                             text=True, check=False)  # fmt: skip
        if got.returncode != 0:
            return f"{root} isn't the provider at its pin, {commit[:12]}"
    return None


def do_provider(box: Path) -> int:
    held, why = checked(box)
    if why:
        return refuse(why)
    root = provider_root()
    why = provider_problem(root)
    if why:
        return refuse(why)
    env = {**os.environ, "WILLOW": str(willow_pin.source())}
    got = subprocess.run([sys.executable, str(root / "set_up.py"), "--box", str(box)],
                         capture_output=True, text=True, stdin=subprocess.DEVNULL,
                         cwd=root, env=env, check=False)  # fmt: skip
    sys.stdout.write(got.stdout)
    sys.stderr.write(got.stderr)
    print(f"\nYour seal page, started by you, never by an assistant:\n"
          f"    WILLOW={env['WILLOW']} {sys.executable} {root / 'seal_page.py'} --box {box}")  # fmt: skip
    return got.returncode


def main(argv: list[str]) -> int:
    verbs = ("start", "bring", "ask", "suggest", "interview", "receive", "run",
             "backup", "provider")  # fmt: skip
    if not argv or argv[0] not in verbs:
        return refuse(f"usage: runtime.py {'|'.join(verbs)} ... (see the docstring)")
    off = willow_pin.problems(WILLOW)
    if off:
        return refuse(
            f"Willow isn't the pinned one ({off[0]}); python willow_pin.py check"
        )
    verb, rest = argv[0], argv[1:]
    if verb == "backup":
        if len(rest) != 4 or rest[0] != "--box" or rest[2] != "--to":
            return refuse("usage: runtime.py backup --box BOX --to FOLDER")
        return do_backup(Path(rest[1]).resolve(), Path(rest[3]))
    if verb == "provider":
        if len(rest) != 2 or rest[0] != "--box":
            return refuse("usage: runtime.py provider --box BOX")
        return do_provider(Path(rest[1]).resolve())
    if verb == "ask":
        if len(rest) < 3 or rest[0] != "--box":
            return refuse("usage: runtime.py ask --box BOX QUESTION...")
        return do_ask(Path(rest[1]).resolve(), " ".join(rest[2:]))
    if verb == "run":
        if len(rest) < 3 or rest[0] != "--box":
            return refuse("usage: runtime.py run --box BOX NAME [ARGS...]")
        return do_run(Path(rest[1]).resolve(), rest[2], rest[3:])
    if verb == "suggest":
        flags = {"--box", "--policy", "--registrar", "--weights", "--local",
                 "--cloud", "--model", "--voice"}  # fmt: skip
        o, i = {}, 0
        while i + 1 < len(rest) and rest[i] in flags and rest[i] not in o:
            o[rest[i]], i = rest[i + 1], i + 2
        if "--box" not in o or i >= len(rest):
            return refuse(f"suggest needs {'a question' if '--box' in o else '--box'}")
        if ("--policy" in o) != ("--registrar" in o):
            return refuse("suggest takes --policy and --registrar together, or neither")
        if ("--cloud" in o) != ("--model" in o):
            return refuse("--cloud names its --model, and --model its --cloud")
        o["question"] = " ".join(rest[i:])
        return do_suggest(o)
    if verb == "interview":
        acts = {"ask": {"--questions", "--every"}, "skip": {"--questions"},
                "answer": {"--text", "--questions", "--policy", "--registrar",
                           "--weights", "--local", "--cloud", "--model", "--voice"},
                "keep": {"--text"}, "drop": set()}  # fmt: skip
        act = rest[0] if rest else ""
        if act not in acts:
            return refuse(f"usage: runtime.py interview {'|'.join(acts)} --box BOX "
                          "--to FOLDER ... (see the docstring)")  # fmt: skip
        o, i = {}, 1
        while i < len(rest):
            if rest[i] not in acts[act] | {"--box", "--to"} or rest[i] in o:
                return refuse(f"interview {act} takes no {rest[i]}")
            if i + 1 >= len(rest):
                return refuse(f"{rest[i]} needs a value")
            o[rest[i]], i = rest[i + 1], i + 2
        need = {"--box", "--to"} | ({"--text"} if act == "answer" else set())
        missing = sorted(need - set(o))
        if missing:
            return refuse(f"interview {act} needs {missing[0]}")
        if ("--policy" in o) != ("--registrar" in o):
            return refuse(
                "interview takes --policy and --registrar together, or neither"
            )
        if ("--cloud" in o) != ("--model" in o):
            return refuse("--cloud names its --model, and --model its --cloud")
        return do_interview(act, o)
    if verb == "receive":
        need, may = {"--box", "--package"}, {"--registry"}
    elif verb == "start":
        need = {"--box", "--policy", "--registrar", "--key", "--archive"}
        may = {"--pile", "--from", "--words", "--registry"}
    else:
        need = {"--box", "--reader", "--as", "--from"}
        may = {"--policy", "--registrar", "--option"}
    o: dict = {"--from": [], "--option": []}
    i = 0
    while i < len(rest):
        flag = rest[i]
        if flag not in need | may:
            return refuse(f"{verb} takes no {flag}")
        if i + 1 >= len(rest):
            return refuse(f"{flag} needs a value")
        if flag in ("--from", "--option"):
            o[flag].append(rest[i + 1])
        else:
            o[flag] = rest[i + 1]
        i += 2
    missing = sorted(need - {k for k, v in o.items() if v})
    if missing:
        return refuse(f"{verb} needs {missing[0]}")
    if verb == "start":
        return do_start(o)
    if verb == "receive":
        return do_receive(o)
    if ("--policy" in o) != ("--registrar" in o):
        return refuse("bring takes --policy and --registrar together, or neither")
    if "--policy" not in o:
        inst, _ = install(Path(o["--box"]).resolve())
        if not inst:
            return refuse("this box isn't an install yet: start it, or give "
                          "bring --policy and --registrar")  # fmt: skip
        o["--policy"], o["--registrar"] = inst["policy"], inst["registrar"]
    return do_bring(o)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
