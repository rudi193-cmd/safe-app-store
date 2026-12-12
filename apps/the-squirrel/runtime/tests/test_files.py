"""FILES.md names every file here, and nothing that isn't."""

from __future__ import annotations

import re
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]


def test_files_md_is_the_folder():
    disk = {p.relative_to(HERE).as_posix() for p in HERE.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts
            and not any(x.startswith(".") for x in p.relative_to(HERE).parts)}  # fmt: skip
    (block,) = re.findall(r"```\n(.*?)```", (HERE / "FILES.md").read_text(), re.S)
    said = {ln.split()[0] for ln in block.splitlines() if ln.strip()}
    assert disk == said, (sorted(disk - said), sorted(said - disk))
