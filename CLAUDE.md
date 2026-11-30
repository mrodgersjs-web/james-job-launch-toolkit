# james-job-launch-toolkit

James Loehr's job-search routine: CLI plus Aside skills. Private repo.

## Commands
| Task | Command |
|---|---|
| Install | `uv sync --frozen` |
| Test all | `uv run pytest -q` |
| Test one | `uv run pytest <path> -q` |
| Lint artifacts | `uv run python -m james_launch lint check --path <path> --json` |
| Validate | `uv run python -m james_launch validate research\|shortlist\|pack --json` |
| Full gate | `bash bin/verify.sh` |

## Stack
Python 3.11+ (recommended on Windows 3.12.16) · uv 0.13.10 · LangGraph 1.2.24 · pydantic 2.14.4 · python-docx 1.2.0 · httpx 0.29.0 · pyyaml 6.0.4 · pytest 9.2.0. Versions live in pyproject.toml and uv.lock; never guess one.

## Architecture
Aside skill (hands) -> `bin/james-launch` CLI -> LangGraph graph in `workflows/langgraph/james_launch/` -> files in `packs/`. Windmill flows optional, schedules off.

## Non-negotiable
- Exactly four top-level folders: bin, packs, skills, workflows. No top-level LICENSE.
- Never invent a fact; only `confirmed: true` facts enter CLEAN.
- No send or submit capability in code. Drafts only; James approves and acts himself.
- No em dashes. No compensation figures, address, birthday or james-os content.
- Never a Flash model.
- Identity guard: LinkedIn steps halt unless the profile is james-loehr-b40ab069.
- Do not edit a verify command in tasks.json. Resume with the next unblocked task.
- Build gates use stubs (JL_LLM_MODE=stub). Never push, publish or invite: those are Launch checklist items that need Mike.
- Skills install target: ASIDE_SKILLS_DIR.
