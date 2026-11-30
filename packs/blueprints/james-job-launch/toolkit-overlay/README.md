# james-job-launch-toolkit

James Loehr's job-search routine, packaged. It finds live roles he is likely to win, scores each one on a fixed 40-criterion questionnaire, reverse-engineers every job description line to his evidence or a named gap, builds a tailored resume from confirmed facts, names at least three people per company to reach, drafts the outreach, and verifies each role with a simulated five-seat hiring panel plus hosted Jev checks. The measured outcome is two interviews a week.

## What it does not do

It never submits an application and never sends anything. Every message, follow, comment and connection request is a draft James sends from his own profile. The panel score is a simulated composite, never a real-world hiring probability, and every file that shows it says so. No resume line carries a fact that is not in `packs/facts/james-facts.json` with `confirmed: true`; the fact audit rejects anything else.

## The four folders

- `skills/`: the Aside skills James's agent loads (front door `james-launch`, ten step skills, the Lucy method corpus, the SlopMonster checker).
- `workflows/`: the LangGraph graph (`workflows/langgraph/`) and the Windmill flow files (`workflows/windmill/`, schedule off by default).
- `packs/`: the rubric, the fact base, the research, the ledgers, the per-role deliverables, the resume masters, the blueprint and design.
- `bin/`: the command-line tool, the installers and the verifier.

## What is in this public toolkit and what stays private

This repo is the tool: the CLI, the LangGraph spine, the Aside skills, the rubric, the resume
builders, the Windmill flows and the blueprint. Cloning it needs no GitHub account.

James's personal data stays in the private full repo `mrodgersjs-web/james-job-launch`: the fact
base (`packs/facts/`), the researched shortlist (`packs/jobs/`), his application ledger
(`packs/ledger/`), the Jev gate receipts (`packs/jev/`) and every pack of tailored resumes
(`packs/deliverables/`), plus the resume masters in `packs/templates/`. A fresh toolkit clone has
those folders empty; `packs/facts/README.md` says how to fill them.

Install needs git, Python 3.11 or newer, and uv on PATH. If uv is missing, the installer prints the
pinned install command and stops. The installer uses `Developer/james-job-launch` under your home
directory as the target, cloning if absent or fetching tags from `origin` if present.
`--repo-url` (Bash) or `-RepoUrl` (Windows) changes the URL for a new clone only; the default is the
public toolkit URL above.

```bash
bash -c "$(curl -fsSL https://raw.githubusercontent.com/mrodgersjs-web/james-job-launch-toolkit/{{TAG}}/bin/install.sh)"
```

```powershell
iwr https://raw.githubusercontent.com/mrodgersjs-web/james-job-launch-toolkit/{{TAG}}/bin/install.ps1 -UseBasicParsing | iex
```

Or clone first, then run the installer from inside the checkout:

```bash
git clone --branch {{TAG}} https://github.com/mrodgersjs-web/james-job-launch-toolkit.git "$HOME/Developer/james-job-launch"
cd "$HOME/Developer/james-job-launch" && bash bin/install.sh --tag {{TAG}}
```

On Windows:

```powershell
git clone --branch {{TAG}} https://github.com/mrodgersjs-web/james-job-launch-toolkit.git "$env:USERPROFILE\Developer\james-job-launch"
Set-Location "$env:USERPROFILE\Developer\james-job-launch"
powershell -ExecutionPolicy Bypass -File bin\install.ps1 -Tag {{TAG}}
```

The installer checks out the requested tag (default `{{TAG}}`), runs `uv lock` then `uv sync --frozen`,
and copies each skill folder without symlinks. It looks for an Aside account whose `settings.json`
mentions James's email; if none matches, use `-ASIDE_SKILLS_DIR <path>` on Windows or set
`ASIDE_SKILLS_DIR`. It creates `.env` from `.env.example` only if absent, runs
`uv run python -m james_launch doctor check --json`, and prints `skills/james-launch/ROUTINE.md`. James creates
the routine in his own Aside and pastes in that prompt.

## The daily run

```powershell
uv run python -m james_launch run start --stage all --json
```

Output: `packs/deliverables/<date>-<hhmm>/PACK.md` (ranked roles, holds, KPI line, what James does today) and one folder per selected role with the JD map, `REVIEW-RED.docx`, `CLEAN.docx`, contacts, `messages.md`, `verdict.json`, `packet.md` and receipts. Exit code 0 means everything passed, 2 means at least one hold or deferred item (read the hold lines), 4 means nothing selectable.

## What it needs, and what happens without it

| Need | Without it |
|---|---|
| An OpenAI-compatible LLM endpoint and key (never a Flash model) | the run stops at scoring |
| SlopMonster checker | vendored, always present |
| Hosted Jev (`rig-s1gate`, `jev-image`) on Mike's Mac, reached over SSH (`JL_GATE_HOST`) | items are DEFERRED and the pack banner says UNVERIFIED; nothing passes |
| MiroFish on Mike's Mac (set `JL_GATE_HOST` and start the SSH tunnel to forward `127.0.0.1:5001`) | the panel runs locally as an advisory only and the verdict is DEFERRED_MIROFISH |
| Windmill (optional, Docker) | the Aside routine is the only scheduler |

## KPI

`uv run python -m james_launch kpi show --week current --json`: interviews this week against a target of 2, touches, applications, response rate, networking minute share against 70%, and the next change to make.

## Rules it enforces

Identity guard (LinkedIn work halts unless the session is James's own profile), daily caps (10 notes or DMs, 15 follows, 5 comments, 3 contacts per company), banned phrases and em dashes, no compensation figures, no invented facts, never a Flash model, drafts only. The full table is in `AGENTS.md` and `packs/blueprints/james-job-launch/egm/design_draft.md`.
