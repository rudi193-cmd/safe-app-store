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
one line, their other names together: a story naming either holds.

A person born LIVING_YEARS (110) or more years back, whom the keeper hasn't
marked living, has died by the tree's rule; their line ends `born YEAR`, so
a story naming them is let out once the keeper seals the listing, with no
death record. No other birth year is written: a living person's stays home,
as every export keeps it. A person the tree records a death year for, whom
the keeper hasn't marked living, ends `died YEAR`: sealed, a story naming
them is let out too. A line of two people gets either only when both have
it."""
from __future__ import annotations

import re
from datetime import datetime

from db.persons import LIVING_YEARS

QUOTED = re.compile(r"[\"“”]([^\"“”]+)[\"“”]")
YEAR = re.compile(r"\b(\d{4})\b")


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


def born_long_ago(p: dict, this_year: int) -> str | None:
    """The year a person was born, when it is LIVING_YEARS back or more and
    the keeper hasn't marked them living ("about 1880" reads as 1880); else
    None."""
    m = YEAR.search(p.get("birth_date") or "")
    if p.get("living") == "yes" or not m:
        return None
    return m.group(1) if int(m.group(1)) <= this_year - LIVING_YEARS else None


def died_in(p: dict) -> str | None:
    """The year the tree says a person died, unless the keeper marked them
    living; else None."""
    m = YEAR.search(p.get("death_date") or "")
    return m.group(1) if m and p.get("living") != "yes" else None


def lines(persons: list[dict], this_year: int | None = None) -> list[str]:
    """The listing's lines, one per name, in the tree's name order."""
    this_year = this_year or datetime.now().year
    by: dict[str, tuple[str, list[str], list, list]] = {}
    for p in persons:
        name, also = names(p.get("full_name") or "")
        if not name:
            continue
        shown, had, years, deaths = by.setdefault(who(name), (name, [], [], []))
        years.append(born_long_ago(p, this_year))
        deaths.append(died_in(p))
        for a in also:
            if who(a) != who(shown) and who(a) not in {who(h) for h in had}:
                had.append(a)
    out = []
    for n, also, years, deaths in sorted(by.values(), key=lambda v: who(v[0])):
        born = [f"born {max(years)}"] if all(years) else []
        died = [f"died {max(deaths)}"] if all(deaths) else []
        out.append("; ".join([n, *also, *born, *died]))
    return out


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
