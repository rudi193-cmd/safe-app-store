"""runtime.py: NASA's archive as a box, from Willow's pieces. Python 3.9+.

    python runtime.py start --box BOX --key FILE --archive NASA [--pile FOLDER] [--words FILE]
    python runtime.py ask   --box BOX QUESTION...
    python runtime.py run   --box BOX NAME [ARGS...]

**`start`** lays a member's box from the archive, the first time. It mirrors
the archive into the pile (`--pile`, or a new folder beside the box,
`BOX-files`), with the add-ons NASA was rebuilt from: the rally records
and the site's data by gather and json-paths, one record a passage (not
the photo list or the site's own search index), and the hand-written rally
notes out of the site's pages by web-pages `--data`. Then it lays the box
with the kernel's own `init`, which writes the member's seal key at `--key`;
nothing here reads it. It records the install beside the box
(`BOX.runtime/install.json`) and says what to do next. A box, a key or a
pile that is there already is refused: a box is laid again beside, never
over. The archive is only read.

`start` also builds the box's index (index-cache), kept beside the box
in `BOX.runtime/index`, mode 700: it holds the archive's text, so it is as
private as the box.

**`ask`** is the kernel's own bite, answered from the kept index, in this
one program, as osier's runtime answers: index-cache brings the index
current (reading only files that moved), batch-ask's scan narrows which
passages the kernel's own `rank` looks at, and the kernel writes its own
bite row. It prints what `kernel.py bite` prints, the same JSON, passages
and exit code, so whatever is asked can still be proposed and sealed; a
sealed answer is served first. When the index can't be used it is the
kernel's bite, which says why. On the archive's 1,176 files a question
takes a tenth of the time the kernel's bite takes reading the folder.

Each passage carries **`lacks`**: the question's content words it doesn't
hold, by the kernel's own matching and the box's words list. The kernel
serves a passage holding half the words, so a rally that holds "rally" and
"2004" and not the town asked about is shown as missing the town. Nothing
served changes; the miss is said.

What `ask` and `run` print goes through privacy's own **scrub**: the same
passages, with phone numbers, emails, card, bank and ID numbers and keys
withheld, and counted ("withheld"). The archive was scraped from public
pages, and a member's own files come in beside it.

**`run`** runs one add-on the base names (base.json), by the first command
its own card gives, from the pinned Willow: the member's ARGS follow it,
and `--box` is the install's, put after the card's verb when it has one
(`run --box BOX tip-pin pin --to FILE`). A `--box` of the member's is
refused. Its paths are the member's, read from where they stand. Its exit
code is the add-on's.

Every command refuses a Willow that isn't the pinned one
(`python willow_pin.py check`). Nothing here seals, signs, or reads a key.

Exit codes, the kernel's: 0 done or served; 42 nothing to serve; 2 refused.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import willow_pin  # noqa: E402

WILLOW = willow_pin.default_root()
ALIVE, ESCALATE, REFUSED = 0, 42, 2
KERNEL = WILLOW / "kernel.py"
INDEX_CACHE = WILLOW / "adapters" / "stdlib" / "index-cache" / "index_cache.py"
SCAN = WILLOW / "adapters" / "stdlib" / "batch-ask" / "scan.py"
PRIVACY = WILLOW / "adapters" / "stdlib" / "privacy" / "privacy.py"
BASE = HERE / "base.json"

#: `python SCRIPT ARGS`, but with the script's compiled code kept between
#: runs (Model-Context-Provider's, unchanged): Python compiles a script it is
#: handed from its source every time, and keeps a module's. This loads the
#: script as `__main__` from its file, by the loader that reads and writes
#: __pycache__, so the kernel's 66 KB isn't compiled again for every run.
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


def run(script: Path, *argv, cwd: Path = WILLOW) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-c", LAUNCH, str(script), *map(str, argv)],
                          capture_output=True, text=True, stdin=subprocess.DEVNULL,
                          cwd=cwd, check=False)  # fmt: skip


def base() -> dict:
    return json.loads(BASE.read_text(encoding="utf-8"))["base"]


def script_of(name: str) -> tuple[Path | None, bool, bool]:
    """How the add-on's card says it is run, as osier's addons.command reads
    it: (its script, whether the command starts with a verb, whether it
    takes --box), from the card's first `python adapters/stdlib/NAME/x.py`
    line; no script when it shows none."""
    card = WILLOW / "adapters" / "stdlib" / name / "README.md"
    try:
        text = card.read_text(encoding="utf-8")
    except OSError:
        return None, False, False
    pat = rf"python3? adapters/stdlib/{re.escape(name)}/(\S+\.py)((?:[ \t]|\\\n)[^\n]*)"
    m = re.search(pat, text)
    if not m:
        return None, False, False
    rest = m.group(2).replace("\\\n", " ").split()
    verb = bool(rest) and not rest[0].startswith("-")
    return card.parent / m.group(1), verb, "--box" in rest


def load(path: Path, name: str):
    """A module of the pinned Willow, by its file."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def beside(box: Path) -> Path:
    """Where the runtime keeps what is the box's but not in it."""
    return box.parent / (box.name + ".runtime")


def installed(box: Path) -> dict | None:
    try:
        doc = json.loads((beside(box) / "install.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return doc if isinstance(doc, dict) and (box / "kernel.json").is_file() else None


# ── start ────────────────────────────────────────────────────────────────────
def mirror(archive: Path, pile: Path) -> str | None:
    """Mirror the archive into the pile; say what refused, or None."""
    gather = script_of("gather")[0]
    paths = script_of("json-paths")[0]
    pages = script_of("web-pages")[0]
    if None in (gather, paths, pages):
        return "the pinned Willow lacks gather, json-paths or web-pages"
    with tempfile.TemporaryDirectory() as tmp:
        json_in = Path(tmp) / "json"
        steps = [
            (gather, "--from", archive / "data", "--to", json_in / "archive",
             "--keep", ".json", "--skip", "photos.json"),
            (gather, "--from", archive / "web" / "data", "--to", json_in / "site",
             "--keep", ".json", "--skip", "search_index.json"),
            (paths, "mirror", "--from", json_in, "--to", pile),
            (pages, "mirror", "--from", archive / "web", "--to",
             pile / "site" / "web", "--data"),
        ]  # fmt: skip
        for script, *argv in steps:
            got = run(script, *argv)
            if got.returncode != ALIVE:
                return f"{script.name} refused: {(got.stderr or got.stdout).strip()}"
    return None


def do_start(o: dict) -> int:
    box, key = Path(o["--box"]).resolve(), Path(o["--key"]).resolve()
    archive = Path(o["--archive"]).resolve()
    pile = (
        Path(o["--pile"]).resolve()
        if o.get("--pile")
        else box.with_name(box.name + "-files")
    )
    words = Path(o["--words"]).resolve() if o.get("--words") else None
    for p, what in ((box, "a box"), (key, "a key"), (pile, "a pile")):
        if p.exists():
            return refuse(
                f"{p} is there already; {what} is laid again beside, never over"
            )
    if not box.parent.is_dir():
        return refuse(f"{box.parent} is not a folder")
    if not (archive / "data").is_dir() or not (archive / "web").is_dir():
        return refuse(f"{archive} isn't NASA's archive: no data/ and web/ in it")
    if words is not None and not words.is_file():
        return refuse(f"{words} is not a file")
    for p in (box, pile):
        if p == archive or archive in p.parents:
            return refuse(f"{p} is inside the archive; the archive is only read")
    pile.mkdir(parents=True)
    why = mirror(archive, pile)
    argv = ["init", "--box", box, "--pile", pile, "--key", key]
    if words is not None:
        argv += ["--words", words]
    got = None if why else run(KERNEL, *argv)
    if why or got.returncode != ALIVE:  # nothing of this run is left behind
        shutil.rmtree(pile, ignore_errors=True)
        if box.is_dir() and not (box / "record.jsonl").exists():
            shutil.rmtree(box, ignore_errors=True)
        return refuse(why or f"the kernel refused the box: {got.stderr.strip()}")
    beside(box).mkdir(exist_ok=True)
    files = sum(1 for p in pile.rglob("*") if p.is_file())
    (beside(box) / "install.json").write_text(json.dumps({
        "archive": str(archive), "pile": str(pile),
        "willow": willow_pin.load()["commit"], "base": sorted(base()),
        "at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }, indent=1) + "\n")  # fmt: skip
    said = keep_index(box)
    me = Path(sys.argv[0]).name if sys.argv and sys.argv[0] else "runtime.py"
    print(f"NASA's archive as a box, at {box}")
    print(f"  {files} files mirrored from {archive} into {pile}")
    print(f"  your seal key is {key}: keep it; nothing here reads it")
    if words is not None:
        print(f"  your words list is {words}")
    print(f"  index: {said}")
    print("\nNext:")
    print(f"  python {me} ask --box {box} your question")
    print(f"  python {me} run --box {box} NAME   # one of: {', '.join(sorted(base()))}")
    geo = archive / "web" / "data" / "geo.json"
    if geo.is_file():
        print(f"  python {me} run --box {box} place-names --at {geo}")
    print(f"  python {me} run --box {box} backup --to FOLDER   # never beside your key")
    return ALIVE


# ── the index ────────────────────────────────────────────────────────────────
def index_of(box: Path) -> Path:
    return beside(box) / "index"


def keep_index(box: Path) -> str:
    """Bring the box's index current; say what index-cache said."""
    at = index_of(box)
    got = run(INDEX_CACHE, "--box", box, "--to", at)
    if at.is_dir():
        os.chmod(at, 0o700)
    return (got.stdout or got.stderr).strip()


def indexed(box: Path, text: str, at: Path) -> dict | None:
    """The kernel's bite from the kept index, or None when the index can't
    answer for this box (then the kernel reads the folder and says why).
    The passages are the kernel's own: scan only narrows which ones its
    `rank` looks at; the row is the kernel's `append`, as its bite writes.
    osier's runtime's, unchanged."""
    kernel = sys.modules["kernel"]
    cache = load(INDEX_CACHE, "willow_index_cache")
    scan = load(SCAN, "willow_scan")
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


# ── ask and run ──────────────────────────────────────────────────────────────
def lacking(box: Path, question: str, doc: dict) -> dict:
    """Beside each passage served, the question's content words it doesn't
    hold, by the kernel's own matching (`held_by`, with the words list the
    bite was asked with). What is served, and its order, are the kernel's.
    osier's runtime's, unchanged."""
    kernel = sys.modules["kernel"]
    want = sorted(set(kernel.words(question)) - kernel.FUNCTION)
    cfg = kernel.config(box) or {}
    alias: dict = {}
    if "words" in cfg:
        got, _, why = kernel.read_words(Path(cfg["words"]), box)
        alias = got if not why and got else {}
    for s in doc.get("served", []):
        c = {"text": s["text"], "path": s["where"].rsplit(":", 1)[0]}
        s["lacks"] = [w for w in want if not kernel.held_by(w, kernel.toks(c), alias)]
    return doc


def withheld(doc: dict) -> dict:
    """What prints, through privacy's own scrub: the same passages,
    personal data and keys withheld, and counted."""
    privacy = load(PRIVACY, "willow_privacy")
    found: dict = {}
    for s in doc.get("served", []):
        listed = privacy.password_list(s["where"].rsplit(":", 1)[0])
        s["text"] = privacy.scrub(s["text"], found, listed)
    if "answer" in doc:
        doc["answer"] = privacy.scrub(doc["answer"], found)
    doc["withheld"] = dict(sorted(found.items()))
    return doc


def do_ask(box: Path, question: str) -> int:
    if installed(box) is None:
        return refuse(f"{box} isn't an install; runtime.py start lays one")
    sys.path.insert(0, str(WILLOW))
    import kernel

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
            print(got.getvalue(), end="")
            return code
    print(json.dumps(withheld(lacking(box, question, doc)), ensure_ascii=False))
    return ALIVE if doc["state"] in ("sealed", "populated") else ESCALATE


def do_run(box: Path, name: str, args: list[str]) -> int:
    if installed(box) is None:
        return refuse(f"{box} isn't an install; runtime.py start lays one")
    if name not in base():
        return refuse(f"{name} isn't in the base; base.json names what runs here")
    script, verb_first, takes_box = script_of(name)
    if script is None:
        return refuse(f"{name}'s card shows no command to run")
    if any(a == "--box" or a.startswith("--box=") for a in args):
        return refuse("run says which box: the install's own")
    if takes_box:
        at = 1 if verb_first and args and not args[0].startswith("-") else 0
        args = [*args[:at], "--box", str(box), *args[at:]]
    got = run(script, *args, cwd=Path.cwd())  # its paths are the member's
    privacy = load(PRIVACY, "willow_privacy")
    found: dict = {}
    out, err = privacy.scrub(got.stdout, found), privacy.scrub(got.stderr, found)
    if found:
        err += "withheld by privacy: " + ", ".join(
            f"{n} {k}" for k, n in sorted(found.items())) + "\n"  # fmt: skip
    sys.stdout.write(out)
    sys.stderr.write(err)
    return got.returncode


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("start", "ask", "run"):
        return refuse("usage: runtime.py start|ask|run ... (see the docstring)")
    off = willow_pin.problems(WILLOW)
    if off:
        return refuse(
            f"Willow isn't the pinned one ({off[0]}); python willow_pin.py check"
        )
    verb, rest = argv[0], argv[1:]
    if verb == "ask":
        if len(rest) < 3 or rest[0] != "--box":
            return refuse("usage: runtime.py ask --box BOX QUESTION...")
        return do_ask(Path(rest[1]).resolve(), " ".join(rest[2:]))
    if verb == "run":
        if len(rest) < 3 or rest[0] != "--box":
            return refuse("usage: runtime.py run --box BOX NAME [ARGS...]")
        return do_run(Path(rest[1]).resolve(), rest[2], rest[3:])
    need, may = {"--box", "--key", "--archive"}, {"--pile", "--words"}
    o, i = {}, 0
    while i < len(rest):
        flag = rest[i]
        if flag not in need | may or flag in o or i + 1 >= len(rest):
            return refuse(f"start doesn't take {flag!r} there (see the docstring)")
        if not rest[i + 1]:
            return refuse(f"{flag} is empty")
        o[flag], i = rest[i + 1], i + 2
    missing = sorted(need - o.keys())
    if missing:
        return refuse(f"start needs {missing[0]}")
    return do_start(o)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
