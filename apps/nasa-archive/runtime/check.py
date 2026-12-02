"""check.py: the check a change is held to, on this machine. Python 3.9+.

    python check.py [--python PY ...]

It asks three things, and says pass or fail for each:

    Willow      the Willow WILLOW names has the commit willow.pin.json pins,
                every pinned file as hashed (python willow_pin.py check)
    lint        ruff check, and ruff format --check
    tests       the tests, once under each Python named (--python, as often
                as wanted; with none, the Python running this)

`python willow_pin.py follow` runs it on a new pin before committing that
pin. CI runs the same three steps (.github/workflows/tests.yml).

Exit codes: 0 every check passed; 1 one failed; 2 a bad command line.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def step(name: str, argv: list[str]) -> bool:
    got = subprocess.run(argv, cwd=HERE, capture_output=True, text=True)
    ok = got.returncode == 0
    print(f"{name:7} {'pass' if ok else 'FAIL'}")
    if not ok:
        print((got.stdout + got.stderr).rstrip()[-4000:])
    return ok


def main(argv: list[str]) -> int:
    pythons, i = [], 0
    while i < len(argv):
        if argv[i] != "--python" or i + 1 >= len(argv):
            print(__doc__.strip().splitlines()[2].strip(), file=sys.stderr)
            return 2
        pythons.append(argv[i + 1])
        i += 2
    ok = step("Willow", [sys.executable, "willow_pin.py", "check"])
    ok &= step("lint", [sys.executable, "-m", "ruff", "check", "."])
    ok &= step("format", [sys.executable, "-m", "ruff", "format", "--check", "."])
    for py in pythons or [sys.executable]:
        ok &= step("tests", [py, "-m", "pytest", "-q", "tests"])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
