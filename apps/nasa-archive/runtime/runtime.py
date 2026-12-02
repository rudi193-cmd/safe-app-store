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

**`ask`** answers from the box: the kernel's `bite`, its JSON, passages
and exit code, unchanged. Only an install `start` made is asked.

**`run`** runs one add-on the base names (base.json) on the box, by the
command its own card gives, with `--box BOX` and whatever follows NAME.
Only an add-on whose card runs on a box is run this way; the others
(memoir, share) are run by the member, by their card.

Every command refuses a Willow that isn't the pinned one
(`python willow_pin.py check`). Nothing here seals, signs, or reads a key.

Exit codes, the kernel's: 0 done or served; 42 nothing to serve; 2 refused.
"""

from __future__ import annotations

import datetime as dt
import json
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
BASE = HERE / "base.json"


def refuse(why: str) -> int:
    print(f"refused: {why}", file=sys.stderr)
    return REFUSED


def run(script: Path, *argv, cwd: Path = WILLOW) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(script), *map(str, argv)],
                          capture_output=True, text=True, stdin=subprocess.DEVNULL,
                          cwd=cwd, check=False)  # fmt: skip


def base() -> dict:
    return json.loads(BASE.read_text(encoding="utf-8"))["base"]


def script_of(name: str) -> tuple[Path | None, bool]:
    """The add-on's script, as its card's first command line names it, and
    whether that line runs it on a box (its first argument is --box)."""
    card = WILLOW / "adapters" / "stdlib" / name / "README.md"
    try:
        text = card.read_text(encoding="utf-8")
    except OSError:
        return None, False
    pat = rf"python adapters/stdlib/{re.escape(name)}/(\w+\.py)([^\n]*)"
    m = re.search(pat, text)
    if not m:
        return None, False
    return card.parent / m.group(1), m.group(2).split()[:1] == ["--box"]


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
    gather, _ = script_of("gather")
    paths, _ = script_of("json-paths")
    pages, _ = script_of("web-pages")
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
    me = Path(sys.argv[0]).name if sys.argv and sys.argv[0] else "runtime.py"
    print(f"NASA's archive as a box, at {box}")
    print(f"  {files} files mirrored from {archive} into {pile}")
    print(f"  your seal key is {key}: keep it; nothing here reads it")
    if words is not None:
        print(f"  your words list is {words}")
    print("\nNext:")
    print(f"  python {me} ask --box {box} your question")
    runs = sorted(n for n in base() if script_of(n)[1])
    print(f"  python {me} run --box {box} NAME   # one of: {', '.join(runs)}")
    geo = archive / "web" / "data" / "geo.json"
    if geo.is_file():
        print(f"  python {me} run --box {box} place-names --at {geo}")
    return ALIVE


# ── ask and run ──────────────────────────────────────────────────────────────
def do_ask(box: Path, question: str) -> int:
    if installed(box) is None:
        return refuse(f"{box} isn't an install; runtime.py start lays one")
    got = run(KERNEL, "bite", "--box", box, question)
    sys.stdout.write(got.stdout)
    sys.stderr.write(got.stderr)
    return got.returncode


def do_run(box: Path, name: str, args: list[str]) -> int:
    if installed(box) is None:
        return refuse(f"{box} isn't an install; runtime.py start lays one")
    if name not in base():
        return refuse(f"{name} isn't in the base; base.json names what runs here")
    script, on_box = script_of(name)
    if script is None or not on_box:
        return refuse(f"{name} doesn't run on a box; its card says how to run it")
    if "--box" in args:
        return refuse("--box is the install's; run decides it")
    got = run(script, "--box", box, *args, cwd=Path.cwd())  # its paths are yours
    sys.stdout.write(got.stdout)
    sys.stderr.write(got.stderr)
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
