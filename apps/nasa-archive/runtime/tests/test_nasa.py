"""What NASA's runtime adds to osier's: the archive mirrored in at start,
the provider's backup beside the box, and the provider pointed at the box
by its pin, never started for the member."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import willow_pin  # noqa: E402
from conftest import run  # noqa: E402


def rt(*argv, env=None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(HERE / "runtime.py"), *map(str, argv)],
                          capture_output=True, text=True, env=env)  # fmt: skip


def test_start_mirrors_the_records_and_the_notes_not_the_photos(member):
    mirror = member["box"].with_name("sam-files") / "nasa-archive"
    texts = {p.relative_to(mirror).as_posix(): p.read_text()
             for p in mirror.rglob("*") if p.is_file()}  # fmt: skip
    every = "\n".join(texts.values())
    assert "The ferry broke down" in every
    assert "organized by Wren Halloway" in every, "the notes, out of the page's script"
    assert '"photo"' not in every and not any("photos" in t for t in texts)
    assert not any("search_index" in t for t in texts)
    inst = json.loads(
        (member["box"].with_name("sam.runtime") / "install.json").read_text()
    )
    assert inst["archive"] == str(member["archive"])
    assert "--reader web-pages" in member["out"] and "all holding" in member["out"]


def test_ask_answers_the_archive_says_what_it_lacks_and_withholds_an_email(member):
    got = rt("ask", "--box", member["box"], "Larkfield ferry Halloway")
    assert got.returncode == 0, got.stderr
    doc = json.loads(got.stdout)
    note = next(s for s in doc["served"] if "Wren Halloway" in s["text"])
    assert note["lacks"] == ["ferry"]
    assert "wren@example.com" not in note["text"] and doc["withheld"]


def test_start_refuses_what_isnt_the_archive_or_lies_in_it(member, tmp_path):
    pol, key, archive = member["pol"], member["key"], member["archive"]
    base = ["start", "--policy", pol, "--registrar", key, "--key", tmp_path / "k"]
    for argv, why in [
        (["--box", tmp_path / "b", "--archive", tmp_path / "boxes"], "isn't NASA's archive"),
        (["--box", tmp_path / "b", "--archive", archive, "--pile", archive / "p"], "only read"),
        (["--box", tmp_path / "b", "--archive", archive,
          "--pile", member["box"].with_name("sam-files")], "takes the archive once"),
        (["--box", tmp_path / "b"], "needs --archive"),
    ]:  # fmt: skip
        got = rt(*base, *argv)
        assert got.returncode == 2 and why in got.stderr, argv
        assert not (tmp_path / "b").exists() and not (tmp_path / "k").exists(), argv


def test_backup_keeps_the_box_and_what_is_beside_it_never_a_secret(member, tmp_path):
    usb = tmp_path / "usb"
    usb.mkdir()
    got = rt("backup", "--box", member["box"], "--to", usb)
    assert got.returncode == 0, got.stderr
    (mine,) = usb.glob("nasa-runtime-*.zip")
    with zipfile.ZipFile(mine) as z:
        assert z.namelist() == ["install.json"]
    assert any(usb.glob("willow-backup-*.zip"))
    got = rt("backup", "--box", member["box"], "--to", member["box"].parent)
    assert got.returncode == 2 and "share identity" in got.stderr
    got = rt("backup", "--box", member["box"], "--to", tmp_path / "nowhere")
    assert got.returncode == 2 and "not a folder" in got.stderr


def test_provider_is_used_only_at_its_pin(member, tmp_path):
    env = dict(os.environ, PROVIDER=str(tmp_path / "none"))
    got = rt("provider", "--box", member["box"], env=env)
    assert got.returncode == 2 and "isn't Model-Context-Provider" in got.stderr
    other = tmp_path / "other"
    other.mkdir()
    (other / "runtime.py").write_text("# not the provider\n")
    for argv in (["init", "-q"], ["add", "."],
                 ["-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qm", "x"]):  # fmt: skip
        subprocess.run(
            ["git", "-C", str(other), *argv], check=True, capture_output=True
        )
    got = rt(
        "provider", "--box", member["box"], env=dict(os.environ, PROVIDER=str(other))
    )
    assert got.returncode == 2 and "isn't the provider at its pin" in got.stderr
    got = rt("provider", "--box", member["box"], "x")
    assert got.returncode == 2 and "usage" in got.stderr


def test_run_runs_a_base_add_on_with_the_member_s_paths(member):
    got = subprocess.run([sys.executable, str(HERE / "runtime.py"), "run", "--box",
                          str(member["box"]), "place-names", "--at", "web/data/geo.json"],
                         capture_output=True, text=True, cwd=member["archive"])  # fmt: skip
    assert got.returncode == 0, got.stderr
    assert "Harmon Ridge" in got.stdout and "(1 point)" in got.stdout
    # a point is a location to privacy, the map's or a member's home: withheld
    assert "44.1000" not in got.stdout and "1 location" in got.stderr


def test_the_base_is_pinned_each_with_its_reason():
    doc = json.loads((HERE / "base.json").read_text())
    assert set(doc["base"]) <= set(willow_pin.load()["add_ons"])
    for part in ("base", "allow"):
        assert all(r.strip().endswith(".") for r in doc[part].values())
    assert not set(doc["base"]) & set(doc["allow"])


def test_nothing_is_asked_of_a_box_start_didnt_make(tmp_path):
    for verb in (["ask", "--box", tmp_path, "anything"], ["backup", "--box", tmp_path,
                 "--to", tmp_path], ["provider", "--box", tmp_path]):  # fmt: skip
        got = rt(*verb)
        assert got.returncode == 2 and "isn't an install" in got.stderr, verb
    assert run(HERE / "runtime.py", "seal", "--box", tmp_path).returncode == 2
