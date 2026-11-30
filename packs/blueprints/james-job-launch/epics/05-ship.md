# Epic 05: Release preparation

> Evidence is committed and v0.1.0 is tagged locally on the verified commit. Push, publication and the collaborator invite are launch checklist items.

| | |
|---|---|
| **Epic id** | `05-ship` |
| **Tasks** | `E5-T2`, `E5-T1` |
| **Design phase** | Phase 5 |
| **Depends on** | E3, E4 |
| **Unlocks** | the launch checklist (blueprint Launch checklist section) |

You do not need any other file to complete this epic.

## Stack

Python 3.11+ (recommended on Windows 3.12.16) · uv 0.13.10 · LangGraph 1.2.24 · pydantic 2.14.4 · python-docx 1.2.0 · httpx 0.29.0 · pyyaml 6.0.4 · pytest 9.2.0. Versions live in pyproject.toml and uv.lock; never guess one.

| Task | Command |
|---|---|
| Install | `uv sync --frozen` |
| Test all | `uv run pytest -q` |
| Test one | `uv run pytest <path> -q` |
| Lint artifacts | `uv run james-launch lint check --path <path> --json` |
| Full gate | `bash bin/verify.sh` |

**Gate:** `uv run pytest -q` passes before any task here is marked done (from E1-T5 onward).

## Repo rules that bite here

- Exactly four top-level folders: `bin/`, `packs/`, `skills/`, `workflows/`. Top-level files allowed: pyproject.toml, uv.lock, README.md, AGENTS.md, CLAUDE.md, EVIDENCE.md, .gitignore, .env.example. The last five already exist (bootstrap prerequisites).
- No top-level LICENSE. The SlopMonster MIT license stays inside `skills/slopmonster/`.
- No em dashes in any written file. No compensation figures, street address, birthday or `james-os` content anywhere.
- The CLI and graph have no send or submit capability. Every outward item is a held draft.

Full project rules: `AGENTS.md` at the repo root and `workspace/CLAUDE.md` in the bundle.

---


## Tasks

Listed in the same order as `tasks.json`. Work top to bottom.

### `E5-T2`: Record evidence for every task before release

**Depends on:** E3-T7, E4-T3 · **Priority:** p0 · **Step:** 32

Committed before the release tag (M8). Three separate claims: software build, first pack (launch), post-install (launch). Launch items stay PENDING here and are filled in later under Launch checklist. It writes one build-evidence row per manifest task id (33 rows for this bundle) under the task table in EVIDENCE.md; verification stays id-based and requires exactly one row per id.

**Files**
- `EVIDENCE.md`

**Acceptance**

1. **WHEN** EVIDENCE.md is read **THE SYSTEM SHALL** contain a table row starting `| <id> |` for every task id in tasks.json
2. **WHEN** EVIDENCE.md is read **THE SYSTEM SHALL** list the install claim as UNVERIFIED_ON_WINDOWS until James's installer run is recorded
3. **WHEN** EVIDENCE.md is read **THE SYSTEM SHALL** carry a Launch checklist section, separate from build evidence


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
python3 bin/verify_inputs.py evidence EVIDENCE.md packs/blueprints/james-job-launch/tasks.json
grep -q 'UNVERIFIED_ON_WINDOWS' EVIDENCE.md
grep -q '^## Launch checklist' EVIDENCE.md
```

**Checkpoint**

```bash
git add -A && git commit -m "step 32: E5-T2 Record evidence for every task before release"
git tag step-32-record-evidence-for-every-task-bef
```

### `E5-T1`: Prepare release: tag v0.1.0 locally, no push

**Depends on:** E5-T2 · **Priority:** p0 · **Step:** 33

Do, in this one order: write status done for this task to the manifest; commit once (`git add -A && git commit -m 'status: E5-T1 done' --allow-empty`); run `bash bin/verify.sh`; assert a clean tree; `git tag -a v0.1.0 -m "v0.1.0"`. Verify makes no commit. The tag stays local until the launch checklist push. The build runs in the builder's sandbox with network denied, so no remote is queried.

**Files**
- none (git state only)

**Acceptance**

1. **WHEN** the release step completes **THE SYSTEM SHALL** have a local annotated tag v0.1.0 on the single status commit that passed bin/verify.sh after the status write-back, with a clean working tree
2. **WHEN** the build finishes **THE SYSTEM SHALL** have made no network call (sandbox-denied; the allowlist names no network command)


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
test -z "$(git status --porcelain)"
test "$(git rev-list -n1 v0.1.0)" = "$(git rev-parse HEAD)"
python3 bin/verify_inputs.py evidence EVIDENCE.md packs/blueprints/james-job-launch/tasks.json
```

**Checkpoint**

```bash
git tag step-33-prepare-release-tag-v0-1-0-locally  # same commit as v0.1.0; no further commit
```

---

## Before moving on

- [ ] Every task above is `done` in `tasks.json` and every verify line passed.
- [ ] Every task has its checkpoint tag.
- [ ] No verify command was edited.
