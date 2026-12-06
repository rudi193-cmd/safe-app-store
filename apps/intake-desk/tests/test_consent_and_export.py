"""Consent at intake, and the egress gate.

Spec §9. A README saying "the wood stays with whoever grew it" enforces
nothing; these are the tests that make it a property of the code.
"""
from __future__ import annotations

import json

import pytest

import consent as consent_mod
import desk
import desk_db
import export

NARRATOR = "slappy"
OTHER = "the-colonel"
TAKER = "penny"
WITNESS = "wrench"
BODY = "We pushed it four miles to the campground. Somebody always stops."


def _ready_claim(conn, store, narrator=NARRATOR):
    sid = desk.file_statement(
        conn, consent_store=store, session_id="s1", narrator_id=narrator,
        taker_id=TAKER, body=BODY,
    )
    cid = desk.add_claim(conn, consent_store=store, statement_id=sid, span=(0, 41),
                         assertion="They pushed the bike four miles.")
    desk.rule(conn, claim_id=cid, ruled_by=WITNESS, confidence="high")
    desk.publish(conn, claim_id=cid)
    return cid


@pytest.fixture()
def vault(tmp_path):
    store = tmp_path / "consent"
    consent_mod.grant_keeping(store, NARRATOR, granted_by="operator")
    conn = desk_db.connect(tmp_path / "desk.sqlite3")
    return conn, store, tmp_path


# ── intake ────────────────────────────────────────────────────────────────────

def test_filing_without_consent_is_refused(vault):
    conn, store, _ = vault
    with pytest.raises(desk.DeskError, match="absence is not consent"):
        desk.file_statement(
            conn, consent_store=store, session_id="s1", narrator_id="a-stranger",
            taker_id=TAKER, body=BODY,
        )


def test_filing_records_a_disclosure(vault):
    conn, store, _ = vault
    desk.file_statement(conn, consent_store=store, session_id="s1",
                        narrator_id=NARRATOR, taker_id=TAKER, body=BODY)
    from subject_consent import read_disclosures
    actions = [d["action"] for d in read_disclosures(store, NARRATOR)]
    assert "statement_filed" in actions


# ── egress ────────────────────────────────────────────────────────────────────

def test_keeping_consent_does_not_imply_publication(vault):
    """The whole reason testimony_publication is its own scope."""
    conn, store, _ = vault
    _ready_claim(conn, store)
    with pytest.raises(export.ExportRefused, match="no verified publication grant"):
        export.gather(conn, consent_store=store)


def test_export_succeeds_once_publication_is_granted(vault):
    conn, store, _ = vault
    _ready_claim(conn, store)
    consent_mod.grant_publication(store, NARRATOR, granted_by="operator")
    records = export.gather(conn, consent_store=store)
    assert len(records) == 1
    assert records[0]["consent"]["scope"] == "testimony_publication"
    assert records[0]["quoted"] == BODY[0:41]


def test_one_missing_grant_refuses_the_whole_export(vault, tmp_path):
    """Bulk export fails closed. There is no 'most of it'."""
    conn, store, _ = vault
    consent_mod.grant_keeping(store, OTHER, granted_by="operator")
    consent_mod.grant_publication(store, NARRATOR, granted_by="operator")
    _ready_claim(conn, store, narrator=NARRATOR)
    _ready_claim(conn, store, narrator=OTHER)  # keeping only, no publication

    dest = tmp_path / "out.json"
    with pytest.raises(export.ExportRefused) as exc:
        export.to_json(conn, consent_store=store, path=dest)
    assert "1 narrator(s)" in str(exc.value)
    assert not dest.exists(), "a refused export must write nothing"


def test_the_refusal_names_a_count_never_the_narrator(vault):
    conn, store, _ = vault
    _ready_claim(conn, store)
    with pytest.raises(export.ExportRefused) as exc:
        export.gather(conn, consent_store=store)
    assert NARRATOR not in str(exc.value), "naming who withheld is itself a disclosure"


def test_revocation_stops_the_export_at_egress(vault):
    """Checked here, not at ruling time — a grant can be withdrawn in between."""
    conn, store, _ = vault
    _ready_claim(conn, store)
    consent_mod.grant_publication(store, NARRATOR, granted_by="operator")
    assert export.gather(conn, consent_store=store)

    consent_mod.revoke_all(store, NARRATOR, revoked_by="narrator")
    with pytest.raises(export.ExportRefused):
        export.gather(conn, consent_store=store)


def test_withheld_claims_never_export(vault):
    conn, store, _ = vault
    cid = _ready_claim(conn, store)
    consent_mod.grant_publication(store, NARRATOR, granted_by="operator")
    desk.withhold(conn, claim_id=cid, reason="narrator asked")
    with pytest.raises(export.ExportRefused, match="nothing is published"):
        export.gather(conn, consent_store=store)


def test_withhold_narrator_covers_everything_they_gave(vault):
    conn, store, _ = vault
    _ready_claim(conn, store)
    _ready_claim(conn, store)
    n = desk.withhold_narrator(conn, narrator_id=NARRATOR, reason="revoked")
    assert n == 2
    remaining = conn.execute(
        "SELECT COUNT(*) AS n FROM claims WHERE state='published'").fetchone()["n"]
    assert remaining == 0


def test_export_appends_to_the_disclosure_chain(vault, tmp_path):
    """After the file is written, not before — a failed write used to leave a
    permanent record of an export that never happened."""
    conn, store, _ = vault
    _ready_claim(conn, store)
    consent_mod.grant_publication(store, NARRATOR, granted_by="operator")
    from subject_consent import read_disclosures

    export.gather(conn, consent_store=store)
    assert "exported" not in [d["action"] for d in read_disclosures(store, NARRATOR)], \
        "gathering is not disclosing — nothing has left yet"

    export.to_json(conn, consent_store=store, path=tmp_path / "o.json")
    assert "exported" in [d["action"] for d in read_disclosures(store, NARRATOR)]


def test_markdown_keeps_the_citation(vault, tmp_path):
    conn, store, _ = vault
    _ready_claim(conn, store)
    consent_mod.grant_publication(store, NARRATOR, granted_by="operator")
    dest = export.to_markdown(conn, consent_store=store, path=tmp_path / "out.md")
    text = dest.read_text()
    assert NARRATOR in text
    assert BODY[0:41] in text, "the verbatim quote travels with the claim"
    assert "witnessed by" in text


def test_json_export_carries_scope_and_provenance(vault, tmp_path):
    conn, store, _ = vault
    _ready_claim(conn, store)
    consent_mod.grant_publication(store, NARRATOR, granted_by="operator")
    dest = export.to_json(conn, consent_store=store, path=tmp_path / "out.json")
    rec = json.loads(dest.read_text())[0]
    assert rec["consent"]["scope"] == "testimony_publication"
    assert rec["ruled_by"] == WITNESS and rec["narrator"] == NARRATOR


# ── the taker: a school volunteer is a subject too ───────────────────────────

def test_a_taker_without_credit_is_named_by_role_never_by_name(vault, tmp_path):
    conn, store, _ = vault
    _ready_claim(conn, store)
    consent_mod.grant_publication(store, NARRATOR, granted_by="operator")
    rec = export.gather(conn, consent_store=store)[0]
    assert rec["taker"] == consent_mod.TAKER_ROLE and rec["taker_credited"] is False
    assert TAKER not in json.dumps(rec)
    md = export.to_markdown(conn, consent_store=store, path=tmp_path / "o.md").read_text()
    assert f"Interviewed by {consent_mod.TAKER_ROLE}" in md and TAKER not in md
    js = export.to_json(conn, consent_store=store, path=tmp_path / "o.json").read_text()
    assert TAKER not in js


def test_a_minors_credit_ends_the_day_they_come_of_age(vault, tmp_path):
    from datetime import date

    conn, store, _ = vault
    _ready_claim(conn, store)
    consent_mod.grant_publication(store, NARRATOR, granted_by="operator")
    today = date(2026, 12, 6)
    for kw, says in (
        ({}, "give --of-age"),
        ({"of_age": "someday"}, "is a date"),
        ({"of_age": "2026-12-06"}, "they are of age"),
    ):
        with pytest.raises(ValueError, match=says):
            consent_mod.grant_credit(store, TAKER, "parent:jo", minor=True,
                                     today=today, **kw)
    with pytest.raises(ValueError, match="for a minor"):
        consent_mod.grant_credit(store, TAKER, TAKER, of_age="2029-05-01")
    consent_mod.grant_credit(store, TAKER, "parent:jo", minor=True,
                             of_age="2029-05-01", today=today)
    assert consent_mod.may_credit(store, TAKER, today=date(2029, 4, 30))
    assert not consent_mod.may_credit(store, TAKER, today=date(2029, 5, 1))
    # of age, their own word names them again; nothing carries over
    consent_mod.grant_credit(store, TAKER, TAKER)
    assert consent_mod.may_credit(store, TAKER, today=date(2029, 5, 1))


def test_a_minors_credit_is_a_parents_and_names_them_once_given(vault, tmp_path):
    conn, store, _ = vault
    _ready_claim(conn, store)
    consent_mod.grant_publication(store, NARRATOR, granted_by="operator")
    with pytest.raises(ValueError, match="parent or guardian"):
        consent_mod.grant_credit(store, TAKER, TAKER, minor=True, of_age="2099-01-01")
    assert not consent_mod.may_credit(store, TAKER)
    consent_mod.grant_credit(store, TAKER, "parent:jo penny", minor=True,
                             of_age="2099-01-01")
    from subject_consent import read_disclosures

    rec = export.gather(conn, consent_store=store)[0]
    assert rec["taker"] == TAKER and rec["taker_credited"] is True
    assert read_disclosures(store, TAKER) == [], "gathering is not disclosing"
    md = export.to_markdown(conn, consent_store=store, path=tmp_path / "o.md").read_text()
    assert f"Interviewed by {TAKER}" in md
    assert [d["action"] for d in read_disclosures(store, TAKER)] == ["credited"]
    consent_mod.revoke_credit(store, TAKER, "parent:jo penny")
    assert export.gather(conn, consent_store=store)[0]["taker"] == consent_mod.TAKER_ROLE


def test_credit_is_its_own_scope_and_implies_nothing(vault):
    _, store, _ = vault
    consent_mod.grant_credit(store, TAKER, TAKER)  # an adult volunteer's own say
    assert consent_mod.may_credit(store, TAKER)
    assert not consent_mod.may_publish(store, TAKER)
    assert not consent_mod.may_keep(store, TAKER)
    consent_mod.grant_publication(store, OTHER, granted_by="operator")
    assert not consent_mod.may_credit(store, OTHER), "publishing an account credits no one"


def test_the_cli_grants_credit_only_for_a_taker(tmp_path, capsys):
    import app

    args = ["--db", str(tmp_path / "d.sqlite3"), "consent"]
    assert app.main([*args, "grant-credit", "--by", "x"]) == 2
    assert app.main([*args, "grant-credit", "--taker", "penny", "--by", "penny",
                     "--minor"]) == 2  # fmt: skip
    assert "parent or guardian" in capsys.readouterr().err
    assert app.main([*args, "grant-credit", "--taker", "penny", "--by", "jo",
                     "--minor"]) == 2  # fmt: skip
    assert "--of-age" in capsys.readouterr().err
    assert app.main([*args, "grant-credit", "--taker", "penny", "--by", "jo",
                     "--minor", "--of-age", "2099-01-01"]) == 0  # fmt: skip
    assert app.main([*args, "grant-keeping", "--by", "x"]) == 2


# ── folders: one file a claim, for a box that checks each ────────────────────

def test_folders_writes_a_file_a_claim_in_its_narrator_s_folder(vault, tmp_path):
    conn, store, _ = vault
    cid = _ready_claim(conn, store)
    consent_mod.grant_publication(store, NARRATOR, granted_by="operator")
    out = export.to_folders(conn, consent_store=store, path=tmp_path / "testimony")
    files = sorted(p.relative_to(out).as_posix() for p in out.rglob("*.md"))
    assert files == [f"{NARRATOR}/{cid}.md"]
    text = (out / NARRATOR / f"{cid}.md").read_text()
    assert BODY[0:41] in text and f"— **{NARRATOR}**" in text and "witnessed by" in text
    from subject_consent import read_disclosures

    assert "exported" in [d["action"] for d in read_disclosures(store, NARRATOR)]


def test_folders_is_replaced_whole_so_a_withheld_claim_leaves_it(vault, tmp_path):
    conn, store, _ = vault
    keep = _ready_claim(conn, store)
    gone = _ready_claim(conn, store)
    consent_mod.grant_publication(store, NARRATOR, granted_by="operator")
    out = export.to_folders(conn, consent_store=store, path=tmp_path / "testimony")
    assert (out / NARRATOR / f"{gone}.md").exists()
    desk.withhold(conn, claim_id=gone, reason="asked to")
    export.to_folders(conn, consent_store=store, path=out)
    assert [p.name for p in (out / NARRATOR).iterdir()] == [f"{keep}.md"]
    assert not out.with_name("testimony.new").exists()


def test_folders_never_replaces_a_folder_it_didnt_write(vault, tmp_path):
    conn, store, _ = vault
    _ready_claim(conn, store)
    consent_mod.grant_publication(store, NARRATOR, granted_by="operator")
    theirs = tmp_path / "photos"
    theirs.mkdir()
    (theirs / "gran.jpg").write_bytes(b"x")
    with pytest.raises(export.ExportRefused, match="isn't an export of this desk's"):
        export.to_folders(conn, consent_store=store, path=theirs)
    assert (theirs / "gran.jpg").read_bytes() == b"x"
    assert not (theirs / export.STANDING).exists()


def test_folders_fails_closed_and_leaves_the_last_export(vault, tmp_path):
    conn, store, _ = vault
    _ready_claim(conn, store)
    consent_mod.grant_publication(store, NARRATOR, granted_by="operator")
    out = export.to_folders(conn, consent_store=store, path=tmp_path / "testimony")
    before = sorted(p.name for p in out.rglob("*"))
    consent_mod.grant_keeping(store, OTHER, granted_by="operator")
    _ready_claim(conn, store, narrator=OTHER)  # keeping only, no publication
    with pytest.raises(export.ExportRefused, match="no verified publication grant"):
        export.to_folders(conn, consent_store=store, path=out)
    assert sorted(p.name for p in out.rglob("*")) == before


def _standing(out):
    return json.loads((out / export.STANDING).read_text())["files"]


def test_folders_says_which_files_stand_beside_them(vault, tmp_path):
    conn, store, _ = vault
    cid = _ready_claim(conn, store)
    consent_mod.grant_publication(store, NARRATOR, granted_by="operator")
    out = export.to_folders(conn, consent_store=store, path=tmp_path / "testimony")
    assert _standing(out) == [f"{NARRATOR}/{cid}.md"]
    assert not (out / (export.STANDING + ".tmp")).exists()


def test_a_revocation_the_export_refuses_still_leaves_the_standing_list(vault, tmp_path):
    """The export refuses whole and writes no claim, as before; but the list
    beside the last one is asked again, so the narrator who revoked is gone
    from a reader's box at its next refresh instead of kept by the refusal."""
    conn, store, _ = vault
    mine = _ready_claim(conn, store)
    consent_mod.grant_keeping(store, OTHER, granted_by="operator")
    theirs = _ready_claim(conn, store, narrator=OTHER)
    for who in (NARRATOR, OTHER):
        consent_mod.grant_publication(store, who, granted_by="operator")
    out = export.to_folders(conn, consent_store=store, path=tmp_path / "testimony")
    assert _standing(out) == sorted([f"{NARRATOR}/{mine}.md", f"{OTHER}/{theirs}.md"])
    before = (out / OTHER / f"{theirs}.md").read_text()
    consent_mod.revoke_all(store, OTHER, revoked_by=OTHER)
    with pytest.raises(export.ExportRefused, match="no verified publication grant"):
        export.to_folders(conn, consent_store=store, path=out)
    assert _standing(out) == [f"{NARRATOR}/{mine}.md"]
    assert (out / OTHER / f"{theirs}.md").read_text() == before, "no claim is written"


def test_a_claim_whose_docket_names_someone_who_revoked_stops_standing(vault, tmp_path):
    conn, store, _ = vault
    consent_mod.grant_keeping(store, OTHER, granted_by="operator")
    theirs = _ready_claim(conn, store, narrator=OTHER)
    mine = _ready_claim(conn, store)
    desk.add_docket_entry(conn, claim_id=mine, relation="contradicts", source_kind="vault",
                          found_by="router", source_ref=f"claim:{theirs}",
                          excerpt="the-colonel says five")  # fmt: skip
    for who in (NARRATOR, OTHER):
        consent_mod.grant_publication(store, who, granted_by="operator")
    out = export.to_folders(conn, consent_store=store, path=tmp_path / "testimony")
    consent_mod.revoke_all(store, OTHER, revoked_by=OTHER)
    with pytest.raises(export.ExportRefused):
        export.to_folders(conn, consent_store=store, path=out)
    assert _standing(out) == [], "slappy's claim names the-colonel in its docket"


# ── corrections: the narrator's own, beside the claim ─────────────────────────

def test_a_narrator_s_correction_stands_beside_the_claim_in_every_export(vault, tmp_path):
    conn, store, _ = vault
    cid = _ready_claim(conn, store)
    consent_mod.grant_publication(store, NARRATOR, granted_by="operator")
    desk.correct(conn, claim_id=cid, by="Slappy", text="It was five miles, not four.")
    md = export.to_markdown(conn, consent_store=store, path=tmp_path / "o.md").read_text()
    assert BODY[0:41] in md, "what was said stays as it was said"
    assert "*Corrected by the narrator, " in md and "It was five miles, not four." in md
    rec = json.loads(export.to_json(conn, consent_store=store,
                                    path=tmp_path / "o.json").read_text())[0]  # fmt: skip
    assert [c["text"] for c in rec["corrections"]] == ["It was five miles, not four."]
    out = export.to_folders(conn, consent_store=store, path=tmp_path / "t")
    assert "five miles" in (out / NARRATOR / f"{cid}.md").read_text()


def test_a_correction_is_the_narrator_s_alone_and_says_something(vault):
    conn, store, _ = vault
    cid = _ready_claim(conn, store)
    with pytest.raises(desk.DeskError, match="goes on the docket"):
        desk.correct(conn, claim_id=cid, by=WITNESS, text="It was five.")
    with pytest.raises(desk.DeskError, match="says what is right"):
        desk.correct(conn, claim_id=cid, by=NARRATOR, text="  ")
    with pytest.raises(desk.DeskError, match="no such claim"):
        desk.correct(conn, claim_id="nope", by=NARRATOR, text="x")


def test_why_a_claim_was_withheld_never_leaves(vault, tmp_path):
    conn, store, _ = vault
    keep = _ready_claim(conn, store)
    gone = _ready_claim(conn, store)
    consent_mod.grant_publication(store, NARRATOR, granted_by="operator")
    desk.withhold(conn, claim_id=gone, reason="her sister asked, privately")
    desk.correct(conn, claim_id=keep, by=NARRATOR, text="Five miles.")
    js = export.to_json(conn, consent_store=store, path=tmp_path / "o.json").read_text()
    assert "privately" not in js and "Five miles." in js
