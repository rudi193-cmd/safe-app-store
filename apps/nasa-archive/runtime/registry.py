"""registry.py: who a share key belongs to, as a registrar says. Python 3.9+.

    python registry.py open   --to REG --id IDFILE --org NAME [--now TS]
    python registry.py add    --reg REG --id IDFILE --name NAME --key KEY [--replace] [--why TEXT] [--now TS]
    python registry.py revoke --reg REG --id IDFILE --name NAME --why TEXT [--now TS]
    python registry.py check  --reg REG --registrar KEY
    python registry.py list   --reg REG --registrar KEY
    python registry.py who    --reg REG --registrar KEY --package FILE

Willow's `share` proves which key signed each layer of a package, and says
how often that key's packages held on your own chain. It can't say whose the
key is: "a key is first met somewhere". In an organisation someone already
vouches for who people are. This is that someone's list, kept so a reader
can check it without trusting the file: a registry.

**A registry** is a file of rows, one JSON object a line, each linked to the
one before by its SHA-256 and signed by the registrar's own `share` identity
(an IDFILE from `share.py id`; never anyone's seal key). The first row opens
it and names the registrar's key. After it:

- `add` binds a name to a key. A name already bound is never moved to
  another key without `--replace` (willow-gate's rule: a quiet swap is how
  an attacker installs their own), and the old key is then *replaced*, from
  that row on. A key bound to one name can't be bound to a second.
- `revoke` ends a name's key from that row on, with the reason: someone
  left, or a key was seen.

**The reader's one trust** is the registrar's key, met once (handed over
with a laptop, read off a card): `--registrar KEY`. `check` holds every row
to it: each signed by it, each linked to the last, and each obeying the two
rules above when the rows are read again in order. A file someone else
wrote, or one changed after, fails there.

**`who`** reads a package (it must hold, by `share`'s own check: a broken
one's keys prove nothing) and says, for each layer, outside in, who signed
it, as the registry says:

    layer 0  Walt, the key registered at row 3
    layer 1  Ines, by her signed rotation from the key registered at row 2
    layer 2  not registered: 4d5d8190b177… is no one this registry names

A key is the registry's when it, or a key its signed rotations (carried in
the layer, checked by `share`) lead from, is bound there. A revoked or
replaced key is said with its row and reason, and beside it the time the
layer says it was signed, which is the sender's own clock and nothing more.

Exit codes, the kernel's: 0 done, or every layer is someone registered and
standing; 42 a layer is not registered, revoked or replaced, or the
registry doesn't check; 2 refused.

**Never:** reads a seal key or a box; signs anything but the registry's
rows; goes online; writes anything but REG (made new by `open`, added to by
`add` and `revoke`).
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import willow_pin  # noqa: E402

WILLOW = willow_pin.default_root()
sys.path.insert(0, str(WILLOW / "adapters" / "stdlib" / "share"))
import share  # noqa: E402  (it imports Willow's kernel and ed25519 itself)

ed25519 = share.ed25519
kernel = share.kernel

ALIVE, ESCALATE, REFUSED = 0, 42, 2
MARK = b"osier-registry/1\x1f"  # what a row's signature is over
KINDS = {"open", "add", "revoke"}
ROW = {"n", "kind", "org", "name", "key", "why", "replace", "ts", "prev", "by", "sig"}
FLAGS = {
    "open": ({"--to", "--id", "--org"}, {"--now"}),
    "add": ({"--reg", "--id", "--name", "--key"}, {"--replace", "--why", "--now"}),
    "revoke": ({"--reg", "--id", "--name", "--why"}, {"--now"}),
    "check": ({"--reg", "--registrar"}, set()),
    "list": ({"--reg", "--registrar"}, set()),
    "who": ({"--reg", "--registrar", "--package"}, set()),
}  # fmt: skip
SWITCHES = {"--replace"}


def refuse(why: str) -> int:
    print(f"refused: {why}", file=sys.stderr)
    return REFUSED


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def is_key(s: object) -> bool:
    return share.is_hex(s, 64)


def line_hash(row: dict) -> str:
    return hashlib.sha256(kernel.canon(row).encode()).hexdigest()


def signed_part(row: dict) -> bytes:
    return MARK + kernel.canon({k: v for k, v in row.items() if k != "sig"}).encode()


# ── reading ──────────────────────────────────────────────────────────────────
def read(reg: Path) -> tuple[list[dict], str | None]:
    try:
        text = reg.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        return [], f"could not read {reg}: {type(e).__name__}"
    rows = []
    for i, line in enumerate(text.splitlines()):
        try:
            row = json.loads(line)
        except ValueError:
            return [], f"line {i + 1} of {reg} is not a row"
        rows.append(row)
    if not rows:
        return [], f"{reg} has no rows"
    return rows, None


class State:
    """The registry read again in order: who each name is bound to, and what
    became of every key it ever named."""

    def __init__(self):
        self.org = ""
        self.registrar = ""
        self.live: dict[str, tuple[str, int]] = {}  # name -> (key, row)
        self.keys: dict[str, dict] = {}  # key -> {name, row, ended, how, why}

    def apply(self, row: dict) -> str | None:
        """Why this row breaks the rules, read after the rows before it."""
        n, kind, name, key = row["n"], row["kind"], row["name"], row["key"]
        if kind == "open":
            if n != 0:
                return f"row {n}: only the first row opens"
            self.org, self.registrar = row["org"], row["by"]
            return None
        if n == 0:
            return "row 0 must open the registry"
        if kind == "add":
            if not name or not is_key(key):
                return f"row {n}: an add names a person and a key"
            if key in self.keys:
                return f"row {n}: {share.short(key)} was named at row {self.keys[key]['row']}"
            if name in self.live:
                if not row["replace"]:
                    return (
                        f"row {n}: {name} is bound already, and it doesn't say replace"
                    )
                old, _ = self.live[name]
                self.keys[old].update(ended=n, how="replaced", why=row["why"])
            elif row["replace"]:
                return f"row {n}: replace, but {name} is bound to nothing"
            self.live[name] = (key, n)
            self.keys[key] = {
                "name": name,
                "row": n,
                "ended": None,
                "how": "",
                "why": "",
            }
            return None
        if kind == "revoke":
            if name not in self.live:
                return f"row {n}: revokes {name}, who is bound to nothing"
            if not row["why"]:
                return f"row {n}: a revoke says why"
            old, _ = self.live.pop(name)
            self.keys[old].update(ended=n, how="revoked", why=row["why"])
            return None
        return f"row {n}: no kind {kind!r}"


def problems(rows: list[dict], registrar: str) -> tuple[State, list[str]]:
    """(the state, why the registry doesn't hold under REGISTRAR's key)."""
    state, out, prev = State(), [], ""
    for i, row in enumerate(rows):
        if (
            not isinstance(row, dict)
            or row.keys() != ROW
            or row.get("kind") not in KINDS
        ):
            return state, out + [f"row {i} is not a registry row"]
        if row["n"] != i:
            out.append(f"row {i} says it is row {row['n']}")
        if row["prev"] != prev:
            out.append(f"row {i} doesn't follow the row before it")
        if row["by"] != registrar:
            out.append(
                f"row {i} is by {share.short(str(row['by']))}, not the registrar"
            )
        elif not share.is_hex(row["sig"], 128) or not ed25519.check(
            bytes.fromhex(registrar), signed_part(row), bytes.fromhex(row["sig"])
        ):
            out.append(f"row {i} isn't signed by the registrar")
        broke = state.apply(row)
        if broke:
            out.append(broke)
        prev = line_hash(row)
    return state, out


# ── writing ──────────────────────────────────────────────────────────────────
def signer(idfile: Path) -> tuple[bytes | None, str | None]:
    seed, why = share.read_id(idfile, None)
    return seed, why


def append(reg: Path, seed: bytes, rows: list[dict], **fields) -> dict:
    row = {"n": len(rows), "org": "", "name": "", "key": "", "why": "",
           "replace": False, "prev": line_hash(rows[-1]) if rows else "",
           "by": ed25519.public(seed).hex(), **fields}  # fmt: skip
    row["sig"] = ed25519.sign(seed, signed_part(row)).hex()
    with reg.open("a", encoding="utf-8") as f:
        f.write(kernel.canon(row) + "\n")
    return row


def mine(reg: Path, seed: bytes) -> tuple[list[dict], State | None, str | None]:
    """The rows, checked under the key that is about to write."""
    rows, why = read(reg)
    if why:
        return [], None, why
    state, bad = problems(rows, ed25519.public(seed).hex())
    if bad:
        return [], None, f"{reg} doesn't hold under this identity: {bad[0]}"
    return rows, state, None


def do_open(o: dict) -> int:
    to = Path(o["--to"])
    if to.exists() or not to.parent.is_dir():
        return refuse(f"{to} must be new, in a folder that exists")
    seed, why = signer(Path(o["--id"]))
    if why:
        return refuse(why)
    fd = os.open(str(to), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    os.close(fd)
    row = append(to, seed, [], kind="open", org=o["--org"], ts=o.get("--now") or now())
    print(f"opened {o['--org']}'s registry at {to}; registrar {row['by']}")
    return ALIVE


def do_add(o: dict) -> int:
    reg = Path(o["--reg"])
    seed, why = signer(Path(o["--id"]))
    if why:
        return refuse(why)
    rows, state, why = mine(reg, seed)
    if why:
        return refuse(why)
    trial = {"n": len(rows), "kind": "add", "name": o["--name"], "key": o["--key"],
             "why": o.get("--why", ""), "replace": "--replace" in o}  # fmt: skip
    broke = state.apply(trial)
    if broke:
        return refuse(broke)
    append(reg, seed, rows, kind="add", name=o["--name"], key=o["--key"],
           why=o.get("--why", ""), replace="--replace" in o, ts=o.get("--now") or now())  # fmt: skip
    print(f"row {len(rows)}: {o['--name']} is {o['--key']}")
    return ALIVE


def do_revoke(o: dict) -> int:
    reg = Path(o["--reg"])
    seed, why = signer(Path(o["--id"]))
    if why:
        return refuse(why)
    rows, state, why = mine(reg, seed)
    if why:
        return refuse(why)
    trial = {"n": len(rows), "kind": "revoke", "name": o["--name"], "key": "",
             "why": o["--why"], "replace": False}  # fmt: skip
    broke = state.apply(trial)
    if broke:
        return refuse(broke)
    append(reg, seed, rows, kind="revoke", name=o["--name"], why=o["--why"],
           ts=o.get("--now") or now())  # fmt: skip
    print(f"row {len(rows)}: {o['--name']} revoked: {o['--why']}")
    return ALIVE


# ── asking ───────────────────────────────────────────────────────────────────
def checked(o: dict) -> tuple[list[dict], State | None, int | None]:
    if not is_key(o["--registrar"]):
        return [], None, refuse("--registrar is a public key, 64 hex")
    rows, why = read(Path(o["--reg"]))
    if why:
        return [], None, refuse(why)
    state, bad = problems(rows, o["--registrar"])
    if bad:
        for b in bad:
            print(f"doesn't hold: {b}")
        return rows, None, ESCALATE
    return rows, state, None


def do_check(o: dict) -> int:
    rows, state, code = checked(o)
    if code is not None:
        return code
    print(
        f"holds: {state.org}'s registry, {len(rows)} rows, {len(state.live)} standing"
    )
    return ALIVE


def do_list(o: dict) -> int:
    rows, state, code = checked(o)
    if code is not None:
        return code
    for key, k in state.keys.items():
        said = (
            f"{k['how']} at row {k['ended']}: {k['why']}" if k["ended"] else "standing"
        )
        print(f"{k['name']:12} {share.short(key)}  row {k['row']}, {said}")
    return ALIVE


def named(state: State, layer: dict) -> tuple[str, bool]:
    """(who signed this layer, as the registry says; whether that stands)."""
    key = layer["from"]
    line = [t["old"] for t in layer["rotations"]] + [key]
    found = [(i, state.keys[k]) for i, k in enumerate(line) if k in state.keys]
    if not found:
        return (
            f"not registered: {share.short(key)} is no one this registry names",
            False,
        )
    names = {k["name"] for _, k in found}
    if len(names) > 1:
        return (f"two people: its rotations run through keys registered to "
                f"{' and '.join(sorted(names))}"), False  # fmt: skip
    i, k = found[-1]
    who = k["name"]
    if line[i] == key:
        said = f"{who}, the key registered at row {k['row']}"
    else:
        said = f"{who}, by a signed rotation from the key registered at row {k['row']}"
    if k["ended"] is not None:
        said += (f"; but {k['how']} at row {k['ended']} ({k['why']}); "
                 f"the layer says it was signed {layer['ts']}, by its sender's own clock")  # fmt: skip
        return said, False
    return said, True


def do_who(o: dict) -> int:
    _, state, code = checked(o)
    if code is not None:
        return code
    pkg, why = share.read_package(Path(o["--package"]))
    if why:
        return refuse(why)
    bad = share.problems(pkg)
    if bad:
        print(
            f"broken: {bad[0]}; a package that doesn't hold proves nothing of who sent it"
        )
        return ESCALATE
    good = True
    for i, layer in enumerate(share.layers(pkg)):
        said, stands = named(state, layer)
        good = good and stands
        print(f"layer {i}  {said}")
    return ALIVE if good else ESCALATE


# ── the command line ─────────────────────────────────────────────────────────
def parse(argv: list[str]) -> tuple[str, dict, str | None]:
    if not argv or argv[0] not in FLAGS:
        return (
            "",
            {},
            "usage: registry.py open|add|revoke|check|list|who ... (see the docstring)",
        )
    verb, rest, opts = argv[0], argv[1:], {}
    need, may = FLAGS[verb]
    i = 0
    while i < len(rest):
        flag = rest[i]
        if flag not in need | may:
            return verb, {}, f"{verb} takes no {flag}"
        if flag in SWITCHES:
            opts[flag] = True
            i += 1
            continue
        if i + 1 >= len(rest):
            return verb, {}, f"{flag} needs a value"
        opts[flag] = rest[i + 1]
        i += 2
    missing = sorted(need - opts.keys())
    if missing:
        return verb, {}, f"{verb} needs {missing[0]}"
    return verb, opts, None


def main(argv: list[str]) -> int:
    verb, opts, why = parse(argv)
    if why:
        return refuse(why)
    off = willow_pin.problems(WILLOW)
    if off:
        return refuse(
            f"Willow isn't the pinned one ({off[0]}); python willow_pin.py check"
        )
    return {"open": do_open, "add": do_add, "revoke": do_revoke, "check": do_check,
            "list": do_list, "who": do_who}[verb](opts)  # fmt: skip


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
