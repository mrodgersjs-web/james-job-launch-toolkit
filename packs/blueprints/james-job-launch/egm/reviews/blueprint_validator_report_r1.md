# Blueprint validator report, round 1 (2026-11-30)

Validator: the-architect `blueprint-validator`, fresh context, model pin chatgpt-pool/openai-codex/gpt-6.1-terra, read-only. Static review, no commands executed.

VERDICT: FAIL

COUNTS: Blocker 9 | Major 8 | Minor 0

## Blockers

B1. Step 1 requires invoking an entry point that does not exist yet (E1-T1 runs `uv run james-launch --help` before `cli.py` exists, created in E2-T9). Fix: create a minimal runnable `cli.py` in E1-T1, or move the first invocation to the step that creates the module.
B2. E5-T2's evidence gate always fails: the manifest is a bare array but the verify indexes `['tasks']`. Fix: iterate the array directly in all three copies; check evidence rows, not id occurrence.
B3. The verify-gated resume template has no producer or declared bootstrap provision (E1-T2 and E2-T3 hash `packs/templates/James-Loehr-Resume-v22.docx`; facts text and LinkedIn captures likewise). Fix: an early task that provisions and verifies those inputs from explicit source paths.
B4. The template hash gate can pass when the template is missing (empty `shasum` substitution). Fix: a checked Python `hashlib` assertion.
B5. First-pack production and publication are gated on outside parties and live services (E4-T1 live postings, E4-T2 live LLM, E5-T1 Mike's approval and the collaborator acceptance). Fix: gate the software build on committed fixtures and stubbed tests; move live research, live scoring, push approval, publication and James's acceptance to a separately reported launch checklist.
B6. Required section 19 workspace subsections and verify permissions are absent. Fix: add 19.1 to 19.6, the settings allowlist covering verify, bootstrap and checkpoint commands, and mark inapplicable subsections with reasons.
B7. No emitted test configuration excludes the bundle path or reconciles module resolution. Fix: pytest config in `pyproject.toml` limiting discovery, its literal body in 19.6, and the import-resolution convention for `james_launch`.
B8. The four-folder gate exempts all hidden directories. Fix: enumerate top-level directories, exclude only `.git` and `.venv`, compare the rest to exactly bin, packs, skills, workflows.
B9. Research, shortlist and pack gates can pass without proving their criteria (row count only; no schema, date or 40-score checks; CLI exit status lost; any old PACK.md accepted). Fix: task-created validation scripts that validate rows, scores, shortfall, current run id, verdicts and receipts, with failure cases tested.

## Majors

M1. Bootstrap runs `git add .gitignore` before E1-T1 creates it. Fix: declare `.gitignore` a bootstrap prerequisite (it exists as of 2026-11-30) or move the commit.
M2. E5-T1's checkpoint commits with no file changes. Fix: tag the verified commit, or `git commit --allow-empty`; say whether the tag is pushed.
M3. Dependency edges miss required order (E1-T6 uses `llm.judge` without depending on E1-T7; verifier before the Windmill checker; E3-T7 not depending on E3-T6). Fix: add the edges or split the verifier.
M4. Several tasks exceed the five-file limit behind globs (E3-T2 ten SKILL.md; E3-T3 vendoring; E3-T4, E3-T6). Fix: split into bounded tasks or record a documented vendoring exception.
M5. `JL_SKILLS_DIR` is used but undocumented. Fix: document it (name aligned to `ASIDE_SKILLS_DIR` in `.env.example`).
M6. The global gate is too narrow. Fix: add the root-directory and license checks, evidence completeness, current pack and receipt validation, and an idempotent rerun.
M7. Build skills named without availability (`e2e`, `s1gate`, `the-architect`). Fix: exact provision checks or mark optional.
M8. Evidence is written after the release tag. Fix: commit evidence before tagging; record launch evidence separately.

## Notes

Manifest and epics align (28 tasks, ids, tags, acceptance). Pins trace to pins.json; no invented version. Non-Goals and decision log present; greenfield, so no migration plan. Parent decision: separate the software-build verdict from the live first-pack and private-release claims; B5 does not authorize pushing or inviting a collaborator.
