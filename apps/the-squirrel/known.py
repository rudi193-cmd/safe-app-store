"""The tree's people as consent-register's `known --from` reads them: one
person a line, their name and then the other names they go by, by `; `.

A story an elder tells names people by the names the family uses: "Bud",
"Grandpa Joe", a given name alone. Willow's people add-on finds a name only
where a story treats it as someone's; the keeper's listing holds a story at
any mention of any name listed. The tree knows who the family is, so it
writes that listing: the keeper hands the file to consent-register, which
proposes each person for the keeper's own seal.

Each person's name is written without what it holds in quotes; each
quoted nickname ('Joseph "Bud" Hale') and their given name (the first word
of a name of several) are their other names. Two people of one name are
one line, their other names together: a story naming either holds."""
from __future__ import annotations

import re

QUOTED = re.compile(r"[\"“”]([^\"“”]+)[\"“”]")


def who(name: str) -> str:
    """A name as consent-register matches one: case and spacing aside."""
    return " ".join(name.split()).casefold()


def names(full_name: str) -> tuple[str, list[str]]:
    """(the name, the other names) a person goes by, from the tree's name."""
    nicks = [" ".join(n.split()) for n in QUOTED.findall(full_name)]
    name = " ".join(QUOTED.sub(" ", full_name).split())
    words = name.split()
    given = [words[0]] if len(words) > 1 else []
    return name, [n for n in nicks + given if n]


def lines(persons: list[dict]) -> list[str]:
    """The listing's lines, one per name, in the tree's name order."""
    by: dict[str, tuple[str, list[str]]] = {}
    for p in persons:
        name, also = names(p.get("full_name") or "")
        if not name:
            continue
        shown, had = by.setdefault(who(name), (name, []))
        for a in also:
            if who(a) != who(shown) and who(a) not in {who(h) for h in had}:
                had.append(a)
    return ["; ".join([n, *also]) for n, also in sorted(by.values(), key=lambda v: who(v[0]))]


def write(persons: list[dict], to, stamp: str) -> int:
    """The listing written to TO, with a note of where it came from; how
    many people it lists."""
    out = lines(persons)
    to.write_text(
        f"# the Squirrel's tree, {stamp}: one person a line, then the other names\n"
        "# they go by. consent_register.py known --from this file proposes each.\n"
        + "".join(f"{line}\n" for line in out),
        encoding="utf-8",
    )
    return len(out)
