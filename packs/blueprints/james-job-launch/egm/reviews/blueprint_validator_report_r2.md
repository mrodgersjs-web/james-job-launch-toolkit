# Blueprint validator report, round 2 (2026-11-30)

Validator: the-architect `blueprint-validator`, fresh context, model pin claude-pool/anthropic/claude-sonnet-5-5, read-only.

VERDICT: FAIL

COUNTS: Blocker 3 | Major 5 | Minor 4

Round 1 status: 8 of 9 Blockers and 6 of 8 Majors fixed (B1, B2, B4, B5, B6, B7, B8, B9, M1, M3, M4, M5, M6, M7 fixed; B3 mostly fixed; M2 fixed in intent; M8 fixed in order).

## Blockers

B-R2-1. E1-T0's second verify asserts 7 LinkedIn captures; 6 exist (the seventh item is the diff .md). Fix: >= 6 and name the six files.
B-R2-2. The section 10 Bootstrap rsync copies CLAUDE.md and settings.json into the repo root; a root settings.json is committed with no effect and the allowlist is never applied. Fix: copy only what is intended, keep settings.json in the bundle and say it is applied by hand; list CLAUDE.md as an allowed root file if copied.
B-R2-3. E5-T1's verify runs bin/verify.sh after tagging and the section 20.1 rerun rewrites shortlist.jsonl and selected.json, so the clean-tree assertion can fail if scoring output is not byte-stable. Fix: require deterministic score output (no generated_at in those files), add a score-twice diff test, and point the gate's scoring at a temp dir or diff the files.

## Majors

M-R2-1. Section 20.1 writes into the tree then asserts a clean tree. Fix: --out option to a temp dir or a git diff --exit-code on the two files after the first scoring.
M-R2-2. uv.lock has no producer; uv sync --frozen cannot succeed. Fix: run uv lock first; verify with uv lock --check && uv sync --frozen.
M-R2-3. Allowlist misses wc, tr, cut; Bash(for:*) is dead. Fix: add the three, remove the dead entry, keep settings.json and the 19.3 block identical.
M-R2-4. Step 22 compares against a source path that may not exist and uses fixed /tmp names. Fix: drop the cmp half, keep the Python hashlib check, use mktemp.
M-R2-5. Sections 15 and 16 are retitled against the template. Fix: "15. Accessibility" with NOT APPLICABLE (no UI) and "16. Observability & Cost".

## Minors

Mi-R2-1. E5-T2 should say it writes one row per task id (33).
Mi-R2-2. Section 19.6 needs the bundle-path exclusion table row.
Mi-R2-3. The reconciliation table should list the exit codes and the uv sync --frozen command.
Mi-R2-4. E3-T11 should be recorded as a documented vendoring-style exception.

## Checked and clean

Bare array of 33 tasks; acceptance, verify, dependencies and checkpoint tags match across blueprint, tasks.json and epics; verify commands reference only files a step creates or E1-T0 verifies; no vacuous gates; pytest config excludes the bundle path; four-folder gate excludes only .git and .venv; global gate coverage; launch checklist separate; dependency order; no em dashes; section 19 subsections present; no placeholders; vendored allowlists exact (43 and 9 files); pins trace to pins.json; no root .claude/.

## Notes

uv is installed at ~/.local/bin/uv on the build Mac (the validator's runtime could not see it). Parent decisions applied in round 3: CLAUDE.md is copied to the root only if absent (root AGENTS.md stays the fuller file); scoring output is deterministic with no generated_at in shortlist.jsonl or selected.json.
