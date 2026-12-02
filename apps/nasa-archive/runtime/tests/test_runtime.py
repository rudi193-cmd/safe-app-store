"""The runtime lays a box from a small archive made up here (no real member
in it), answers from it, and runs only what the base names on a box."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import willow_pin  # noqa: E402

NOTE = {"name": "Larkfield Ramble", "year": 2019,
        "notes": "Held in Larkfield, organized by Wren Halloway."}  # fmt: skip
PAGE = (
    "<html><body><h1>Rallies</h1><script>window._RALLY_DATA = "
    + json.dumps([NOTE])
    + ";</script></body></html>\n"
)


def runtime(*argv: str, cwd: Path = HERE) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(HERE / "runtime.py"), *argv],
                          capture_output=True, text=True, cwd=cwd)  # fmt: skip


@pytest.fixture(scope="module")
def archive(tmp_path_factory) -> Path:
    if willow_pin.problems(willow_pin.default_root()):
        pytest.fail("no pinned Willow here: set WILLOW to Willow's git")
    a = tmp_path_factory.mktemp("nasa")
    (a / "data" / "rallies").mkdir(parents=True)
    rally = {"title": "Harmon Ridge Run", "city": "Harmon Ridge", "year": 2004,
             "notable_facts": ["The ferry broke down on the way."]}  # fmt: skip
    (a / "data" / "rallies" / "harmon-ridge-run.json").write_text(json.dumps(rally))
    (a / "data" / "photos.json").write_text(json.dumps([{"photo": "ferry"}]))
    (a / "web" / "data").mkdir(parents=True)
    (a / "web" / "rallies.html").write_text(PAGE)
    geo = [
        {"name": "Harmon Ridge Run", "city": "Harmon Ridge", "lat": 44.1, "lng": -71.2}
    ]
    (a / "web" / "data" / "geo.json").write_text(json.dumps(geo))
    (a / "web" / "data" / "search_index.json").write_text('["ferry"]')
    return a


@pytest.fixture(scope="module")
def box(archive, tmp_path_factory) -> Path:
    b = tmp_path_factory.mktemp("boxes") / "nasa"
    got = runtime("start", "--box", str(b), "--key", str(b.with_name("k")),
                  "--archive", str(archive))  # fmt: skip
    assert got.returncode == 0, got.stderr
    assert "nothing here reads it" in got.stdout
    return b


def test_start_mirrors_the_records_and_the_notes_not_the_photos(box, archive):
    pile = box.with_name("nasa-files")
    texts = {p.relative_to(pile).as_posix(): p.read_text() for p in pile.rglob("*")
             if p.is_file()}  # fmt: skip
    every = "\n".join(texts.values())
    assert "The ferry broke down" in every
    assert "organized by Wren Halloway" in every, "the notes, out of the page's script"
    assert '"photo"' not in every and not any("photos" in t for t in texts)
    assert not any("search_index" in t for t in texts)
    doc = json.loads((box.with_name("nasa.runtime") / "install.json").read_text())
    assert doc["archive"] == str(archive) and doc["pile"] == str(pile)
    assert doc["willow"] == willow_pin.load()["commit"]
    assert doc["base"] == sorted(json.loads((HERE / "base.json").read_text())["base"])


def test_ask_answers_from_the_box(box):
    got = runtime("ask", "--box", str(box), "who organized Larkfield")
    assert got.returncode == 0, got.stderr
    doc = json.loads(got.stdout)
    assert any("Wren Halloway" in s["text"] for s in doc["served"])
    got = runtime("ask", "--box", str(box), "zeppelin tournament")
    assert got.returncode == 42


def test_run_runs_a_base_add_on_on_the_box_with_your_paths(box, archive):
    got = runtime("run", "--box", str(box), "people")
    assert got.returncode == 0, got.stderr
    assert "Wren Halloway" in got.stdout
    got = runtime("run", "--box", str(box), "place-names", "--at",
                  "web/data/geo.json", cwd=archive)  # fmt: skip
    assert got.returncode == 0, got.stderr
    assert "at 44.1000, -71.2000" in got.stdout


def test_run_refuses_what_isnt_the_base_or_isnt_run_on_a_box(box):
    for args, why in [
        (["digest"], "isn't in the base"),
        (["memoir"], "doesn't run on a box"),
        (["people", "--box", "/x"], "run decides it"),
    ]:
        got = runtime("run", "--box", str(box), *args)
        assert got.returncode == 2 and why in got.stderr, args


def test_start_lays_a_box_again_beside_never_over(box, archive, tmp_path):
    got = runtime("start", "--box", str(box), "--key", str(tmp_path / "k2"),
                  "--archive", str(archive))  # fmt: skip
    assert got.returncode == 2 and "never over" in got.stderr
    b = tmp_path / "b"
    for argv, why in [
        (["--archive", str(tmp_path)], "isn't NASA's archive"),
        (["--archive", str(archive), "--pile", str(archive / "p")], "only read"),
        (["--archive", str(archive), "--words", str(tmp_path / "no")], "not a file"),
        (["--archive", str(archive), "--archive", "x"], "doesn't take"),
        (["--archive", ""], "is empty"),
        ([], "needs --archive"),
    ]:
        got = runtime("start", "--box", str(b), "--key", str(tmp_path / "k"), *argv)
        assert got.returncode == 2 and why in got.stderr, argv
        assert not b.exists() and not (tmp_path / "k").exists(), argv


def test_nothing_is_asked_of_a_box_start_didnt_make(archive, tmp_path):
    for verb in (["ask", "--box", str(tmp_path), "anything"],
                 ["run", "--box", str(tmp_path), "people"]):  # fmt: skip
        got = runtime(*verb)
        assert got.returncode == 2 and "isn't an install" in got.stderr
    got = runtime("seal", "--box", str(tmp_path))
    assert got.returncode == 2 and "usage" in got.stderr


def test_a_willow_that_isnt_the_pinned_one_is_refused(tmp_path):
    env = dict(os.environ, WILLOW=str(tmp_path))
    got = subprocess.run([sys.executable, str(HERE / "runtime.py"), "ask", "--box",
                          str(tmp_path), "x"], capture_output=True, text=True, env=env)  # fmt: skip
    assert got.returncode == 2 and "isn't the pinned one" in got.stderr


def test_the_base_is_what_is_pinned_each_with_its_reason():
    doc = json.loads((HERE / "base.json").read_text())
    assert sorted(doc["base"]) == sorted(willow_pin.load()["add_ons"])
    assert all(isinstance(r, str) and r.endswith(".") for r in doc["base"].values())
