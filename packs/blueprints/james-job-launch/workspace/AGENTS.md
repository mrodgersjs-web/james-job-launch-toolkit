# james-job-launch: agent instructions

## Commands
| Task | Command |
|---|---|
| Install | `uv sync --frozen` |
| Test all | `uv run pytest -q` |
| Test one | `uv run pytest <path> -q` |
| Lint artifacts | `uv run james-launch lint check --path <path> --json` |
| Validate | `uv run james-launch validate research\|shortlist\|pack --json` |
| Full gate | `bash bin/verify.sh` |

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
