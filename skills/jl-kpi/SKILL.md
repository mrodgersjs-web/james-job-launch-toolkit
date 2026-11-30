---
name: jl-kpi
description: The weekly scorecard (interviews against 2 per week, touches, applications, response rate, networking share against 70%) and the ledger appends for what James actually did. Use for "how is the week going", "log what I did", or the Friday review.
---

# jl-kpi

Commands: `uv run python -m james_launch kpi show --week current --json`; `uv run python -m james_launch ledger append --name <touches|applied|replies|interviews|runs> --data '<json>'`.

Definitions (all from ledger rows, never estimated): interviews this week = interview rows in the ISO week, target 2; response rate = replies divided by touches older than 7 days; networking share = networking minutes over all minutes, target 70%; caps: 10 notes or DMs, 15 follows, 5 comments per day, 3 contacts per company. Decision table for the one change: networking share below 60% raises networking blocks; touches at cap and response rate below 10% rewrites the hook line; response rate 20% or more and applications below 5 raises applications; otherwise keep the rhythm.

Friday: read James the numbers and the one change, name one observed problem with dated evidence, and one instruction to change next week. No evidence, no claimed lesson.
