"""The runtime's fast path: a reader the install holds brings files in, and
a question is the kernel's own bite, answered from the kept index."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import addons  # noqa: E402
from conftest import make_archive  # noqa: E402

KERNEL = addons.WILLOW / "kernel.py"
SHARE = addons.WILLOW / "adapters" / "stdlib" / "share" / "share.py"
TS = "2026-12-01T10:00:00Z"


def run(*argv) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *map(str, argv)], capture_output=True,
                          text=True, stdin=subprocess.DEVNULL)  # fmt: skip


@pytest.fixture
def org(tmp_path):
    """A policy allowing notes and mail, a box, notes added by its seal."""
    key = run(SHARE, "id", "--to", tmp_path / "it").stdout.split()[0]
    pol = tmp_path / "policy.json"
    run(HERE / "addons.py", "policy", "--to", pol, "--id", tmp_path / "it",
        "--org", "Test", "--now", TS)  # fmt: skip
    for d, f, text in (("files", "a.md", "# start\n"),
                       ("vault-a", "call.md", "# Call\n\nThe Harlow supplier ships the copper fittings in March.\n"),
                       ("vault-b", "budget.md", "# Budget\n\nThe Harlow fittings budget is four thousand.\n")):  # fmt: skip
        (tmp_path / d).mkdir()
        (tmp_path / d / f).write_text(text)
    box = tmp_path / "box"
    run(
        KERNEL,
        "init",
        "--box",
        box,
        "--pile",
        tmp_path / "files",
        "--key",
        tmp_path / "key",
    )
    run(
        HERE / "addons.py",
        "add",
        "notes",
        "--box",
        box,
        "--policy",
        pol,
        "--registrar",
        key,
    )
    subj = next(w for w in run(KERNEL, "out", "--box", box).stdout.split()
                if w.startswith("proposal:"))  # fmt: skip
    assert run(KERNEL, "seal", "--box", box, subj).returncode == 0
    return {"tmp": tmp_path, "box": box, "pol": pol, "key": key,
            "archive": make_archive(tmp_path / "nasa")}  # fmt: skip


def bring(org, reader, label, *froms):
    argv = ["bring", "--box", org["box"], "--policy", org["pol"], "--registrar", org["key"],
            "--reader", reader, "--as", label]  # fmt: skip
    for f in froms:
        argv += ["--from", org["tmp"] / f]
    return run(HERE / "runtime.py", *argv)


def test_brought_in_through_parallel_read_and_asked_as_the_kernel_answers(org):
    got = bring(org, "notes", "vaults", "vault-a", "vault-b")
    assert got.returncode == 0 and "through parallel-read" in got.stdout, got.stderr
    assert "rebuilt" in got.stdout
    q = "when does the Harlow supplier ship the copper fittings"
    fast = run(HERE / "runtime.py", "ask", "--box", org["box"], q)
    slow = run(KERNEL, "bite", "--box", org["box"], q)
    assert fast.returncode == slow.returncode == 0
    f, s = json.loads(fast.stdout), json.loads(slow.stdout)
    assert [x["id"] for x in f["served"]] == [x["id"] for x in s["served"]]
    assert f["served"][0]["where"].startswith("brought-in/notes-vaults/vault-a/")
    assert run(KERNEL, "verify", "--box", org["box"]).returncode == 0
    rows = [
        json.loads(r) for r in (org["box"] / "record.jsonl").read_text().splitlines()
    ]
    a, b = rows[-2], rows[-1]  # the runtime's bite row, then the kernel's
    assert a["kind"] == b["kind"] == "bite" and a["served"] == b["served"]
    assert set(a) == set(b)
    # an edit is seen by the next question: the index is kept current first
    (org["tmp"] / "files" / "a.md").write_text(
        "# start\n\nThe copper fittings ship from Harlow by the supplier late.\n"
    )
    again = json.loads(run(HERE / "runtime.py", "ask", "--box", org["box"], q).stdout)
    assert any(x["where"].startswith("a.md") for x in again["served"])


def test_the_same_bringing_again_is_a_re_mirror_and_another_is_refused(org):
    assert bring(org, "notes", "vaults", "vault-a", "vault-b").returncode == 0
    got = bring(org, "notes", "vaults", "vault-a", "vault-b")
    assert got.returncode == 0 and "current" in got.stdout
    got = bring(org, "notes", "vaults", "vault-a")
    assert got.returncode == 2 and "from another bringing" in got.stderr


def test_only_a_reader_the_install_holds_is_run(org):
    got = bring(org, "slack", "x", "vault-a")  # allowed, but not added
    assert got.returncode == 2 and "isn't a reader this install holds" in got.stderr
    assert not (org["tmp"] / "files" / "brought-in").exists()


def test_a_folder_the_box_reads_already_is_refused(org):
    got = bring(org, "notes", "self", "files")
    assert got.returncode == 2 and "in what the box reads already" in got.stderr


def card(path: Path, weights: Path | None, name="Site model") -> Path:
    import hashlib

    head = f"name: {name}\n"
    if weights is not None:
        data = weights.read_bytes()
        head += f"sha256: {hashlib.sha256(data).hexdigest()}\nbytes: {len(data)}\n"
    else:
        head += "model version: hosted-2026-11\n"
    path.write_text(f"<!-- willow-model\n{head}-->\n# {name}\n")
    return path


@pytest.fixture
def site(tmp_path):
    """A policy pinning one model and allowing in-process; a box."""
    key = run(SHARE, "id", "--to", tmp_path / "it").stdout.split()[0]
    weights = tmp_path / "site-model.gguf"
    weights.write_bytes(b"GGUF" + bytes(range(256)) * 64)
    pol = tmp_path / "policy.json"
    got = run(HERE / "addons.py", "policy", "--to", pol, "--id", tmp_path / "it",
              "--org", "Site", "--allow", "in-process,local-model",
              "--models", card(tmp_path / "site.md", weights), "--now", TS)  # fmt: skip
    assert got.returncode == 0 and "1 model," in got.stdout, got.stderr
    (tmp_path / "files").mkdir()
    (tmp_path / "files" / "a.md").write_text(
        "# Gate\n\nThe east gate sticks in the cold.\n"
    )
    box = tmp_path / "box"
    run(
        KERNEL,
        "init",
        "--box",
        box,
        "--pile",
        tmp_path / "files",
        "--key",
        tmp_path / "key",
    )
    return {"tmp": tmp_path, "box": box, "pol": pol, "key": key, "weights": weights}


def suggest(site, weights, q="why does the east gate stick"):
    return run(HERE / "runtime.py", "suggest", "--box", site["box"], "--policy", site["pol"],
               "--registrar", site["key"], "--weights", weights, q)  # fmt: skip


def test_a_model_runs_only_when_added_and_only_on_pinned_weights(site):
    got = suggest(site, site["weights"])
    assert got.returncode == 2 and "in-process isn't in this install" in got.stderr
    run(HERE / "addons.py", "add", "in-process", "--box", site["box"], "--policy",
        site["pol"], "--registrar", site["key"])  # fmt: skip
    subj = next(w for w in run(KERNEL, "out", "--box", site["box"]).stdout.split()
                if w.startswith("proposal:"))  # fmt: skip
    assert run(KERNEL, "seal", "--box", site["box"], subj).returncode == 0
    other = site["tmp"] / "other.gguf"
    other.write_bytes(b"GGUF" + bytes(255 - i for i in range(256)) * 64)  # same size
    got = suggest(site, other)
    assert got.returncode == 2 and "isn't a model the policy pins" in got.stderr
    got = suggest(site, site["weights"])  # past the gate: in-process itself answers
    assert "isn't a model the policy pins" not in got.stderr
    assert "llama" in got.stderr or got.returncode in (0, 42), got.stderr
    kept = json.loads((site["box"].parent / "box.runtime" / "weights.json").read_text())
    assert str(site["weights"].resolve()) in kept
    # the same bytes' size, other bytes in them: seen, though its size didn't move
    site["weights"].write_bytes(other.read_bytes())
    got = suggest(site, site["weights"])
    assert got.returncode == 2 and "isn't a model the policy pins" in got.stderr


def test_a_model_with_no_weights_to_hash_is_not_pinned(tmp_path):
    run(SHARE, "id", "--to", tmp_path / "it")
    got = run(HERE / "addons.py", "policy", "--to", tmp_path / "p.json", "--id", tmp_path / "it",
              "--org", "X", "--models", card(tmp_path / "h.md", None))  # fmt: skip
    assert got.returncode == 2 and "names no weights file" in got.stderr


def test_ask_withholds_through_privacy_and_answers_only_a_checked_install(org):
    q = "when does the Harlow supplier ship the copper fittings"
    got = run(HERE / "runtime.py", "ask", "--box", org["box"], q)
    assert got.returncode == 2 and "isn't an install yet" in got.stderr
    (org["tmp"] / "vault-a" / "call.md").write_text(
        "# Call\n\nThe Harlow supplier ships the copper fittings in March; "
        "call 555-201-3344.\n"
    )
    assert bring(org, "notes", "vaults", "vault-a").returncode == 0
    doc = json.loads(run(HERE / "runtime.py", "ask", "--box", org["box"], q).stdout)
    assert doc["withheld"] == {"phone": 1}
    assert "[withheld: phone]" in doc["served"][0]["text"]
    assert "555-201-3344" not in json.dumps(doc)
    # the base changed under its pin: a policy, signed, whose privacy pin differs
    seed, _ = addons.registry.signer(org["tmp"] / "it")
    pol = json.loads(org["pol"].read_text())
    first = next(iter(pol["required"]["privacy"]))
    pol["required"]["privacy"][first] = "0" * 64
    pol["sig"] = addons.ed25519.sign(seed, addons.policy_part(pol)).hex()
    org["pol"].write_text(json.dumps(pol))
    got = run(HERE / "runtime.py", "ask", "--box", org["box"], q)
    assert got.returncode == 2 and "the base doesn't hold: privacy" in got.stderr


def test_an_install_keeps_its_registrar(org):
    assert bring(org, "notes", "vaults", "vault-a").returncode == 0
    other = run(SHARE, "id", "--to", org["tmp"] / "other").stdout.split()[0]
    pol = org["tmp"] / "other-policy.json"
    run(HERE / "addons.py", "policy", "--to", pol, "--id", org["tmp"] / "other",
        "--org", "Other", "--now", TS)  # fmt: skip
    got = run(HERE / "runtime.py", "bring", "--box", org["box"], "--policy", pol,
              "--registrar", other, "--reader", "notes", "--as", "b",
              "--from", org["tmp"] / "vault-b")  # fmt: skip
    assert got.returncode == 2 and "another registrar" in got.stderr


def test_start_makes_an_install_from_the_policy_and_bring_needs_it_no_more(org):
    tmp = org["tmp"]
    (tmp / "kept").mkdir()
    (tmp / "kept" / "desk.md").write_text(
        "# Desk\n\nThe branch audit filing is due 2026-12-20.\n"
    )
    start = ["start", "--policy", org["pol"], "--registrar", org["key"],
             "--archive", org["archive"]]  # fmt: skip
    got = run(HERE / "runtime.py", *start, "--box", tmp / "sam", "--key", tmp / "sam.key",
              "--from", f"kept={tmp / 'kept'}")  # fmt: skip
    assert got.returncode == 2 and "--from is refused for now" in got.stderr
    assert not any(
        (tmp / n).exists() for n in ("sam", "sam.key", "sam-files", "sam-id")
    )
    got = run(HERE / "runtime.py", *start, "--box", tmp / "sam", "--key", tmp / "sam.key",
              "--pile", tmp / "kept")  # fmt: skip
    assert got.returncode == 0, got.stderr
    assert "all holding" in got.stdout and "--reader web-pages" in got.stdout
    assert (tmp / "sam.key").is_file() and not (tmp / "sam-files").exists()
    assert oct((tmp / "sam-words.txt").stat().st_mode)[-3:] == "600"
    assert oct((tmp / "sam-id").stat().st_mode)[-3:] == "600"
    q = "when is the branch audit filing due"
    doc = json.loads(run(HERE / "runtime.py", "ask", "--box", tmp / "sam", q).stdout)
    assert doc["served"][0]["where"].startswith("desk.md")  # read where it is kept
    (tmp / "inbox").mkdir()
    (tmp / "inbox" / "flyer.json").write_text(json.dumps(
        {"rally": "Larkfield Ramble", "moved": "The branch audit moved to January."}))  # fmt: skip
    got = run(HERE / "runtime.py", "bring", "--box", tmp / "sam", "--reader", "json-paths",
              "--as", "inbox", "--from", tmp / "inbox")  # fmt: skip
    assert got.returncode == 0, got.stderr  # the policy and registrar from the install
    got = run(HERE / "runtime.py", "bring", "--box", tmp / "sam", "--reader", "notes",
              "--as", "v", "--from", tmp / "vault-a")  # fmt: skip
    assert got.returncode == 2 and "isn't a reader this install holds" in got.stderr
    for argv, why in (([*start, "--box", tmp / "sam", "--key", tmp / "k2"], "there already"),
                      ([*start, "--box", tmp / "new", "--key", tmp / "sam.key"], "new key")):  # fmt: skip
        got = run(HERE / "runtime.py", *argv)
        assert got.returncode == 2 and why in got.stderr


def test_a_refused_start_leaves_nothing(org):
    tmp = org["tmp"]
    got = run(HERE / "runtime.py", "start", "--policy", org["pol"], "--registrar", org["key"],
              "--archive", org["archive"],
              "--box", tmp / "x", "--key", tmp / "x.key", "--words", tmp / "nowhere.txt")  # fmt: skip
    assert got.returncode == 2
    assert not any((tmp / n).exists() for n in ("x", "x.key", "x-files", "x-words.txt"))


def seal_an_answer(box: Path, question: str, data: str) -> str:
    """The person's own answer, from their own files, sealed: played through
    the kernel's bite, propose and seal, as the scene plays it."""
    bite = json.loads(run(KERNEL, "bite", "--box", box, question).stdout)
    sug = box.parent / "suggestion.jsonl"
    sug.write_text(json.dumps({"path": "answer.md", "data": data, "claim": "the file",
                               "cites": [bite["served"][0]["id"]]}) + "\n")  # fmt: skip
    out = run(KERNEL, "propose", "--box", box, "--file", sug).stdout
    subj = out.split()[1]
    assert run(KERNEL, "seal", "--box", box, subj).returncode == 0
    return subj


def test_receive_checks_the_package_and_whose_keys_signed_it(org):
    tmp, reg = org["tmp"], org["tmp"] / "registry.jsonl"
    assert run(HERE / "registry.py", "open", "--to", reg, "--id", tmp / "it",
               "--org", "Test").returncode == 0  # fmt: skip
    people = {}
    for who in ("ines", "walt", "mallory"):
        (tmp / f"{who}-kept").mkdir()
        (tmp / f"{who}-kept" / "calls.md").write_text(
            "# Calls\n\nDella Johnson reported the roof leak on 2026-03-06.\n"
        )
        got = run(HERE / "runtime.py", "start", "--box", tmp / who, "--key", tmp / f"{who}.key",
                  "--archive", org["archive"],
                  "--policy", org["pol"], "--registrar", org["key"], "--registry", reg,
                  "--pile", tmp / f"{who}-kept")  # fmt: skip
        assert got.returncode == 0, got.stderr
        people[who] = got.stdout.split("by your name:")[1].split()[0]
    for who in ("ines", "walt"):
        assert run(HERE / "registry.py", "add", "--reg", reg, "--id", tmp / "it", "--name",
                   who.title(), "--key", people[who]).returncode == 0  # fmt: skip
    q = "when did Della Johnson report the roof leak"
    share = addons.WILLOW / "adapters" / "stdlib" / "share" / "share.py"
    for who in ("ines", "mallory"):
        subj = seal_an_answer(tmp / who, q, "On 2026-03-06.")
        assert run(share, "send", "--box", tmp / who, "--id", tmp / f"{who}-id", "--answer",
                   subj, "--for", people["walt"], "--to", tmp / f"{who}.pkg").returncode == 0  # fmt: skip
    got = run(
        HERE / "runtime.py",
        "receive",
        "--box",
        tmp / "walt",
        "--package",
        tmp / "ines.pkg",
    )
    assert got.returncode == 0 and "good" in got.stdout and "Ines" in got.stdout, (
        got.stdout
    )
    got = run(
        HERE / "runtime.py",
        "receive",
        "--box",
        tmp / "walt",
        "--package",
        tmp / "mallory.pkg",
    )
    assert got.returncode == 42 and "not registered" in got.stdout
    assert run(HERE / "registry.py", "revoke", "--reg", reg, "--id", tmp / "it", "--name",
               "Ines", "--why", "left the firm").returncode == 0  # fmt: skip
    got = run(
        HERE / "runtime.py",
        "receive",
        "--box",
        tmp / "walt",
        "--package",
        tmp / "ines.pkg",
    )
    assert got.returncode == 42 and "revoked" in got.stdout
    assert run(KERNEL, "verify", "--box", tmp / "walt").returncode == 0


def test_a_reader_takes_only_the_options_its_card_names(org):
    for bad, why in (
        ("--nonsense", "names no such option"),
        ("--to", "bring says where"),
    ):
        argv = ["bring", "--box", org["box"], "--policy", org["pol"], "--registrar", org["key"],
                "--reader", "notes", "--as", "y", "--from", org["tmp"] / "vault-b", "--option", bad]  # fmt: skip
        got = run(HERE / "runtime.py", *argv)
        assert got.returncode == 2 and why in got.stderr, got.stderr
    t = org["tmp"]
    pol = t / "git-policy.json"
    run(HERE / "addons.py", "policy", "--to", pol, "--id", t / "it", "--org", "Git",
        "--require", "git-history", "--now", TS)  # fmt: skip
    repo = t / "repo"
    repo.mkdir()
    (repo / "limit.txt").write_text("retries 3\n")
    for argv in (["init", "-q"], ["add", "."],
                 ["-c", "user.name=T", "-c", "user.email=t@example.invalid", "commit", "-qm",
                  "raise the retry limit"]):  # fmt: skip
        subprocess.run(["git", "-C", repo, *argv], check=True)
    (t / "gfiles").mkdir()
    run(
        KERNEL, "init", "--box", t / "gbox", "--pile", t / "gfiles", "--key", t / "gkey"
    )
    got = run(HERE / "runtime.py", "bring", "--box", t / "gbox", "--policy", pol,
              "--registrar", org["key"], "--reader", "git-history", "--as", "log",
              "--from", repo, "--option", "--messages")  # fmt: skip
    assert got.returncode == 0, got.stderr
    (made,) = (t / "gfiles" / "brought-in" / "git-history-log" / "repo").iterdir()
    text = made.read_text()
    assert "raise the retry limit" in text and "diff --git" not in text
    rows = json.loads((t / "gbox.runtime" / "brought-in.json").read_text())
    assert rows[-1]["options"] == ["--messages"]


def test_run_runs_what_the_install_holds_through_privacy(org):
    box = org["box"]
    got = run(HERE / "runtime.py", "run", "--box", box, "first-mention", "Harlow")
    assert got.returncode == 2 and "isn't an install yet" in got.stderr
    (org["tmp"] / "vault-a" / "call.md").write_text(
        "# Call\n\nTODO ring the Harlow supplier on 555-201-3344 about the fittings.\n"
    )
    assert bring(org, "notes", "vaults", "vault-a").returncode == 0
    got = run(HERE / "runtime.py", "run", "--box", box, "first-mention", "Harlow")
    assert got.returncode == 0 and "ring the Harlow supplier" in got.stdout, got.stderr
    assert "555-201-3344" not in got.stdout + got.stderr
    assert (
        "[withheld: phone]" in got.stdout
        and "withheld by privacy: 1 phone" in got.stderr
    )
    # a verb first: --box goes after it, and the add-on writes its own row
    got = run(HERE / "runtime.py", "run", "--box", box, "tip-pin", "pin",
              "--to", org["tmp"] / "tip.json")  # fmt: skip
    assert got.returncode == 0 and (org["tmp"] / "tip.json").is_file(), got.stderr
    assert run(KERNEL, "verify", "--box", box).returncode == 0
    for argv, why in ((["notes"], "reads files in"), (["slack"], "isn't an add-on this install holds"),
                      (["people", "--box", org["tmp"]], "the install's own")):  # fmt: skip
        got = run(HERE / "runtime.py", "run", "--box", box, *argv)
        assert got.returncode == 2 and why in got.stderr, got.stderr


def test_each_passage_says_the_question_words_it_lacks(org):
    assert bring(org, "notes", "vaults", "vault-a", "vault-b").returncode == 0

    def ask(q):
        return json.loads(
            run(HERE / "runtime.py", "ask", "--box", org["box"], q).stdout
        )

    doc = ask("when does the Harlow supplier ship the copper fittings")
    assert doc["served"][0]["lacks"] == []
    # two of three content words held: served, as the kernel serves it, and the miss said
    doc = ask("does Harlow ship brass")
    assert doc["state"] == "populated"
    assert all(s["lacks"] == ["brass"] for s in doc["served"]), doc["served"]
    slow = json.loads(
        run(KERNEL, "bite", "--box", org["box"], "does Harlow ship brass").stdout
    )
    assert [s["id"] for s in doc["served"]] == [s["id"] for s in slow["served"]]
