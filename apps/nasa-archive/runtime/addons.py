"""addons.py: what an install is made of, and what a person may add to it. Python 3.9+.

    python addons.py policy   --to FILE --id IDFILE --org NAME [--allow C,D,...] [--require A,B,...]
                              [--base FILE] [--models CARD,CARD] [--let FILE] [--now TS]
    python addons.py catalog  [--role ROLE]
    python addons.py list     --box BOX --policy FILE --registrar KEY [--json]
    python addons.py add      NAME --box BOX --policy FILE --registrar KEY [--now TS]
    python addons.py readers  --box BOX --policy FILE --registrar KEY

**The catalog** is every add-on in the Willow this install runs, read from
the cards themselves: each one's line, role, what it writes, where it goes
on the network, what it needs installed, and every file of it (its tests
aside) by SHA-256. Nothing is listed by hand. A reader whose card gives its
command (`python adapters/.../NAME.py mirror --from ... --to ...`, the
contract every file reader keeps) can be run by that line; one that gives
none is said so, and is never run by a guess.

**The policy** is the organisation's, made before an install is handed out:
a base every install has and the add-ons a person may add. Both start from
[base.json](base.json), each add-on with its reason: the base is what
everyone at work uses, the allowed list what an admin offers by default
(`--base FILE` names another file). `--require` adds to the base, and
`--allow` offers more; an add-on the admin moves from the default allowed
list into the base by `--require` leaves the allowed list. Each is pinned by its files' SHA-256, and those of
every add-on it uses (it loads their code), at the Willow commit the
install runs, and the whole signed by the registrar's `share` identity (the
same one that signs the registry; never a seal key).

Local first: by default nothing that leaves this machine is taken (a card's
`network` must be `none` or `loopback`, a model on this machine, never an
endpoint), and nothing that hands a passage to an assistant (a card with
`hands:`: every assistant hook and MCP server, since the hook can't see
which model its assistant sends to). That is the default, not the law: the
organisation's admin may let one through by name, with the reason, in a
file (`--let FILE`, `{"let": {NAME: WHY}}`), and the reason is signed into
the policy, so every install's list says what was let through and why. Only
an add-on a person may add can be let through; the base is always local,
needs nothing running and nothing installed beyond Python. Each is refused
by name. What an add-on does when run is its own card's to say, not
that of an add-on it loads code from (local-model loads openai-compatible's
and is held to this machine); the pin still holds every file it loads.

**The models** the organisation trusts are in the policy too (`--models`,
weights cards as Willow's weights-card writes them): each by its weights'
SHA-256 and size, so a site's own model, trained for its work, is named by
its bytes, and a runtime runs no other.

**Adding** is the person's. `add NAME` takes only an add-on the policy
allows, whose files are still the ones the policy pinned, and proposes it
at the kernel's door under its own question ("add add-on NAME"), citing
nothing, its files' hashes in the proposal. Nothing is added until the
person seals it with their key:

    python kernel.py seal --box BOX proposal:<sha256>

**The list** says what this install is made of: the base, each add-on the
person sealed (and at which row), each one waiting on their seal, and what
they may still add. An add-on whose files are no longer the ones that were
pinned (by the policy, for the base; by the seal, for an addition) is said
as changed, and is not counted as there.

**`readers`** prints, one a line, each reader the install holds and whose
files still hold: its name and the script its card names. That is the list
a runtime brings files in with, in place of a table written in its code.

Exit codes, the kernel's: 0 done, or nothing waits and nothing changed; 42
an addition proposed and waiting on a seal, something changed, or the
policy doesn't check; 2 refused.

**Never:** seals; reads a seal key (the kernel reads it, inside `sealed`);
runs an add-on; goes online; writes anything but the policy FILE (new) and,
through the kernel, the person's record.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import registry  # noqa: E402  (the pinned Willow, share and its kernel)
import willow_pin  # noqa: E402

WILLOW = registry.WILLOW
share, kernel, ed25519 = registry.share, registry.kernel, registry.ed25519
ALIVE, ESCALATE, REFUSED = registry.ALIVE, registry.ESCALATE, registry.REFUSED
refuse = registry.refuse

MARK = b"osier-policy/1\x1f"
POLICY = {"policy", "org", "willow", "required", "allowed", "models", "let", "by", "ts",
          "sig"}  # fmt: skip
MODEL = re.compile(r"<!-- willow-model\n(.*?)\n-->", re.S)
HERE_ONLY = {"none", "loopback"}
PATH = "addons/"  # where an addition is proposed, in the box's proposals
HEAD = re.compile(r"<!-- willow-addon\n(.*?)\n-->", re.S)


# ── the catalog ──────────────────────────────────────────────────────────────
@dataclass
class Card:
    name: str
    kind: str  # stdlib or deps
    line: str
    role: str
    writes: str
    network: str
    needs: str
    uses: list[str]  # add-ons it loads code from, by its card
    hands: str  # what it hands to a model or a program outside, by its card
    mirror: str | None  # the script its card runs `mirror` with, inside Willow
    folder: Path
    root: Path
    _files: dict[str, str] | None = None

    @property
    def online(self) -> bool:
        return self.network != "none"

    @property
    def leaves(self) -> bool:
        """It reaches past this machine (an endpoint, a service), by its card."""
        return self.network not in HERE_ONLY

    @property
    def files(self) -> dict[str, str]:
        """Its files (tests aside) by SHA-256, hashed on first asking only:
        a catalog of 300 cards reads 300 headers, and hashes the few a
        policy names."""
        if self._files is None:
            self._files = {
                p.relative_to(self.root).as_posix(): hashlib.sha256(
                    p.read_bytes()
                ).hexdigest()
                for p in sorted(self.folder.rglob("*"))
                if p.is_file()
                and "__pycache__" not in p.parts
                and willow_pin.pinned(p.name)
            }
        return self._files


def card_of(root: Path, kind: str, folder: Path) -> Card | None:
    readme = folder / "README.md"
    if not readme.is_file():
        return None
    text = readme.read_text(encoding="utf-8")
    m = HEAD.search(text)
    if not m:
        return None
    head = dict(line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line)
    name = folder.name
    run = re.search(
        rf"python3? (adapters/{kind}/{re.escape(name)}/\S+\.py)(?:\s*\\\n)?\s+mirror\b",
        text,
    )
    return Card(name=name, kind=kind, line=head.get("line", ""),
                role=head.get("role", ""), writes=head.get("writes", ""),
                network=head.get("network", ""), needs=head.get("needs", ""),
                uses=names(head.get("uses", "")), hands=head.get("hands", ""),
                mirror=run.group(1) if run else None, folder=folder, root=root)  # fmt: skip


def catalog(root: Path = WILLOW) -> dict[str, Card]:
    out = {}
    for kind in ("stdlib", "deps"):
        base = root / "adapters" / kind
        for folder in sorted(base.iterdir()) if base.is_dir() else []:
            card = card_of(root, kind, folder)
            if card is not None:
                out[card.name] = card
    return out


def pin(cards: dict[str, Card], name: str) -> dict[str, str] | None:
    """What an add-on is pinned by: its own files and those of every add-on
    it uses, and they use, since it loads their code. None when one it uses
    isn't in this Willow."""
    every = {name, *closure(cards, name)}
    if not every <= cards.keys():
        return None
    out: dict[str, str] = {}
    for n in sorted(every):
        out.update(cards[n].files)
    return out


def closure(cards: dict[str, Card], name: str) -> set[str]:
    """Every add-on that `name` uses, and they use, itself left out."""
    out, todo = set(), list(cards[name].uses) if name in cards else []
    while todo:
        n = todo.pop()
        if n not in out:
            out.add(n)
            todo.extend(cards[n].uses if n in cards else [])
    return out


def commit() -> str:
    return willow_pin.load()["commit"]


# ── the policy ───────────────────────────────────────────────────────────────
def policy_part(pol: dict) -> bytes:
    return MARK + kernel.canon({k: v for k, v in pol.items() if k != "sig"}).encode()


def policy_id(pol: dict) -> str:
    return "policy:" + hashlib.sha256(kernel.canon(pol).encode()).hexdigest()


def names(text: str) -> list[str]:
    return [n.strip() for n in text.split(",") if n.strip()]


BASE = HERE / "base.json"


def read_base(
    path: Path, seen: tuple[Path, ...] = ()
) -> tuple[list[str], list[str], str | None]:
    """The base's names and the names allowed by default, from a file of
    {"base": {name: why}, "allow": {name: why}}; every one needs its reason.
    A file that says `"extends": FILE` (beside it) adds to that file's: its
    base and allowed list after the other's, and what it puts in the base
    leaves the allowed list."""
    path = path.resolve()
    if path in seen:
        return [], [], f"{path.name} extends itself, through {seen[-1].name}"
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
        base, allow = doc.get("base", {}), doc.get("allow", {})
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        return [], [], f"could not read {path} as a base: {type(e).__name__}"
    for part in (base, allow):
        if not isinstance(part, dict) or not all(
            isinstance(v, str) and v.strip() for v in part.values()
        ):
            return [], [], f"every add-on in {path} needs its reason"
    if not base and not doc.get("extends"):
        return [], [], f"{path} has no base"
    was_base, was_allow = [], []
    if doc.get("extends"):
        was_base, was_allow, why = read_base(
            path.parent / doc["extends"], (*seen, path)
        )
        if why:
            return [], [], why
    names_ = list(dict.fromkeys(was_base + list(base)))
    allowed = [n for n in dict.fromkeys(was_allow + list(allow)) if n not in names_]
    return names_, allowed, None


def read_let(path: Path) -> tuple[dict, str | None]:
    """The admin's exceptions to local first: {name: why}, each with its reason."""
    try:
        let = json.loads(path.read_text(encoding="utf-8"))["let"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        return {}, f"could not read {path} as exceptions: {type(e).__name__}"
    if not isinstance(let, dict) or not all(
        isinstance(v, str) and v.strip() for v in let.values()
    ):
        return {}, f"every add-on let through in {path} needs its reason"
    return let, None


def model_of(card: Path) -> tuple[dict, str | None]:
    """A model the policy pins, from its weights card: {sha256, bytes, name}.
    A model with no weights file to hash (a hosted one) can't be pinned."""
    try:
        m = MODEL.search(card.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as e:
        return {}, f"could not read {card}: {type(e).__name__}"
    if not m:
        return {}, f"{card} is not a model card (no willow-model header)"
    head = dict(line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line)
    sha, size = head.get("sha256", ""), head.get("bytes", "")
    if not share.is_hex(sha, 64) or not size.isdigit():
        return {}, (f"{card} names no weights file by sha256 and bytes; only a "
                    "model on this machine, by its bytes, is pinned")  # fmt: skip
    name = head.get("name") or head.get("file") or sha[:12]
    return {"sha256": sha, "bytes": int(size), "name": name}, None


def do_policy(o: dict) -> int:
    to = Path(o["--to"])
    if to.exists() or not to.parent.is_dir():
        return refuse(f"{to} must be new, in a folder that exists")
    seed, why = registry.signer(Path(o["--id"]))
    if why:
        return refuse(why)
    cards = catalog()
    base, offered, why = read_base(Path(o.get("--base") or BASE))
    if why:
        return refuse(why)
    req = list(dict.fromkeys(base + names(o.get("--require", ""))))
    allow = list(dict.fromkeys(offered + names(o.get("--allow", ""))))
    allow = [n for n in allow if n not in req or n not in offered]
    let, why = read_let(Path(o["--let"])) if o.get("--let") else ({}, None)
    if why:
        return refuse(why)
    for n in let:
        if n not in allow:
            return refuse(f"{n} is let through but not allowed; only an add-on a "
                          "person may add can be, never one in the base")  # fmt: skip
    both = sorted(set(req) & set(allow))
    if both:
        return refuse(
            f"{both[0]} is in the base and allowed both; it is one or the other"
        )
    for n in req + allow:
        if n not in cards:
            return refuse(f"no add-on {n} in Willow {commit()[:12]}")
        if pin(cards, n) is None:
            return refuse(f"{n} uses an add-on that isn't in Willow {commit()[:12]}")
        # what it does when run is its own card's to say (Willow's guard holds
        # its tests to it), not what it loads: local-model loads
        # openai-compatible's code and refuses a URL off this machine
        if cards[n].leaves and n not in let:
            return refuse(f"{n} leaves this machine ({cards[n].network}); local "
                          "first takes only none or loopback, unless --let says why")  # fmt: skip
        if cards[n].hands and n not in let:
            return refuse(f"{n} hands your files' words to an assistant ({cards[n].hands}); "
                          "local first takes none, unless --let says why")  # fmt: skip
    for n in let:
        if not (cards[n].leaves or cards[n].hands):
            return refuse(f"{n} stays on this machine; it needs no --let")
    for n in req:
        if cards[n].needs:
            return refuse(f"{n} needs {cards[n].needs}; the base needs nothing "
                          "installed beyond Python, so allow it instead")  # fmt: skip
        if cards[n].online:
            return refuse(f"{n} needs something listening ({cards[n].network}); "
                          "the base needs nothing running, so allow it instead")  # fmt: skip
    models = {}
    for card in names(o.get("--models", "")):
        m, why = model_of(Path(card))
        if why:
            return refuse(why)
        models[m.pop("sha256")] = m
    pol = {"policy": 1, "org": o["--org"], "willow": commit(),
           "required": {n: pin(cards, n) for n in req},
           "allowed": {n: pin(cards, n) for n in allow}, "models": models,
           "let": let, "by": ed25519.public(seed).hex(), "ts": o.get("--now") or registry.now()}  # fmt: skip
    pol["sig"] = ed25519.sign(seed, policy_part(pol)).hex()
    to.write_text(json.dumps(pol, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {o['--org']}'s policy to {to}: {len(req)} in the base "
          f"({len(base)} from {Path(o.get('--base') or BASE).name}), "
          f"{len(allow)} a person may add, {len(models)} model"
          f"{'' if len(models) == 1 else 's'}, at Willow {commit()[:12]}")  # fmt: skip
    return ALIVE


def read_policy(path: Path, registrar: str) -> tuple[dict | None, str | None]:
    """(the policy, why not): it must be signed by the registrar, for the
    Willow this install runs."""
    if not registry.is_key(registrar):
        return None, "--registrar is a public key, 64 hex"
    try:
        pol = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return None, f"could not read {path} as a policy: {type(e).__name__}"
    if not isinstance(pol, dict) or pol.keys() != POLICY or pol["policy"] != 1:
        return None, f"{path} is not a policy"
    if pol["by"] != registrar:
        return (
            None,
            f"the policy is by {share.short(str(pol['by']))}, not the registrar",
        )
    if not share.is_hex(pol["sig"], 128) or not ed25519.check(
        bytes.fromhex(registrar), policy_part(pol), bytes.fromhex(pol["sig"])
    ):
        return None, "the policy isn't signed by the registrar"
    if pol["willow"] != commit():
        return None, (f"the policy is for Willow {pol['willow'][:12]}; this install "
                      f"runs {commit()[:12]}")  # fmt: skip
    return pol, None


# ── the person's record ──────────────────────────────────────────────────────
def question(name: str) -> str:
    return f"add add-on {name}"


def addition(prop: dict, key: str | None) -> dict | None:
    """What a proposal adds, {add, files, policy}, or None when it is no
    addition: its path, its data and the question it was made under must all
    name the same add-on."""
    if not str(prop.get("path", "")).startswith(PATH):
        return None
    try:
        data = json.loads(prop["data"])
        name, files = data["add"], data["files"]
    except (ValueError, KeyError, TypeError):
        return None
    if not isinstance(name, str) or not isinstance(files, dict):
        return None
    if prop["path"] != f"{PATH}{name}.json" or key != kernel.bite_key(question(name)):
        return None
    return {"add": name, "files": files, "policy": data.get("policy", "")}


def rows_of(box: Path) -> tuple[list[dict], str | None]:
    rows, breaks = kernel.read(box / "record.jsonl")
    if breaks:
        return [], "the record doesn't verify: " + "; ".join(breaks)
    if not rows:
        return [], f"{box} is not a box"
    return rows, None


def added(box: Path, rows: list[dict]) -> dict[str, dict]:
    """Each add-on the person sealed, by name, the latest seal deciding:
    {row, subject, files}."""
    out: dict[str, dict] = {}
    held = sorted(kernel.sealed(box, rows).items(), key=lambda x: x[1]["n"])
    for subj, row in held:
        prop, key, why = kernel.standing(box, rows, subj, row)
        a = addition(prop, key) if why is None else None
        if a is not None:
            out[a["add"]] = {"row": row["n"], "subject": subj, "files": a["files"]}
    return out


def waiting(box: Path, rows: list[dict]) -> dict[str, str]:
    """Each addition waiting on the person's seal: name -> subject."""
    out = {}
    for subj in kernel.waiting(box, rows):
        try:
            prop = json.loads((box / "proposals" / f"{subj[9:]}.json").read_text())
        except (OSError, ValueError):
            continue
        a = addition(prop, prop.get("bite_key")) if kernel.subject_of(prop) == subj else None  # fmt: skip
        if a is not None:
            out.setdefault(a["add"], subj)
    return out


def holds(cards: dict[str, Card], name: str, pinned: dict[str, str]) -> bool:
    return pin(cards, name) == pinned


# ── what the install is made of ──────────────────────────────────────────────
def state(box: Path, pol: dict) -> tuple[dict, str | None]:
    rows, why = rows_of(box)
    if why:
        return {}, why
    cards = catalog()
    have, wait = added(box, rows), waiting(box, rows)
    out = {"org": pol["org"], "willow": pol["willow"], "base": [], "added": [],
           "waiting": [], "may_add": []}  # fmt: skip
    for n, files in sorted(pol["required"].items()):
        out["base"].append({"name": n, "holds": holds(cards, n, files),
                            "line": cards[n].line if n in cards else ""})  # fmt: skip
    for n, a in sorted(have.items()):
        out["added"].append({"name": n, "row": a["row"], "allowed": n in pol["allowed"],
                             "let": pol["let"].get(n, ""),
                             "holds": holds(cards, n, a["files"]),
                             "line": cards[n].line if n in cards else ""})  # fmt: skip
    for n, subj in sorted(wait.items()):
        if n not in have:
            out["waiting"].append({"name": n, "subject": subj})
    for n in sorted(pol["allowed"]):
        if n not in have and n not in wait and n in cards:
            c = cards[n]
            out["may_add"].append({"name": n, "role": c.role, "line": c.line,
                                   "let": pol["let"].get(n, ""),
                                   "needs": c.needs})  # fmt: skip
    return out, None


def loaded(o: dict) -> tuple[dict | None, int | None]:
    pol, why = read_policy(Path(o["--policy"]), o["--registrar"])
    if why:
        print(f"the policy doesn't check: {why}")
        return None, ESCALATE
    return pol, None


def do_list(o: dict) -> int:
    pol, code = loaded(o)
    if code is not None:
        return code
    st, why = state(Path(o["--box"]), pol)
    if why:
        return refuse(why)
    if "--json" in o:
        print(json.dumps(st, indent=1))
    else:
        print(f"{st['org']}'s install, Willow {st['willow'][:12]}")
        print("## the base")
        for b in st["base"]:
            print(f"  {b['name']:16} {'' if b['holds'] else 'CHANGED since the policy pinned it; '}{b['line']}")  # fmt: skip
        print("## added by you")
        for a in st["added"] or [{"name": "(nothing yet)"}]:
            if "row" not in a:
                print(f"  {a['name']}")
                continue
            note = "" if a["holds"] else "CHANGED since you sealed it; "
            note += "" if a["allowed"] else "no longer allowed by the policy; "
            print(f"  {a['name']:16} row {a['row']}: {note}{a['line']}")
            if a["let"]:
                print(f"  {'':16} not local; let through by {st['org']}: {a['let']}")
        if st["waiting"]:
            print("## waiting on your seal")
            for w in st["waiting"]:
                print(f"  {w['name']:16} python kernel.py seal --box {o['--box']} {w['subject']}")  # fmt: skip
        print("## you may add")
        for m in st["may_add"] or [{"name": "(nothing more)", "role": "", "line": ""}]:
            needs = f" (needs {m['needs']})" if m.get("needs") else ""
            print(f"  {m['name']:16} {m['role']:6} {m['line']}{needs}")
            if m.get("let"):
                print(f"  {'':16} not local; let through by {st['org']}: {m['let']}")
    bad = (
        st["waiting"]
        or not all(b["holds"] for b in st["base"])
        or not all(a["holds"] and a["allowed"] for a in st["added"])
    )
    return ESCALATE if bad else ALIVE


def do_add(name: str, o: dict) -> int:
    pol, code = loaded(o)
    if code is not None:
        return code
    box = Path(o["--box"])
    rows, why = rows_of(box)
    if why:
        return refuse(why)
    if name in pol["required"]:
        return refuse(f"{name} is in the base already")
    if name not in pol["allowed"]:
        return refuse(f"{name} isn't one the policy allows; ask whoever made it")
    if name in added(box, rows):
        return refuse(f"{name} is added already")
    if name in waiting(box, rows):
        return refuse(f"{name} waits on your seal already")
    cards = catalog()
    card, files = cards.get(name), pin(cards, name)
    if card is None or files != pol["allowed"][name]:
        return refuse(f"{name}'s files aren't the ones the policy pinned")
    ts = o.get("--now") or registry.now()
    with contextlib.redirect_stdout(io.StringIO()):  # the bite's answer isn't ours
        code = kernel.bite(box, question(name), ts)
    if code == kernel.REFUSED:
        return refuse("the kernel refused the question")
    data = {"add": name, "files": files, "policy": policy_id(pol),
            "willow": pol["willow"]}  # fmt: skip
    why = pol["let"].get(name)
    claim = f"add {name}: {card.line}"
    if why:  # the person seals knowing it isn't local, and the admin's reason
        claim += (f" Not local ({card.hands or card.network}); "
                  f"{pol['org']} let it through: {why}")  # fmt: skip
    prop = {"path": f"{PATH}{name}.json", "data": kernel.canon(data), "cites": [],
            "claim": claim}  # fmt: skip
    with contextlib.redirect_stdout(io.StringIO()):
        kernel.propose(box, [kernel.canon(prop)], ts)
    subj = kernel.subject_of(prop)
    if name not in waiting(box, kernel.read(box / "record.jsonl")[0]):
        return refuse(f"the kernel didn't take the proposal for {name}")
    print(f"{name} waits on your seal: {claim[len('add ' + name + ': '):]}\n"
          f"    python kernel.py seal --box {box} {subj}")  # fmt: skip
    return ESCALATE


def holding(box: Path, pol: dict) -> tuple[dict[str, Card], str | None]:
    """What the install is made of and still holds: the base, and each
    addition the person sealed that the policy still allows, whose files
    are still the pinned ones. {name: card}."""
    rows, why = rows_of(box)
    if why:
        return {}, why
    cards = catalog()
    have = {n: a["files"] for n, a in added(box, rows).items() if n in pol["allowed"]}
    return {
        n: cards[n]
        for n, files in sorted({**pol["required"], **have}.items())
        if holds(cards, n, files)
    }, None


def command(card: Card) -> tuple[Path, bool, bool] | None:
    """How a card says it is run: (its script inside Willow, whether the
    command starts with a verb, whether it takes --box), from the first
    `python adapters/.../NAME/x.py` line on its card; None when it shows none."""
    text = (card.folder / "README.md").read_text(encoding="utf-8")
    m = re.search(
        rf"python3? (adapters/{card.kind}/{re.escape(card.name)}/\S+\.py)"
        r"((?:[ \t]|\\\n)[^\n]*)",
        text,
    )
    if not m:
        return None
    rest = m.group(2).replace("\\\n", " ").split()
    return (
        WILLOW / m.group(1),
        bool(rest) and not rest[0].startswith("-"),
        "--box" in rest,
    )


def readers(held: dict[str, Card]) -> dict[str, Path]:
    """Each reader held that its card says how to run: {name: script}."""
    return {
        n: WILLOW / c.mirror for n, c in held.items() if c.role == "reads" and c.mirror
    }


def do_readers(o: dict) -> int:
    pol, code = loaded(o)
    if code is not None:
        return code
    held, why = holding(Path(o["--box"]), pol)
    if why:
        return refuse(why)
    for n, script in readers(held).items():
        print(f"{n}\t{script}")
    return ALIVE


def do_catalog(o: dict) -> int:
    for c in catalog().values():
        if o.get("--role") in (None, c.role):
            net = (
                ""
                if not c.online
                else f"  [{'leaves: ' if c.leaves else ''}{c.network}]"
            )
            run = "" if c.role != "reads" or c.mirror else "  [no mirror line]"
            print(f"{c.name:20} {c.role:6} {c.line}{net}{run}")
    return ALIVE


FLAGS = {
    "policy": ({"--to", "--id", "--org"},
               {"--allow", "--require", "--base", "--models", "--let", "--now"}),
    "catalog": (set(), {"--role"}),
    "list": ({"--box", "--policy", "--registrar"}, {"--json"}),
    "add": ({"--box", "--policy", "--registrar"}, {"--now"}),
    "readers": ({"--box", "--policy", "--registrar"}, set()),
}  # fmt: skip
SWITCHES = {"--json"}


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in FLAGS:
        return refuse(
            "usage: addons.py policy|catalog|list|add|readers ... (see the docstring)"
        )
    verb, rest = argv[0], argv[1:]
    name = None
    if verb == "add":
        if not rest or rest[0].startswith("--"):
            return refuse("add needs the add-on's name first")
        name, rest = rest[0], rest[1:]
    need, may = FLAGS[verb]
    opts, i = {}, 0
    while i < len(rest):
        flag = rest[i]
        if flag not in need | may:
            return refuse(f"{verb} takes no {flag}")
        if flag in SWITCHES:
            opts[flag], i = True, i + 1
            continue
        if i + 1 >= len(rest):
            return refuse(f"{flag} needs a value")
        opts[flag], i = rest[i + 1], i + 2
    missing = sorted(need - opts.keys())
    if missing:
        return refuse(f"{verb} needs {missing[0]}")
    off = willow_pin.problems(WILLOW)
    if off:
        return refuse(
            f"Willow isn't the pinned one ({off[0]}); python willow_pin.py check"
        )
    if verb == "add":
        return do_add(name, opts)
    return {"policy": do_policy, "catalog": do_catalog, "list": do_list,
            "readers": do_readers}[verb](opts)  # fmt: skip


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
