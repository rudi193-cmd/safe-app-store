"""The add-on list: the catalog from the cards, the organisation's policy,
and a person adding to the base by their own seal.

Seals here are played through the kernel's own `seal`, as Willow's tests
and demos play the person's act."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import addons  # noqa: E402

KERNEL = addons.WILLOW / "kernel.py"
SHARE = addons.WILLOW / "adapters" / "stdlib" / "share" / "share.py"
TS = "2026-12-01T10:00:00Z"
BASE = "privacy,people"  # in base.json already: --require of one is no change
ALLOW = "sms"  # in base.json's allowed list already


def run(*argv) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *map(str, argv)], capture_output=True,
                          text=True, stdin=subprocess.DEVNULL)  # fmt: skip


@pytest.fixture
def org(tmp_path):
    """A registrar, its policy, and one person's box."""
    idf = tmp_path / "it"
    key = run(SHARE, "id", "--to", idf).stdout.split()[0]
    pol = tmp_path / "policy.json"
    got = run(HERE / "addons.py", "policy", "--to", pol, "--id", idf, "--org", "Test",
              "--require", BASE, "--allow", ALLOW, "--now", TS)  # fmt: skip
    assert got.returncode == 0, got.stderr
    (tmp_path / "files").mkdir()
    (tmp_path / "files" / "a.md").write_text("# notes\n")
    run(KERNEL, "init", "--box", tmp_path / "box", "--pile", tmp_path / "files",
        "--key", tmp_path / "key", "--now", TS)  # fmt: skip
    return {
        "tmp": tmp_path,
        "idf": idf,
        "key": key,
        "pol": pol,
        "box": tmp_path / "box",
    }


def ask(org, verb, *argv, pol=None):
    return run(HERE / "addons.py", verb, *argv, "--box", org["box"], "--policy",
               pol or org["pol"], "--registrar", org["key"])  # fmt: skip


def seal_waiting(org) -> str:
    """The person's yes to what waits: played through the kernel's seal."""
    subj = next(w for w in run(KERNEL, "out", "--box", org["box"]).stdout.split()
                if w.startswith("proposal:"))  # fmt: skip
    assert run(KERNEL, "seal", "--box", org["box"], subj).returncode == 0
    return subj


def test_the_catalog_is_read_from_the_cards():
    cards = addons.catalog()
    assert len(cards) > 300
    assert cards["mail"].role == "reads" and cards["mail"].mirror.endswith(
        "mail/mail.py"
    )
    assert cards["calendar"].mirror.endswith("calendar/cal.py")  # not the name's own
    assert cards["snapshot"].online
    assert all("test_" not in f for f in cards["mail"].files)


def test_a_policy_takes_nothing_online_or_unknown_or_twice(tmp_path):
    idf = tmp_path / "it"
    run(SHARE, "id", "--to", idf)
    base = ["policy", "--id", idf, "--org", "X", "--now", TS]
    for req, allow, why in (("privacy", "openai-compatible", "leaves this machine"),
                            ("privacy", "model-exam", "leaves this machine"),
                            ("privacy", "no-such-add-on", "no add-on no-such-add-on"),
                            ("people", "people", "one or the other")):  # fmt: skip
        got = run(HERE / "addons.py", *base, "--to", tmp_path / f"{why[:4]}.json",
                  "--require", req, "--allow", allow)  # fmt: skip
        assert got.returncode == 2 and why in got.stderr


def test_a_person_adds_what_the_policy_allows_by_their_own_seal(org):
    got = ask(org, "add", "chats")
    assert got.returncode == 42 and "waits on your seal" in got.stdout
    listed = ask(org, "list").stdout
    assert "## waiting on your seal" in listed and "kernel.py seal" in listed
    before = ask(org, "readers").stdout.split()  # nothing is added before the seal
    assert (
        "chats" not in before and "web-pages" in before
    )  # the base's readers are there
    seal_waiting(org)
    st = json.loads(ask(org, "list", "--json").stdout)
    assert [a["name"] for a in st["added"]] == ["chats"] and st["added"][0]["holds"]
    assert "chats" not in [m["name"] for m in st["may_add"]]
    readers = ask(org, "readers").stdout.splitlines()
    assert [r.split("\t")[0] for r in readers] == [
        "chats",
        "clauses",
        "json-paths",
        "web-pages",
    ]
    assert ask(org, "list").returncode == 0


def test_what_the_policy_doesnt_allow_is_refused(org):
    for name, why in (("slack", "isn't one the policy allows"),
                      ("privacy", "in the base already")):  # fmt: skip
        got = ask(org, "add", name)
        assert got.returncode == 2 and why in got.stderr
    assert ask(org, "add", "sms").returncode == 42
    got = ask(org, "add", "sms")
    assert got.returncode == 2 and "waits on your seal already" in got.stderr
    seal_waiting(org)
    got = ask(org, "add", "sms")
    assert got.returncode == 2 and "added already" in got.stderr


def test_an_edited_or_someone_elses_policy_doesnt_check(org):
    pol = json.loads(org["pol"].read_text())
    pol["allowed"]["slack"] = pol["allowed"]["chats"]
    edited = org["tmp"] / "edited.json"
    edited.write_text(json.dumps(pol))
    got = ask(org, "list", pol=edited)
    assert got.returncode == 42 and "isn't signed by the registrar" in got.stdout
    other = org["tmp"] / "other"
    run(SHARE, "id", "--to", other)
    got = run(HERE / "addons.py", "policy", "--to", org["tmp"] / "o.json", "--id", other,
              "--org", "X")  # fmt: skip
    assert got.returncode == 0
    got = ask(org, "list", pol=org["tmp"] / "o.json")
    assert got.returncode == 42 and "not the registrar" in got.stdout


def test_files_that_arent_the_pinned_ones_are_not_added(org):
    """A policy whose pin for mail differs from the files there, signed by
    the registrar: adding it is refused, as files changed under a pin are."""
    seed, _ = addons.registry.signer(org["idf"])
    pol = json.loads(org["pol"].read_text())
    first = next(iter(pol["allowed"]["chats"]))
    pol["allowed"]["chats"][first] = "0" * 64
    pol["sig"] = addons.ed25519.sign(seed, addons.policy_part(pol)).hex()
    moved = org["tmp"] / "moved.json"
    moved.write_text(json.dumps(pol))
    got = ask(org, "add", "chats", pol=moved)
    assert got.returncode == 2 and "aren't the ones the policy pinned" in got.stderr


def test_a_sealed_addition_is_counted_only_by_its_own_question(org):
    """A sealed answer of the person's that merely sits under addons/ isn't
    an addition: its question must be the addition's own."""
    prop = {"path": "addons/mail.json", "data": json.dumps({"add": "mail", "files": {}}),
            "cites": [], "claim": "x"}  # fmt: skip
    assert addons.addition(prop, addons.kernel.bite_key("something else")) is None
    assert addons.addition(prop, addons.kernel.bite_key(addons.question("mail")))


def test_the_base_starts_from_base_json_with_a_reason_each(org, tmp_path):
    pol = json.loads(org["pol"].read_text())
    doc = json.loads((HERE / "base.json").read_text())
    assert set(doc["base"]) | set(BASE.split(",")) == set(pol["required"])
    assert set(doc["allow"]) | set(ALLOW.split(",")) == set(pol["allowed"])
    # a pin holds what the add-on loads too: index-cache loads batch-ask's scan
    assert any(
        f.startswith("adapters/stdlib/batch-ask/")
        for f in pol["required"]["index-cache"]
    )
    got = run(HERE / "addons.py", "policy", "--to", tmp_path / "b.json", "--id", org["idf"],
              "--org", "X", "--allow", "index-cache", "--now", TS)  # fmt: skip
    assert got.returncode == 2 and "one or the other" in got.stderr
    bare = tmp_path / "bare.json"
    bare.write_text(json.dumps({"base": {"pieces": ""}}))
    got = run(HERE / "addons.py", "policy", "--to", tmp_path / "c.json", "--id", org["idf"],
              "--org", "X", "--allow", "mail", "--base", bare)  # fmt: skip
    assert got.returncode == 2 and "needs its reason" in got.stderr


def test_the_catalog_hashes_only_what_is_asked_of_it():
    cards = addons.catalog()
    assert all(c._files is None for c in cards.values())
    assert addons.pin(cards, "pile-serve").keys() >= cards["pile-rank"].files.keys()
    assert sum(c._files is not None for c in cards.values()) == len(
        {"pile-serve", *addons.closure(cards, "pile-serve")}
    )


def test_nothing_that_hands_words_to_a_model_and_a_base_that_installs_nothing(tmp_path):
    idf = tmp_path / "it"
    run(SHARE, "id", "--to", idf)
    base = ["policy", "--id", idf, "--org", "X", "--now", TS]
    for flag, name, why in (("--allow", "claude-code", "to an assistant"),
                            ("--allow", "mcp-lite", "to an assistant"),
                            ("--require", "local-model", "needs something listening"),
                            ("--require", "ripgrep", "needs nothing installed")):  # fmt: skip
        argv = [*base, "--to", tmp_path / f"{name}.json", flag, name]

        got = run(HERE / "addons.py", *argv)
        assert got.returncode == 2 and why in got.stderr, got.stderr
    got = run(
        HERE / "addons.py", *base, "--to", tmp_path / "rg.json", "--allow", "ripgrep"
    )
    assert got.returncode == 0


def test_local_first_is_the_default_and_the_admin_lets_one_through_with_a_reason(org):
    tmp, why = org["tmp"], "our assistant runs on the site's own model server"
    only_base = (
        tmp / "only-base.json"
    )  # nothing allowed: claude-code is let, not allowed
    only_base.write_text(json.dumps({"base": {"privacy": "x"}}))
    let = tmp / "let.json"
    let.write_text(json.dumps({"let": {"claude-code": why}}))
    argv = ["policy", "--id", org["idf"], "--org", "Test", "--now", TS, "--let", let]
    got = run(HERE / "addons.py", *argv, "--to", tmp / "p1.json", "--base", only_base)
    assert got.returncode == 2 and "not allowed" in got.stderr  # let, but not allowed
    got = run(
        HERE / "addons.py", *argv, "--to", tmp / "p2.json", "--allow", "claude-code"
    )
    assert got.returncode == 0, got.stderr
    let.write_text(json.dumps({"let": {"chats": why}}))
    got = run(HERE / "addons.py", *argv, "--to", tmp / "p3.json")
    assert got.returncode == 2 and "needs no --let" in got.stderr
    let.write_text(json.dumps({"let": {"claude-code": " "}}))
    got = run(
        HERE / "addons.py", *argv, "--to", tmp / "p4.json", "--allow", "claude-code"
    )
    assert got.returncode == 2 and "needs its reason" in got.stderr
    listed = ask(org, "list", pol=tmp / "p2.json").stdout
    assert f"let through by Test: {why}" in listed
    got = ask(org, "add", "claude-code", pol=tmp / "p2.json")
    assert got.returncode == 42 and "Not local" in got.stdout and why in got.stdout


def test_an_example_that_extends_itself_is_refused(org, tmp_path):
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    a.write_text(json.dumps({"extends": "b.json", "base": {"bank": "statements"}}))
    b.write_text(json.dumps({"extends": "a.json", "base": {"hours": "time"}}))
    got = run(HERE / "addons.py", "policy", "--to", tmp_path / "p.json", "--id", org["idf"],
              "--org", "X", "--base", a, "--now", TS)  # fmt: skip
    assert got.returncode == 2 and "a.json" in got.stderr
