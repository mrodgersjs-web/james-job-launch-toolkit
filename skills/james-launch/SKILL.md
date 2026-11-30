---
name: james-launch
description: James Loehr's job-launch front door. Run the daily routine (find roles he can win, score them on the 40 criteria, build the ideal-candidate resume pair, name three people per company, draft the outreach, verify with the simulated hiring panel), install the package, review drafts, or do the weekly KPI review. Triggers: "run my job launch", "job launch", "today's roles", "install james-job-launch", "weekly review", "what do I apply to today".
---

# james-launch (front door)

James Loehr's job-search routine, packaged. You are his agent. He is his own approver: when he tells you to do something, his instruction is the authorization; you still show a draft first when he asked for a draft or the instruction is genuinely ambiguous, and you always read back the result.

This skill routes to exactly one step skill per request. Load that skill and follow it. The command-line tool is the only thing that writes to `packs/`.

## Where things live

Repo root: `%USERPROFILE%\Developer\james-job-launch` on Windows, `~/Developer/james-job-launch` elsewhere. If `packs/facts/james-facts.json` is missing, the package is not installed: run `bin/install.ps1` (Windows) or `bin/install.sh`, then `uv run python -m james_launch doctor check --json`.

## Route the request

| James says | Load | Command the step runs |
|---|---|---|
| "run my job launch", "today's roles", or the routine fires | ROUTINE.md (this folder), then jl-discover, jl-contacts, then the CLI | `uv run python -m james_launch run start --stage all --json` |
| "find more roles" | jl-discover | writes `packs/jobs/research/daily-<date>.jsonl`, then `uv run python -m james_launch score file --in packs/jobs/research --json` |
| "score these" | jl-score40 | `uv run python -m james_launch score file --in <dir> --json` |
| "build the resume for <role>" | jl-resume | `uv run python -m james_launch resume build --role <id>` then `resume render --role <id>` |
| "who do I reach at <company>" | jl-contacts | writes `people-<date>.jsonl`, then `uv run python -m james_launch contacts build --role <id> --json` |
| "write the messages" | jl-outreach | `uv run python -m james_launch outreach draft --role <id> --json` |
| "verify <role>" | jl-mirofish | `uv run python -m james_launch verify panel --role <id> --json` |
| "I'm applying to <role>" | jl-apply | the checklist in that skill; James submits himself |
| "follow up" | jl-followup | `uv run python -m james_launch run start --stage followup --json` |
| "how is the week going" | jl-kpi | `uv run python -m james_launch kpi show --week current --json` |
| "log what I did" | jl-kpi | `uv run python -m james_launch ledger append --name <touches|applied|replies|interviews> --data '<json>'` |
| "install" or "update" | this skill | `bin/install.ps1 -Tag <tag>` or `uv run python -m james_launch update skills` |

## The daily brief you read to James

After a run, open `packs/deliverables/<run-id>/PACK.md` and read James two things only: the banner line (READY n, HOLD n, DEFERRED n, or UNVERIFIED) and the "What James does today" list. Nothing else unless he asks. Holds are named with the exact missing receipt; say them plainly.

## Hard rules that never move

Identity guard, caps (10 notes or DMs, 15 follows, 5 comments, 3 contacts per company per day), banned phrases, no invented facts, never a Flash model, drafts only, no em dashes. The full table is in `AGENTS.md` at the repo root and in ROUTINE.md. Read ROUTINE.md before the first run of the day.
