"""The desk's binding to `subject-consent`.

The desk never asks *may this app do X?* — it asks *did the person this
account is about agree to it being kept, and to it leaving?* That is the axis
`libs/subject-consent` exists for, and this module is the thin binding over
it: scope names, and two fail-closed reads.

Absence is not consent. Every path that cannot answer "yes, verified" answers
"no".
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path

from subject_consent import (  # hard dependency: no consent lib, no desk
    grant,
    permitted,
    record_disclosure,
    revoke,
)

#: May this account be kept on this device at all. Required to file.
KEEPING = "local_only"

#: May this account leave the vault as attributed testimony. Required to
#: export. Distinct from `kb_promotion`, which is de-identified structure
#: crossing into a shared KB — publication here is identified on purpose
#: ("Names Given Not Chosen"), so it needs its own grant.
PUBLICATION = "testimony_publication"


#: May the person who took an account be named with it when it leaves. A
#: taker is often a school volunteer; their name is theirs to give, or for a
#: minor a parent's or guardian's. Without it the export names the role.
CREDIT = "taker_credit"

#: What an export says in place of a taker who hasn't been granted credit.
TAKER_ROLE = "a volunteer interviewer"


def consent_store(db_path: Path | str) -> Path:
    """The consent chain lives beside the vault it governs."""
    return Path(db_path).parent / "consent"


def may_keep(store: Path | str, narrator_id: str) -> bool:
    return permitted(store, narrator_id, KEEPING)


def may_publish(store: Path | str, narrator_id: str) -> bool:
    return permitted(store, narrator_id, PUBLICATION)


def grant_keeping(store: Path | str, narrator_id: str, granted_by: str):
    return grant(store, narrator_id, KEEPING, granted_by)


def grant_publication(store: Path | str, narrator_id: str, granted_by: str):
    return grant(store, narrator_id, PUBLICATION, granted_by)


def may_credit(store: Path | str, taker_id: str, today: date | None = None) -> bool:
    return permitted(store, taker_id, CREDIT, today=today)


def grant_credit(store: Path | str, taker_id: str, granted_by: str, *,
                 minor: bool = False, of_age: str | None = None,
                 today: date | None = None):
    """A taker's say to be named with what they took. For a MINOR it is a
    parent's or guardian's, never their own: refused when GRANTED_BY is the
    taker. It stands until OF_AGE, the day they come of age (the law's where
    they live: 18 in most places, 19 in Nebraska), and then ends, so their
    name leaves on their own say or not at all. Who granted it stays on the
    chain."""
    if not minor:
        if of_age is not None:
            raise ValueError("--of-age is for a minor's credit (--minor)")
        return grant(store, taker_id, CREDIT, granted_by)
    if granted_by.strip().lower() == taker_id.strip().lower():
        raise ValueError("a minor's credit is granted by a parent or guardian")
    if of_age is None:
        raise ValueError("a minor's credit ends the day they come of age: give --of-age")
    try:
        day = date.fromisoformat(of_age)
    except ValueError:
        raise ValueError("--of-age is a date, YYYY-MM-DD") from None
    if day <= (today or datetime.now(timezone.utc).date()):
        raise ValueError(f"--of-age {of_age}: they are of age; the say is theirs")
    return grant(store, taker_id, CREDIT, granted_by, ends=day.isoformat())


def revoke_credit(store: Path | str, taker_id: str, revoked_by: str) -> None:
    revoke(store, taker_id, CREDIT, revoked_by)


def revoke_all(store: Path | str, narrator_id: str, revoked_by: str) -> None:
    """Withdraw both scopes. Never an erasure — a logged transition."""
    revoke(store, narrator_id, PUBLICATION, revoked_by)
    revoke(store, narrator_id, KEEPING, revoked_by)


def note_disclosure(store: Path | str, narrator_id: str, action: str, detail: str = "") -> str:
    """Append to the per-subject record a narrator (or their family) can read."""
    return record_disclosure(store, narrator_id, action, detail)
