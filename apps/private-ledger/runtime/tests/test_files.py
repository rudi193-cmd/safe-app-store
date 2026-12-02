"""FILES.md names every file in the repo, and nothing that isn't there."""

from __future__ import annotations

import re
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SKIP = {"__pycache__", ".pytest_cache", ".ruff_cache", ".venv", ".git"}


def on_disk() -> set[str]:
    out = set()
    for p in HERE.rglob("*"):
        rel = p.relative_to(HERE)
        if not p.is_file() or SKIP & set(rel.parts):
            continue
        hidden = [x for x in rel.parts if x.startswith(".")]
        if hidden and hidden != [".github"] and str(rel) != ".gitignore":
            continue
        out.add(rel.as_posix())
    return out


def listed() -> set[str]:
    text = (HERE / "FILES.md").read_text(encoding="utf-8")
    (block,) = re.findall(r"```\n(.*?)```", text, re.S)
    return {ln.split()[0] for ln in block.splitlines() if ln.strip()}


def test_files_md_is_the_folder():
    disk, said = on_disk(), listed()
    assert not disk - said, f"not in FILES.md: {sorted(disk - said)}"
    assert not said - disk, f"in FILES.md, not on disk: {sorted(said - disk)}"
