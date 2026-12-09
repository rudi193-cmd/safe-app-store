"""kitchen-pudding as an osier house: a family's recipes mirrored in with
each correction beside its original, mirrored again as the keeper cooks and
corrects, asked, printed for a relative to keep, a share identity for
sending to relatives, and Hob putting the cook's hands into words."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import HERE, OSIER, Ingredient, Recipe, addons, rt, run  # noqa: E402

SAID = ("Gran's bread. You pour the buttermilk in until it stops looking "
        "floury, and you never knead it.")  # fmt: skip


def served(keeper, question: str) -> list[str]:
    got = rt("ask", "--box", keeper["box"], question)
    assert got.returncode == 0, got.stderr
    return [s["text"] for s in json.loads(got.stdout)["served"]]


def test_the_house_is_signed_in_with_hob_and_the_cook_s_questions(keeper):
    house = json.loads(keeper["pol"].read_text())["house"]
    assert house["mirror"]["needs"] == ["recipes"]
    assert house["voice"]["text"] == (HERE / "personas" / "hob.md").read_text()
    assert house["questions"]["text"] == (HERE / "questions.txt").read_text()
    assert "never suggest a quantity" in house["interviewer"]


def test_the_original_and_its_correction_both_come_in(keeper):
    m = keeper["box"].with_name("jo-files") / "kitchen" / "recipes"
    assert sorted(p.name for p in m.iterdir()) == [
        "gran-bread.corrections.jsonl.txt", "gran-bread.json.txt"]  # fmt: skip
    assert any(
        "card says 'some'" in t for t in served(keeper, "Gran Ottley soda bread")
    )


def test_a_correction_names_its_ingredient_by_place_and_ask_says_so(keeper):
    # the log says "index: 2", not "salt": ask serves it and says what it
    # lacks, until a reader replays the log over its recipe (README, Not yet)
    got = rt("ask", "--box", keeper["box"], "who corrected the salt, Aunt Mae?")
    fix = next(s for s in json.loads(got.stdout)["served"] if "Aunt Mae" in s["text"])
    assert "index: 2" in fix["text"] and "salt" in fix["lacks"]


def test_a_recipe_written_and_one_corrected_come_in_at_refresh(keeper):
    store = keeper["store"]
    store.add(Recipe(id="mae-stew", title="Aunt Mae's barley stew",
                     ingredients=(Ingredient("barley", "1", "cup", "measured"),),
                     steps=("simmer till the barley splits",)))  # fmt: skip
    store.correct("gran-bread", 1, "provenance", "measured", "weighed it at last")
    got = rt("refresh", "--box", keeper["box"])
    assert got.returncode == 0 and "1 new, 1 changed, 0 gone" in got.stdout, got.stdout
    assert any("barley splits" in t for t in served(keeper, "barley stew"))
    assert sorted(p.name for p in keeper["folder"].rglob("*") if p.is_file()) == [
        "gran-bread.corrections.jsonl", "gran-bread.json", "mae-stew.json"]  # fmt: skip


def test_a_page_a_relative_can_keep(keeper):
    page = keeper["tmp"] / "bread.html"
    got = rt(
        "run", "--box", keeper["box"], "print", "--to", page, "Gran Ottley soda bread"
    )
    assert got.returncode == 0, got.stdout + got.stderr
    assert "Gran Ottley" in page.read_text()


def test_start_gives_a_share_identity_for_sending_to_relatives(keeper):
    assert "your share identity is" in keeper["out"]
    assert keeper["box"].with_name("jo-id").exists()


def test_hob_asks_what_the_cook_s_hands_know(keeper, server):
    box = keeper["box"]
    got = run(OSIER / "addons.py", "add", "local-model", "--box", box, "--policy",
              keeper["pol"], "--registrar", keeper["key"])  # fmt: skip
    assert got.returncode == 42, got.stderr
    kernel = addons.WILLOW / "kernel.py"
    subj = next(w for w in run(kernel, "out", "--box", box).stdout.split()
                if w.startswith("proposal:"))  # fmt: skip
    assert run(kernel, "seal", "--box", box, subj).returncode == 0
    folder = keeper["tmp"] / "gran-ottley"
    folder.mkdir()
    got = rt("interview", "models", "--box", box, "--to", folder, "--may", "local")
    assert got.returncode == 0, got.stdout + got.stderr
    got = rt("interview", "ask", "--box", box, "--to", folder)
    assert "question 1 of 12: Which dish do people ask you" in got.stdout, got.stdout
    got = rt("interview", "answer", "--box", box, "--to", folder, "--text", SAID,
             "--local", server["url"])  # fmt: skip
    assert got.returncode == 0, got.stdout + got.stderr
    assert "Hob would ask next: What does the dough feel like" in got.stdout
    system = server["sent"][0]["messages"][0]["content"]
    assert system.startswith("# Hob\n") and "Corrections, not erasure" in system
    assert "so it can be made after them" in system


def test_the_base_has_a_reason_each_and_no_add_on_twice():
    doc = json.loads((HERE / "kitchen.json").read_text())
    for part in ("base", "allow"):
        assert all(r.strip().endswith(".") for r in doc[part].values())
    assert not set(doc["base"]) & set(doc["allow"])
