"""The Squirrel as an osier house: its export mirrored into a keeper's box,
the tree a person a passage, the stash and the journal beside it, and
Jeles's voice and the family's questions signed into the policy."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import APP, OSIER, RUNTIME, addons, ask, run  # noqa: E402


def test_the_house_is_signed_in_with_jeles_and_the_questions(keeper):
    house = json.loads(keeper["pol"].read_text())["house"]
    assert house["mirror"]["into"] == "squirrel"
    assert house["voice"]["text"] == (RUNTIME / "personas" / "jeles.md").read_text()
    assert house["questions"]["text"] == (RUNTIME / "questions.txt").read_text()
    assert "never ask about a living person" in house["interviewer"]


def test_start_mirrors_the_tree_the_stash_and_the_journal(keeper):
    mirror = keeper["box"].with_name("keeper-files") / "squirrel"
    tree = (mirror / "tree" / "tree.ged.txt").read_text()
    assert "Hazel Acorn (@I1@): born 1902 in Cedar Grove" in tree
    assert "father Alder Acorn (@I2@); mother Fern Nutkin (@I3@)" in tree
    persons = (mirror / "tables" / "persons.jsonl.txt").read_text()
    # json-paths leaves out keys most records share (Willow's rule), so a row
    # is its values: the tree's paragraph is where "born" and "father" are said
    assert "Hazel Acorn\n1902\nCedar Grove" in persons
    assert "biscuit tin" in (mirror / "tables" / "fragments.jsonl.txt").read_text()
    assert "kept bees" in (mirror / "journal" / "Squirrel.md.txt").read_text()
    assert "all holding" in keeper["out"]


def test_ask_answers_from_the_tree_the_stash_and_the_journal(keeper):
    doc = ask(keeper, "Hazel Acorn father mother")
    assert any("father Alder Acorn" in s["text"] for s in doc["served"]), doc
    doc = ask(keeper, "Hazel bees schoolhouse")
    assert any("kept bees" in s["text"] for s in doc["served"])
    doc = ask(keeper, "biscuit tin letters")
    assert any("biscuit tin" in s["text"] for s in doc["served"]), "the stash"


def test_a_family_with_no_journal_yet_still_starts(keeper, tmp_path):
    from conftest import export

    archive = export(tmp_path / "new")
    assert not any((archive / "journal").iterdir())
    got = run(OSIER / "runtime.py", "start", "--box", tmp_path / "b", "--key", tmp_path / "k",
              "--archive", archive, "--policy", keeper["pol"],
              "--registrar", keeper["key"])  # fmt: skip
    assert got.returncode == 0, got.stderr
    assert "the mirror: markdown found nothing" in got.stdout


def test_what_isnt_the_squirrel_s_export_is_refused(keeper, tmp_path):
    got = run(OSIER / "runtime.py", "start", "--box", tmp_path / "b", "--key", tmp_path / "k",
              "--archive", tmp_path, "--policy", keeper["pol"],
              "--registrar", keeper["key"])  # fmt: skip
    assert got.returncode == 2 and "isn't The Acorns's archive: no tree" in got.stderr


def test_the_questions_are_memoir_s_and_every_reason_is_a_sentence():
    text = (RUNTIME / "questions.txt").read_text()
    asked = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
    assert len(asked) == len(set(asked)) and all(ln[-1] in "?." for ln in asked)
    doc = json.loads((RUNTIME / "squirrel.json").read_text())
    for part in ("base", "allow"):
        assert all(r.strip().endswith(".") for r in doc[part].values())
    assert not set(doc["base"]) & set(doc["allow"])
    assert re.match(
        r"^[0-9a-f]{40}$",
        json.loads((RUNTIME / "osier.pin.json").read_text())["commit"],
    )


def test_a_living_cousin_is_named_and_nothing_more(keeper):
    mirror = keeper["box"].with_name("keeper-files") / "squirrel"
    tree = (mirror / "tree" / "tree.ged.txt").read_text()
    (juniper,) = [ln for ln in tree.split("\n\n") if ln.startswith("Juniper Acorn")]
    assert "born" not in juniper and "1926" not in tree
    assert "1926" not in (mirror / "tables" / "persons.jsonl.txt").read_text()
    doc = ask(keeper, "Juniper Acorn born 1926")
    assert not any("1926" in s["text"] for s in doc["served"]), doc


def test_an_elder_s_words_come_in_only_by_their_grant_and_after_their_death(keeper):
    from conftest import addons

    kernel = addons.WILLOW / "kernel.py"
    consent = (
        addons.WILLOW
        / "adapters"
        / "stdlib"
        / "consent-register"
        / "consent_register.py"
    )
    gran = keeper["tmp"] / "stories" / "gran"
    gran.mkdir(parents=True)
    (gran / "2026-12-05-the-farm.md").write_text(
        "# What happened to the farm?\n\nThe farm was sold in 1931, the year the creek flooded.\n"
    )
    box = keeper["box"]
    got = run(OSIER / "runtime.py", "bring", "--box", box, "--reader", "markdown",
              "--as", "narrators", "--from", gran)  # fmt: skip
    assert got.returncode == 42, got.stderr
    assert (
        "held back  brought-in/markdown-narrators/gran: no standing grant" in got.stdout
    )
    doc = ask(keeper, "farm sold creek flooded")
    assert not any("creek flooded" in s["text"] for s in doc.get("served", []))

    # "not while I'm alive": kept, and shown only once her death is sealed
    got = run(consent, "grant", "--box", box, "--narrator", "Gran Acorn", "--files",
              "brought-in/markdown-narrators/gran", "--may", "named",
              "--held-by", "The Acorns", "--after", "death")  # fmt: skip
    assert (
        run(
            kernel, "seal", "--box", box, re.search(r"proposal:\S+", got.stdout)[0]
        ).returncode
        == 0
    )
    got = run(OSIER / "runtime.py", "refresh", "--box", box)
    assert "Gran Acorn's grant waits on their death" in got.stdout
    assert not any(
        "creek flooded" in s["text"]
        for s in ask(keeper, "farm sold creek flooded").get("served", [])
    )

    got = run(consent, "died", "--box", box, "--person", "Gran Acorn", "--on", "2026-12-04",
              "--said-by", "the keeper")  # fmt: skip
    assert (
        run(
            kernel, "seal", "--box", box, re.search(r"proposal:\S+", got.stdout)[0]
        ).returncode
        == 0
    )
    got = run(OSIER / "runtime.py", "refresh", "--box", box)
    assert got.returncode == 0, got.stdout + got.stderr
    doc = ask(keeper, "farm sold creek flooded")
    assert any("creek flooded" in s["text"] for s in doc.get("served", [])), doc


def test_a_story_naming_a_cousin_waits_on_the_cousin_s_say(keeper):
    from conftest import addons

    kernel = addons.WILLOW / "kernel.py"
    consent = addons.WILLOW / "adapters/stdlib/consent-register/consent_register.py"
    gran = keeper["tmp"] / "stories" / "gran"
    gran.mkdir(parents=True)
    (gran / "2026-12-05-the-well.md").write_text(
        "# Who dug the well?\n\nTobias said he dug the well by the orchard. "
        "Everyone thanked Tobias.\n"
    )
    box, folder = keeper["box"], "brought-in/markdown-narrators/gran"

    def sealed(*argv):
        got = run(consent, *argv, "--box", box)
        assert got.returncode == 42, got.stderr
        subj = re.search(r"proposal:\S+", got.stdout)[0]
        assert run(kernel, "seal", "--box", box, subj).returncode == 0

    run(OSIER / "runtime.py", "bring", "--box", box, "--reader", "markdown",
        "--as", "narrators", "--from", gran)  # fmt: skip
    sealed("grant", "--narrator", "Gran Acorn", "--files", folder, "--may", "named",
           "--held-by", "The Acorns")  # fmt: skip
    got = run(OSIER / "runtime.py", "refresh", "--box", box)
    assert "it names Tobias, who hasn't had their say" in got.stdout
    doc = ask(keeper, "dug the well by the orchard")
    assert not any("orchard" in s["text"] for s in doc.get("served", []))

    # a living cousin says yes for himself, by name
    sealed("grant", "--narrator", "Tobias", "--files", folder, "--may", "named",
           "--held-by", "The Acorns", "--as", "subject")  # fmt: skip
    got = run(OSIER / "runtime.py", "refresh", "--box", box)
    assert got.returncode == 0, got.stdout + got.stderr
    doc = ask(keeper, "dug the well by the orchard")
    assert any("orchard" in s["text"] for s in doc.get("served", [])), doc


LIST = """
import db, sap.core.gate as g
from responder.commands.gedcom import cmd_export_known
c = db.get_connection()
with g.actor("journal"):
    print(cmd_export_known(c, []))
db.release_connection(c)
"""


def test_the_tree_lists_the_family_and_a_story_waits_on_whoever_it_names(keeper):
    from conftest import addons, squirrel_env

    kernel = addons.WILLOW / "kernel.py"
    consent = addons.WILLOW / "adapters/stdlib/consent-register/consent_register.py"
    gran = keeper["tmp"] / "stories" / "gran"
    gran.mkdir(parents=True)
    (gran / "2026-12-05-summers.md").write_text(
        "# Where did you go in summer?\n\nWe went to see Hazel and Juniper every summer.\n"
    )
    box, folder = keeper["box"], "brought-in/markdown-narrators/gran"

    def sealed(said):
        for subj in re.findall(r"proposal:[0-9a-f]{64}", said):
            assert run(kernel, "seal", "--box", box, subj).returncode == 0

    run(OSIER / "runtime.py", "bring", "--box", box, "--reader", "markdown",
        "--as", "narrators", "--from", gran)  # fmt: skip
    got = run(consent, "grant", "--box", box, "--narrator", "Gran Acorn", "--files",
              folder, "--may", "named", "--held-by", "The Acorns")  # fmt: skip
    sealed(got.stdout)
    got = run(OSIER / "runtime.py", "refresh", "--box", box)
    assert "0 held back" in got.stdout, "the people add-on finds no one here"

    env = {
        **squirrel_env(keeper["tmp"]),
        "SQUIRREL_EXPORT_DIR": str(keeper["tmp"] / "out"),
    }
    got = run("-c", LIST, env=env, cwd=APP)
    assert got.returncode == 0, got.stderr
    (family,) = (keeper["tmp"] / "out").glob("squirrel_known_*.txt")
    # Hazel was born in 1902, past the line; Juniper in 1926, no death kept
    assert "Hazel Acorn; Hazel; born 1902" in family.read_text()
    assert "Juniper Acorn; Juniper\n" in family.read_text()
    got = run(consent, "known", "--box", box, "--from", family, "--said-by", "the tree")
    assert got.returncode == 42, got.stderr
    sealed(got.stdout)  # the keeper's own seal, each listing
    got = run(OSIER / "runtime.py", "refresh", "--box", box)
    assert "it names Juniper Acorn, who hasn't had their say" in got.stdout
    assert "Hazel Acorn" not in got.stdout, "born 110 years back: she has died"
    doc = ask(keeper, "went to see Hazel every summer")
    assert not any("every summer" in s["text"] for s in doc.get("served", []))

    got = run(consent, "died", "--box", box, "--person", "Juniper Acorn", "--on",
              "2025-01-01", "--said-by", "the tree")  # fmt: skip
    sealed(got.stdout)
    assert run(OSIER / "runtime.py", "refresh", "--box", box).returncode == 0
    doc = ask(keeper, "went to see Hazel every summer")
    assert any("every summer" in s["text"] for s in doc.get("served", [])), doc


def test_what_the_keeper_drops_in_becomes_an_elder_s_questions_on_their_seal(keeper):
    """A letter and a photo dropped in beside the export: interview-prep drafts
    from them and the tree, nothing is asked until the keeper seals the list,
    and then its new questions join the Squirrel's at the end."""
    tmp, kernel = keeper["tmp"], addons.WILLOW / "kernel.py"
    drop = tmp / "dropped"
    drop.mkdir()
    (drop / "letter.md").write_text(
        "Mother wrote from Millbrook, KS in the spring.\nOtis said the well ran dry.\n"
    )
    (drop / "wedding.jpg").write_bytes(b"\xff\xd8\xff\xe0\x00\x10JFIF\x00")
    box = tmp / "boxes" / "elder"
    got = run(OSIER / "runtime.py", "start", "--box", box, "--key", tmp / "e.key",
              "--archive", keeper["archive"], "--policy", keeper["pol"], "--registrar",
              keeper["key"], "--from", f"dropped={drop}")  # fmt: skip
    assert got.returncode == 0, got.stderr
    folder = tmp / "elder-story"
    folder.mkdir()
    iv = ("interview", "ask", "--box", box, "--to", folder)
    assert run(OSIER / "runtime.py", *iv).returncode == 42
    house = (folder / "questions.txt").read_text()

    prep = (OSIER / "runtime.py", "run", "--box", box, "interview-prep")
    draft = tmp / "draft.txt"
    got = run(*prep, "draft", "--narrator", "Aunt Fern", "--to", draft)
    assert got.returncode == 0, got.stderr
    # the keeper cuts what isn't a person, and seals their own list
    text = draft.read_text()
    cut = "# from: squirrel/tree/tree.ged.txt:1\nWhat can you tell me about Mother?\n\n"
    assert text.count(cut) == 1, text
    draft.write_text(text.replace(cut, ""))
    got = run(*prep, "propose", "--narrator", "Aunt Fern", "--from", draft)
    assert got.returncode == 42, got.stderr
    subj = next(w for w in got.stdout.split() if w.startswith("proposal:"))
    written = box / "written" / "interview-prep" / "aunt-fern" / "questions.txt"
    got = run(OSIER / "runtime.py", *iv, "--questions", written)
    assert got.returncode == 2, "not asked before the keeper's seal"
    assert run(kernel, "seal", "--box", box, subj).returncode == 0

    got = run(OSIER / "runtime.py", *iv, "--questions", written)
    assert got.returncode == 42, got.stderr
    assert "10 added from the sealed list" in got.stdout
    assert written.read_text() == draft.read_text(), "what they sealed, word for word"
    now = (folder / "questions.txt").read_text()
    assert now.startswith(house.rstrip("\n")), "the Squirrel's own list stays as it was"
    assert now.count("every:") == 1
    assert now.split("# added from the list sealed in aunt-fern\n")[1].splitlines() == [
        "Tell me about this photo, dropped/wedding.jpg: who is in it, where, and when?",
        "What do you remember of Cedar Grove?",
        "What do you remember of Tamarack County?",
        "What do you remember of Old Grove?",
        "What do you remember of Birchbank?",
        "What do you remember of Maple Hollow?",
        "What do you remember of Millbrook?",
        "What can you tell me about Hazel?",
        "What can you tell me about Otis?",
        "Are Hazel Acorn and Hazel one person, or more than one?",
    ]


def test_names_that_may_be_one_person_become_the_keeper_s_sealed_listing(keeper):
    """fuzzy-people finds Fern, Aunt Fern and Fern Nutkin, and Hazel and
    Hazel Acorn; the file it writes is consent-register's, and once the
    keeper seals the listing it is not suggested again."""
    box, tmp, kernel = keeper["box"], keeper["tmp"], addons.WILLOW / "kernel.py"
    rt = (OSIER / "runtime.py", "run", "--box", box)
    got = run(*rt, "fuzzy-people", "find", "--to", tmp / "known.txt")
    assert got.returncode == 0, got.stderr
    assert [ln for ln in got.stdout.splitlines() if ln.startswith("maybe one")] == [
        "maybe one  Fern Nutkin; Fern; Aunt Fern",
        "maybe one  Hazel Acorn; Hazel",
    ]
    listed = [ln for ln in (tmp / "known.txt").read_text().splitlines()
              if ln and not ln.startswith("#")]  # fmt: skip
    assert listed == ["Fern Nutkin; Fern; Aunt Fern", "Hazel Acorn; Hazel"]
    got = run(*rt, "consent-register", "known", "--from", tmp / "known.txt",
              "--said-by", "the keeper")  # fmt: skip
    assert got.returncode == 42, got.stderr
    for subj in re.findall(r"proposal:[0-9a-f]{64}", got.stdout):
        assert run(kernel, "seal", "--box", box, subj).returncode == 0
    got = run(*rt, "fuzzy-people", "find")
    assert got.returncode == 42 and "nothing to suggest" in got.stderr


TALK = """[00:00:03] [SPEAKER_00]: Who was the oldest person you knew as a child, and what did you call them?
[00:00:09] [SPEAKER_01]: My great-aunt. We called her Old Moss, and she kept bees behind the mill.
[00:01:12] [SPEAKER_00]: What do you remember of their house?
[00:01:15] [SPEAKER_01]: The smell of wax, and a clock that ran ten minutes fast.
"""


def test_a_recorded_interview_comes_in_as_the_elder_s_words_alone(keeper):
    """A transcript of Gran's interview, its speakers as WhisperX labels
    them: turns names the interviewer by the family's own questions, Gran's
    label by her name (as "Narrator" it would be one more person the story
    names, held back for their say), and --only keeps her words; they come
    in by her grant, the questions put to her never."""
    kernel = addons.WILLOW / "kernel.py"
    consent = addons.WILLOW / "adapters/stdlib/consent-register/consent_register.py"
    gran = keeper["tmp"] / "recorded" / "gran"
    gran.mkdir(parents=True)
    (gran / "2026-12-06-old-moss.txt").write_text(TALK)
    box, folder = keeper["box"], "brought-in/turns-narrators/gran"
    got = run(OSIER / "runtime.py", "bring", "--box", box, "--reader", "turns",
              "--as", "narrators", "--from", gran,
              "--option", "--questions", "--option", RUNTIME / "questions.txt",
              "--option", "--as", "--option", "SPEAKER_01=Gran Acorn",
              "--option", "--only", "--option", "Gran Acorn")  # fmt: skip
    assert "held back" in got.stdout and "no standing grant" in got.stdout, got.stderr
    doc = ask(keeper, "Old Moss kept bees behind the mill")
    assert not any("Old Moss" in s["text"] for s in doc.get("served", []))

    got = run(consent, "grant", "--box", box, "--narrator", "Gran Acorn", "--files",
              folder, "--may", "named", "--held-by", "The Acorns")  # fmt: skip
    subj = re.search(r"proposal:[0-9a-f]{64}", got.stdout)[0]
    assert run(kernel, "seal", "--box", box, subj).returncode == 0
    got = run(OSIER / "runtime.py", "refresh", "--box", box)
    assert got.returncode == 0, got.stdout + got.stderr
    doc = ask(keeper, "Old Moss kept bees behind the mill")
    (said,) = [s for s in doc["served"] if "Old Moss" in s["text"]]
    assert said["where"].startswith(folder + "/2026-12-06-old-moss.txt.txt:")
    mirrored = box.with_name("keeper-files") / folder / "2026-12-06-old-moss.txt.txt"
    assert mirrored.read_text() == (
        "00:00:09  Gran Acorn: My great-aunt. We called her Old Moss, and she kept bees behind the mill.\n"
        "00:01:15  Gran Acorn: The smell of wax, and a clock that ran ten minutes fast.\n"
    )
