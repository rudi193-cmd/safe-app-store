"""scene.py: one organisation, its registrar, and a package checked against it.

    python scene.py --to DIR [--now TS]

DIR must not be there yet. Everyone here is made up. Each person has a box
of their own (their files, their record, their seal key) and a `share`
identity; the registrar has only an identity and the registry. Then:

1. The registrar opens Calder & Pike's registry and binds Ines, Walt and
   Aurelie to the keys they hand over.
2. Ines seals an answer from her own files and sends it to Walt. Walt asks
   the registry who signed it: Ines.
3. Mallory, who isn't with the firm, sends Walt a package too. It holds, by
   share's own check, and the registry says no one it names signed it.
4. The registrar is asked to bind "Walt" to Mallory's key. Without
   --replace it is refused: a name never moves quietly.
5. Walt's laptop is replaced: he rotates to a new key, signed by the old,
   and forwards Ines's answer to her colleague Aurelie. The registry still
   names him, by his signed rotation, without being told.
6. Ines leaves the firm. The registrar revokes her key. Her old package now
   says so, with the row, the reason and the time it says it was signed.
7. A copy of the registry is edited to bind Mallory as "Ines". Held to the
   registrar's key, it doesn't check.

It writes a transcript to standard output. Exit 0 when the scene plays as
told, 1 when a step went otherwise. Seals are the person's act; here they
are played through the kernel's own `seal`, as Willow's demos play them.
"""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import willow_pin  # noqa: E402

WILLOW = willow_pin.default_root()
KERNEL = WILLOW / "kernel.py"
SHARE = WILLOW / "adapters" / "stdlib" / "share" / "share.py"
REGISTRY = HERE / "registry.py"

#: what each person's folder holds, and the answer they seal from it
FILES = {
    "ines": ("johnson/calls.md", "# Calls\n\n2026-03-06: Della Johnson called to "
             "report the leak in the back bedroom ceiling.\n"),
    "walt": ("cases/open.md", "# Open cases\n\nJohnson, roof, Ines Calder.\n"),
    "aurelie": ("claims/open.md", "# Claims\n\nJohnson roof claim, waiting on "
                "the adjuster's report.\n"),
    "mallory": ("notes.md", "# Notes\n\nDella Johnson reported the leak in "
                "January, not March.\n"),
}  # fmt: skip
ANSWERS = {
    "ines": ("when did Della Johnson report the leak",
             "Della Johnson reported the leak on 2026-03-06.", "the call log"),
    "mallory": ("when did Della Johnson report the leak",
                "Della Johnson reported the leak in January.", "my notes"),
}  # fmt: skip


class Scene:
    def __init__(self, to: Path, now: datetime):
        self.to, self.now = to, now
        self.pub: dict[str, str] = {}
        self.wrong: list[str] = []

    def ts(self) -> str:
        self.now += timedelta(minutes=1)
        return self.now.strftime("%Y-%m-%dT%H:%M:%SZ")

    def run(self, *argv, want=(0,)) -> str:
        got = subprocess.run([sys.executable, *map(str, argv)], capture_output=True,
                             text=True, stdin=subprocess.DEVNULL)  # fmt: skip
        if got.returncode not in want:
            self.wrong.append(f"{Path(str(argv[0])).name} {argv[1]}: exit "
                              f"{got.returncode} {got.stderr.strip()}")  # fmt: skip
        return got.stdout + got.stderr

    def say(self, text: str = "") -> None:
        print(text)

    def expect(self, what: str, said: str, *wants: str) -> None:
        for w in wants:
            if w not in said:
                self.wrong.append(f"{what}: expected {w!r} in {said.strip()!r}")

    def box(self, who: str) -> Path:
        return self.to / who / "box"

    def idf(self, who: str) -> Path:
        return self.to / who / "id"

    def reg(self, verb: str, *argv, want=(0,)) -> str:
        return self.run(REGISTRY, verb, "--reg", self.to / "registry.jsonl", *argv,
                        want=want)  # fmt: skip

    def who(self, pkg: str, want=(0,), reg: Path | None = None) -> str:
        r = reg or self.to / "registry.jsonl"
        out = self.run(REGISTRY, "who", "--reg", r, "--registrar", self.pub["it"],
                       "--package", self.to / pkg, want=want)  # fmt: skip
        for line in out.strip().splitlines():
            self.say(f"    {line}")
        return out

    # ── the acts ─────────────────────────────────────────────────────────────
    def setup(self) -> None:
        self.to.mkdir()
        (self.to / "it").mkdir()
        self.pub["it"] = self.run(SHARE, "id", "--to", self.idf("it")).split()[0]
        for who, (rel, text) in FILES.items():
            pile = self.to / who / "files"
            (pile / rel).parent.mkdir(parents=True)
            (pile / rel).write_text(text)
            self.run(KERNEL, "init", "--box", self.box(who), "--pile", pile,
                     "--key", self.to / who / "key", "--now", self.ts())  # fmt: skip
            self.pub[who] = self.run(SHARE, "id", "--to", self.idf(who)).split()[0]
        self.say("Four people, each with a box and an identity; the IT desk with "
                 "an identity alone.")  # fmt: skip

    def seal(self, who: str) -> str:
        question, data, claim = ANSWERS[who]
        bite = json.loads(self.run(KERNEL, "bite", "--box", self.box(who), question,
                                   "--now", self.ts(), want=(0, 42)))  # fmt: skip
        cites = [s["id"] for s in bite.get("served", [])]
        if not cites:
            self.wrong.append(f"{who}'s question served nothing")
            return ""
        sug = self.to / who / "suggestion.jsonl"
        sug.write_text(json.dumps({"path": f"{who}/answer.md", "data": data,
                                   "cites": cites[:1], "claim": claim}) + "\n")  # fmt: skip
        out = self.run(KERNEL, "propose", "--box", self.box(who), "--file", sug,
                       "--now", self.ts(), want=(42,))  # fmt: skip
        sug.unlink()
        subj = out.split()[1] if out.startswith("pass") else ""
        self.run(KERNEL, "seal", "--box", self.box(who), subj, "--now", self.ts())
        return subj

    def share(self, verb: str, who: str, *argv, want=(0,)) -> str:
        return self.run(SHARE, verb, "--box", self.box(who), "--id", self.idf(who),
                        *argv, "--now", self.ts(), want=want)  # fmt: skip

    def play(self) -> None:
        self.setup()

        self.say("\n1. The registrar opens the registry and binds three people.")
        self.run(REGISTRY, "open", "--to", self.to / "registry.jsonl", "--id",
                 self.idf("it"), "--org", "Calder & Pike", "--now", self.ts())  # fmt: skip
        for who, name in (("ines", "Ines"), ("walt", "Walt"), ("aurelie", "Aurelie")):
            self.say("  " + self.reg("add", "--id", self.idf("it"), "--name", name,
                                     "--key", self.pub[who], "--now", self.ts()).strip())  # fmt: skip

        self.say("\n2. Ines seals an answer and sends it to Walt. Who signed it?")
        subj = self.seal("ines")
        self.share("send", "ines", "--answer", subj, "--for", self.pub["walt"],
                   "--to", self.to / "ines-to-walt.pkg", "--note", "The call date")  # fmt: skip
        self.share("receive", "walt", "--package", self.to / "ines-to-walt.pkg")
        said = self.who("ines-to-walt.pkg")
        self.expect(
            "Ines's package", said, "layer 0  Ines, the key registered at row 1"
        )

        self.say(
            "\n3. Mallory, from outside, sends Walt a package. It holds; who is it?"
        )
        subj = self.seal("mallory")
        self.share("send", "mallory", "--answer", subj, "--for", self.pub["walt"],
                   "--to", self.to / "mallory-to-walt.pkg", "--note", "Correction")  # fmt: skip
        said = self.who("mallory-to-walt.pkg", want=(42,))
        self.expect("Mallory's package", said, "not registered")

        self.say("\n4. The registrar is asked to bind 'Walt' to Mallory's key.")
        said = self.reg("add", "--id", self.idf("it"), "--name", "Walt", "--key",
                        self.pub["mallory"], "--now", self.ts(), want=(2,))  # fmt: skip
        self.say(f"    {said.strip()}")
        self.expect("a quiet swap", said, "doesn't say replace")

        self.say(
            "\n5. Walt's laptop is replaced: he rotates, then forwards to Aurelie."
        )
        out = self.share("rotate", "walt", "--to", self.to / "walt" / "id2")
        self.idf_new = self.to / "walt" / "id2"
        self.run(SHARE, "forward", "--box", self.box("walt"), "--id", self.idf_new,
                 "--package", self.to / "ines-to-walt.pkg", "--for", self.pub["aurelie"],
                 "--to", self.to / "walt-to-aurelie.pkg", "--note", "Reviewed",
                 "--now", self.ts())  # fmt: skip
        said = self.who("walt-to-aurelie.pkg")
        self.expect("Walt's forward", said,
                    "layer 0  Walt, by a signed rotation from the key registered at row 2",
                    "layer 1  Ines, the key registered at row 1")  # fmt: skip
        if not out:
            self.wrong.append("Walt's rotation said nothing")

        self.say("\n6. Ines leaves the firm; the registrar revokes her key.")
        self.say("  " + self.reg("revoke", "--id", self.idf("it"), "--name", "Ines",
                                 "--why", "left the firm", "--now", self.ts()).strip())  # fmt: skip
        said = self.who("ines-to-walt.pkg", want=(42,))
        self.expect("Ines's package after", said, "revoked at row 4 (left the firm)",
                    "by its sender's own clock")  # fmt: skip

        self.say("\n7. A copy of the registry is edited to bind Mallory as Ines.")
        rows = (self.to / "registry.jsonl").read_text().splitlines()
        row = json.loads(rows[1])
        row["key"] = self.pub["mallory"]
        forged = self.to / "registry-edited.jsonl"
        forged.write_text("\n".join([rows[0], json.dumps(row), *rows[2:]]) + "\n")
        said = self.run(REGISTRY, "check", "--reg", forged, "--registrar",
                        self.pub["it"], want=(42,))  # fmt: skip
        for line in said.strip().splitlines():
            self.say(f"    {line}")
        self.expect("the edited copy", said, "row 1 isn't signed by the registrar")
        said = self.run(REGISTRY, "check", "--reg", self.to / "registry.jsonl",
                        "--registrar", self.pub["it"])  # fmt: skip
        self.say(f"    the real one: {said.strip()}")
        self.expect("the real registry", said, "holds:")

        for who in FILES:
            self.run(KERNEL, "verify", "--box", self.box(who))


def main(argv: list[str]) -> int:
    if (
        len(argv) not in (2, 4)
        or argv[0] != "--to"
        or (len(argv) == 4 and argv[2] != "--now")
    ):
        print("usage: scene.py --to DIR [--now TS]", file=sys.stderr)
        return 2
    to = Path(argv[1])
    if to.exists():
        print(f"refused: {to} is there already", file=sys.stderr)
        return 2
    start = argv[3] if len(argv) == 4 else "2026-03-12T09:00:00Z"
    now = datetime.strptime(start, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    scene = Scene(to, now)
    scene.play()
    if scene.wrong:
        print("\nWent otherwise:")
        for w in scene.wrong:
            print(f"  {w}")
        return 1
    print("\nThe scene played as told; every box verifies.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
