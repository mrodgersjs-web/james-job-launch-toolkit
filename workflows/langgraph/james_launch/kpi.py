"""Weekly KPI from the ledger, with the next_change decision table."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from .ledger import read

TARGET_INTERVIEWS = 2
DAILY_CAP = 10


def _dt(s: str | None) -> datetime | None:
    if not s:
        return None
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None


def _week(dt: datetime) -> str:
    y, w, _ = dt.isocalendar()
    return f"{y}-W{w:02d}"


def compute(week: str = "current", base: Path | None = None, now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    wk = _week(now) if week == "current" else week
    withdrawn = {r.get("run_id") for r in read("runs", base) if r.get("type") == "run_withdrawn"}
    rows = {n: [r for r in read(n, base) if r.get("run_id") not in withdrawn or not r.get("run_id")]
            for n in ("touches", "applied", "replies", "interviews")}
    if not any(rows.values()):
        return {"week": wk, "interviews": 0, "interviews_target": TARGET_INTERVIEWS, "touches": 0, "applications": 0,
                "response_rate": 0.0, "networking_share": 0.0, "next_change": "keep the rhythm", "caps_exceeded": False,
                "empty_ledger": True}

    def in_wk(r, key):
        d = _dt(r.get(key) or (r.get("value") or {}).get(key) or r.get("at"))
        return d is not None and _week(d) == wk

    interviews = sum(1 for r in rows["interviews"] if r.get("type", "interview") == "interview" and in_wk(r, "scheduled_at"))
    touches_wk = [r for r in rows["touches"] if in_wk(r, "sent_at")]
    apps = sum(1 for r in rows["applied"] if in_wk(r, "applied_at"))
    old = [r for r in rows["touches"] if (d := _dt(r.get("sent_at") or (r.get("value") or {}).get("sent_at") or r.get("at"))) and d <= now - timedelta(days=7)]
    replies = sum(1 for r in rows["replies"] if r.get("type", "reply") == "reply")
    rr = round(100.0 * replies / len(old), 1) if old else 0.0

    def mins(r):
        v = r.get("value") or {}
        return float(r.get("minutes", v.get("minutes", 0)) or 0), r.get("lane", v.get("lane", ""))
    tot = net = 0.0
    for r in rows["touches"] + rows["applied"]:
        m, lane = mins(r)
        tot += m
        net += m if lane == "networking" else 0
    share = round(100.0 * net / tot, 1) if tot else 0.0
    per_day: dict[str, int] = {}
    for r in touches_wk:
        if r.get("type") in ("connect_sent", "dm_sent", "inmail_sent", "note"):
            k = str(r.get("sent_at") or r.get("at"))[:10]
            per_day[k] = per_day.get(k, 0) + 1
    at_cap = any(v >= DAILY_CAP for v in per_day.values())
    if tot and share < 60:
        nc = "raise networking blocks"
    elif at_cap and rr < 10:
        nc = "rewrite the hook line"
    elif rr >= 20 and apps < 5:
        nc = "raise applications"
    else:
        nc = "keep the rhythm"
    return {"week": wk, "interviews": interviews, "interviews_target": TARGET_INTERVIEWS, "touches": len(touches_wk),
            "applications": apps, "response_rate": rr, "networking_share": share, "next_change": nc,
            "caps_exceeded": any(v > DAILY_CAP for v in per_day.values()), "empty_ledger": False}
