"""A desk's session made up here (no real narrator in it), run through the
Intake Desk's own code: two narrators' accounts filed under their keeping
grants, claims ruled by a witness, some published and one withheld, and the
desk's fail-closed folders export, a file a claim; then a reader's install
laid by osier's runtime, the export brought in as narrators' words, and each
narrator's grant sealed in the box. OSIER names osier's git (house_check
sets it)."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
APP, REPO = HERE.parent, HERE.parents[2]
OSIER = Path(os.environ.get("OSIER", REPO.parent / "osier"))
sys.path.insert(0, str(OSIER))
import addons  # noqa: E402

for p in (
    APP,
    REPO / "libs" / "vault-paths" / "src",
    REPO / "libs" / "subject-consent" / "src",
):
    sys.path.insert(0, str(p))  # the desk's own code, and its two libraries
import consent as consent_mod  # noqa: E402
import desk  # noqa: E402
import desk_db  # noqa: E402
import export  # noqa: E402

SLAPPY = "We pushed it four miles to the campground. Somebody always stops."
COLONEL = "The Harmon Ridge run was 1999, and the ferry was late both ways."
DOTTIE = "Dottie said the clutch was gone before the rally."
#: where a narrator's claims are in a reader's box
FOLDER = "brought-in/markdown-narrators/testimony/{}"


def run(*argv, cwd=None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *map(str, argv)], capture_output=True,
                          text=True, stdin=subprocess.DEVNULL, cwd=cwd)  # fmt: skip


def rt(*argv, cwd=None) -> subprocess.CompletedProcess:
    return run(OSIER / "runtime.py", *argv, cwd=cwd)


def claim(conn, store, narrator, body, span, assertion):
    sid = desk.file_statement(conn, consent_store=store, session_id="s1",
                              narrator_id=narrator, taker_id="penny", body=body)  # fmt: skip
    cid = desk.add_claim(conn, consent_store=store, statement_id=sid, span=span,
                         assertion=assertion)  # fmt: skip
    desk.rule(conn, claim_id=cid, ruled_by="wrench", confidence="high")
    return cid


@pytest.fixture
def session(tmp_path):
    """The desk, after one session: slappy's claim published, the colonel's
    two (one published, one withheld), and the export in out/."""
    store = tmp_path / "consent"
    conn = desk_db.connect(tmp_path / "desk.sqlite3")
    for who in ("slappy", "the-colonel"):
        consent_mod.grant_keeping(store, who, granted_by="operator")
        consent_mod.grant_publication(store, who, granted_by="operator")
    push = claim(
        conn, store, "slappy", SLAPPY, (0, 42), "They pushed the bike four miles."
    )
    year = claim(
        conn, store, "the-colonel", COLONEL, (0, 30), "The Harmon Ridge run was 1999."
    )
    late = claim(
        conn, store, "the-colonel", COLONEL, (36, 63), "The ferry was late both ways."
    )
    clutch = claim(
        conn, store, "slappy", DOTTIE, (0, 49), "Dottie said the clutch was gone."
    )
    for cid in (push, year, late, clutch):
        desk.publish(conn, claim_id=cid)
    desk.withhold(conn, claim_id=late, reason="the colonel asked")
    out = tmp_path / "out"
    out.mkdir()
    export.to_folders(conn, consent_store=store, path=out / "testimony")
    return {"conn": conn, "store": store, "out": out, "push": push, "year": year,
            "clutch": clutch}  # fmt: skip


@pytest.fixture
def reader(tmp_path, session):
    share = addons.WILLOW / "adapters" / "stdlib" / "share" / "share.py"
    key = run(share, "id", "--to", tmp_path / "registrar").stdout.split()[0]
    pol = tmp_path / "policy.json"
    got = run(OSIER / "addons.py", "policy", "--to", pol, "--id", tmp_path / "registrar",
              "--org", "The Desk", "--base", HERE / "desk.json")  # fmt: skip
    assert got.returncode == 0, got.stderr
    box = tmp_path / "boxes" / "lee"
    box.parent.mkdir()
    got = rt("start", "--box", box, "--key", tmp_path / "lee.key", "--policy", pol,
             "--registrar", key)  # fmt: skip
    assert got.returncode == 0, got.stderr
    said = got.stdout
    got = rt("bring", "--box", box, "--reader", "markdown", "--as", "narrators",
             "--from", session["out"] / "testimony")  # fmt: skip
    assert got.returncode == 42 and "no standing grant" in got.stdout, got.stdout
    for who in ("slappy", "the-colonel"):  # the reader seals what the desk's say was
        seal(box, "grant", "--narrator", who, "--files", FOLDER.format(who),
             "--may", "named", "--held-by", "The Desk")  # fmt: skip
    refreshed = rt("refresh", "--box", box)
    return {**session, "tmp": tmp_path, "box": box, "pol": pol, "key": key,
            "out_said": said, "refreshed": refreshed}  # fmt: skip


def seal(box: Path, *argv) -> None:
    """A consent-register proposal, sealed by the box's own key (the test's)."""
    got = run(addons.WILLOW / "adapters/stdlib/consent-register/consent_register.py",
              *argv, "--box", box)  # fmt: skip
    assert got.returncode == 42, got.stderr
    subj = re.search(r"proposal:\S+", got.stdout)[0]
    got = run(addons.WILLOW / "kernel.py", "seal", "--box", box, subj)
    assert got.returncode == 0, got.stderr
