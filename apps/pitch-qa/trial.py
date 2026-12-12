"""The 2026-12-06 trial, run again: Willow's existing add-ons on the Franklin
test data. Builds nothing and changes nothing here. Its boxes and keys are
throwaway ones in a temporary folder, never a person's.

    WILLOW=/path/to/Willow python trial.py
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PITCH = HERE / "testdata" / "franklin" / "FRANKLIN_POC.md"
SOURCES = HERE / "testdata" / "synthetic-sources"
CLAIMS = (
    "Franklin died April 17, 1790",
    "Manasseh Cutler's journal (July 13, 1787) provides eyewitness description",
    "Lacépède documented Louis XVI's dicephalic Bothrops lanceolatus in 1789",
    "Franklin showed a two-headed snake in a glass jar",
)


def run(*argv: object) -> str:
    """An add-on's report. Exit 42 is Willow's "found nothing", not an error."""
    got = subprocess.run(
        [sys.executable, *map(str, argv)], capture_output=True, text=True, check=False
    )
    if got.returncode not in (0, 42):
        raise SystemExit(f"{argv[0]}: {got.stderr.strip()}")
    return got.stdout.rstrip()


def section(text: str, start: str, stop: str | None) -> str:
    """The lines from the heading `start` up to the heading `stop`."""
    body = text.split(start, 1)[1]
    return start + (body.split(stop, 1)[0] if stop else body)


def main() -> int:
    if not os.environ.get("WILLOW"):
        print("set WILLOW to a Willow checkout", file=sys.stderr)
        return 2
    willow = Path(os.environ["WILLOW"])
    kernel, addons = willow / "kernel.py", willow / "adapters" / "stdlib"
    text = PITCH.read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)

        def box(name: str, files: dict[str, str]) -> Path:
            pile = t / f"{name}-pile"
            pile.mkdir()
            for fname, body in files.items():
                (pile / fname).write_text(body, encoding="utf-8")
            run(
                kernel,
                "init",
                "--box",
                t / name,
                "--pile",
                pile,
                "--key",
                t / f"{name}.key",
            )
            return t / name

        logline = re.search(r"^\*\*Logline:\*\* (.*)$", text, re.MULTILINE)[1]
        print("== check 1: logline words (the ready rule is 50 or fewer)")
        print(len(logline.split()))

        pbox = box("pitch", {PITCH.name: text})
        print("\n== check 6: contradictions, over the pitch itself")
        print(run(addons / "contradictions" / "contradictions.py", "--box", pbox))
        print("\n== check 4: quotes in the pitch")
        print(
            run(
                addons / "quotes" / "quotes.py",
                "--box",
                pbox,
                "--in",
                t / "pitch-pile" / PITCH.name,
            )
        )

        # the made-up sources only, never their README
        sbox = box(
            "sources",
            {p.name: p.read_text(encoding="utf-8") for p in SOURCES.glob("*.txt")},
        )
        print("\n== check 3: claim-check against the synthetic sources")
        for claim in CLAIMS:
            print(f">>> {claim}")
            print(run(addons / "claim-check" / "claim_check.py", "--box", sbox, claim))

        print("\n== check 5: pair-drift, the summary against the rest")
        rbox = box(
            "pair",
            {
                "README.md": section(text, "## Pitch summary", "## The American trail"),
                "DRAFT.md": section(text, "## The American trail", None),
            },
        )
        print(run(addons / "pair-drift" / "pair_drift.py", "--box", rbox))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
