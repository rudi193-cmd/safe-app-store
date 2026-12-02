"""The registry's rules, each held by a run of its command line, and the
scene played whole."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import registry  # noqa: E402

SHARE = registry.WILLOW / "adapters" / "stdlib" / "share" / "share.py"
TS = "2026-03-12T09:00:00Z"


def run(*argv) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *map(str, argv)], capture_output=True,
                          text=True, stdin=subprocess.DEVNULL)  # fmt: skip


def ident(path: Path) -> str:
    return run(SHARE, "id", "--to", path).stdout.split()[0]


def opened(tmp: Path) -> tuple[Path, Path, str]:
    idf, reg = tmp / "it", tmp / "reg.jsonl"
    key = ident(idf)
    assert run(HERE / "registry.py", "open", "--to", reg, "--id", idf,
               "--org", "Test", "--now", TS).returncode == 0  # fmt: skip
    return reg, idf, key


def add(reg, idf, name, key, *more) -> subprocess.CompletedProcess:
    return run(HERE / "registry.py", "add", "--reg", reg, "--id", idf, "--name", name,
               "--key", key, "--now", TS, *more)  # fmt: skip


def check(reg, key) -> subprocess.CompletedProcess:
    return run(HERE / "registry.py", "check", "--reg", reg, "--registrar", key)


def test_a_name_never_moves_without_replace(tmp_path):
    reg, idf, key = opened(tmp_path)
    a, b = ident(tmp_path / "a"), ident(tmp_path / "b")
    assert add(reg, idf, "Ana", a).returncode == 0
    got = add(reg, idf, "Ana", b)
    assert got.returncode == 2 and "doesn't say replace" in got.stderr
    assert add(reg, idf, "Ana", b, "--replace", "--why", "new laptop").returncode == 0
    listed = run(HERE / "registry.py", "list", "--reg", reg, "--registrar", key).stdout
    assert "replaced at row 2: new laptop" in listed and "standing" in listed


def test_a_key_is_one_persons(tmp_path):
    reg, idf, _ = opened(tmp_path)
    a = ident(tmp_path / "a")
    assert add(reg, idf, "Ana", a).returncode == 0
    got = add(reg, idf, "Bo", a)
    assert got.returncode == 2 and "was named at row 1" in got.stderr


def test_only_the_registrar_writes(tmp_path):
    reg, _, _ = opened(tmp_path)
    other = tmp_path / "other"
    ident(other)
    got = add(reg, other, "Ana", "a" * 64)
    assert got.returncode == 2 and "doesn't hold under this identity" in got.stderr


def test_an_edited_row_or_a_dropped_one_fails_the_check(tmp_path):
    reg, idf, key = opened(tmp_path)
    for name in ("Ana", "Bo"):
        assert add(reg, idf, name, ident(tmp_path / name)).returncode == 0
    rows = reg.read_text().splitlines()
    row = json.loads(rows[1])
    row["name"] = "Mallory"
    edited = tmp_path / "edited.jsonl"
    edited.write_text("\n".join([rows[0], json.dumps(row), rows[2]]) + "\n")
    got = check(edited, key)
    assert got.returncode == 42 and "row 1 isn't signed by the registrar" in got.stdout
    dropped = tmp_path / "dropped.jsonl"
    dropped.write_text("\n".join([rows[0], rows[2]]) + "\n")
    got = check(dropped, key)
    assert got.returncode == 42 and "row 1 says it is row 2" in got.stdout
    assert check(reg, key).returncode == 0


def test_held_to_the_wrong_registrar_nothing_holds(tmp_path):
    reg, _, _ = opened(tmp_path)
    got = check(reg, ident(tmp_path / "someone"))
    assert got.returncode == 42 and "not the registrar" in got.stdout


def test_the_scene_plays_as_told(tmp_path):
    got = run(HERE / "scene.py", "--to", tmp_path / "scene")
    assert got.returncode == 0, got.stdout + got.stderr
