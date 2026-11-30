"""Draft outreach (never sent). Note <= 200 chars, DM <= 120 words, InMail only with Sales Navigator."""
from __future__ import annotations

import json
from typing import Callable

from . import packs_in
from .lint import check_text

NOTE_MAX, DM_MAX = 200, 120


def sales_nav() -> bool:
    try:
        return json.loads((packs_in() / "facts/james-preferences.json").read_text())["sales_navigator"] is True
    except Exception:
        return False


def clamp_note(s: str) -> str:
    return s if len(s) <= NOTE_MAX else s[: NOTE_MAX - 1].rsplit(" ", 1)[0] + "."


def clamp_dm(s: str) -> str:
    w = s.split()
    return s if len(w) <= DM_MAX else " ".join(w[:DM_MAX])


def draft_for(person: dict, role: dict) -> dict:
    first = str(person.get("name", "there")).split()[0]
    co, title = role.get("company", ""), role.get("title", "")
    note = clamp_note(f"Hi {first}, I lead multi-site airport operations and saw the {title} role at {co}. Would value connecting.")
    dm = clamp_dm(f"Hi {first}, thanks for connecting. I ran 37 rental operations across 9 airports in Denver and built a bench of managers. "
                  f"The {title} opening at {co} lines up with that work. Could we talk for 15 minutes about what the team needs?")
    rec = None
    if person.get("relationship") in ("peer", "would-report-to-james"):
        rec = f"Hi {first}, would you write a short LinkedIn recommendation about our work together? Happy to return the favor."
    return {"note": note, "dm": dm, "recommendation_ask": rec, "inmail": None if not sales_nav() else dm}


def gate_message(text: str, deslop: Callable[[str], bool], rewrite: Callable[[str], str] | None = None) -> dict:
    """SlopMonster with up to 2 rewrites; still failing is FAIL."""
    rewrite = rewrite or (lambda t: t)
    cur = text
    for attempt in range(3):
        if deslop(cur) and not check_text(cur):
            return {"status": "PASS", "text": cur, "rewrites": attempt}
        if attempt < 2:
            cur = rewrite(cur)
    return {"status": "FAIL", "text": cur, "rewrites": 2}
