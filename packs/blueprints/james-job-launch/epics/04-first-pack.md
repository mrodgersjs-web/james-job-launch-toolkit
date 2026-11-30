# Epic 04: First pack on committed rows

> The 40 committed research rows validate, score on a stubbed model and run through the graph to a validated pack.

| | |
|---|---|
| **Epic id** | `04-first-pack` |
| **Tasks** | `E4-T1`, `E4-T2`, `E4-T3` |
| **Design phase** | Phase 4 |
| **Depends on** | E1, E2, E3 |
| **Unlocks** | 05-ship |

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

### `E4-T1`: Validate the committed research rows

**Depends on:** E1-T0, E3-T9 · **Priority:** p0 · **Step:** 29

The 40 rows were researched from employer pages on 2026-11-30 (slices 1 to 3 plus the slice-1 override) and are committed inputs. No live fetch in the build. Write a short README naming the slices and counts.

**Files**
- `packs/jobs/research/README.md`

**Acceptance**

1. **WHEN** `validate research` runs on packs/jobs/research **THE SYSTEM SHALL** report data.count equal to 40 valid role rows and exit 0
2. **WHEN** a people row is read **THE SYSTEM SHALL** carry linkedin_verified false in this build
3. **WHEN** packs/jobs/research/README.md is read **THE SYSTEM SHALL** record the row count and that live research refresh is a launch checklist item


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
D=$(mktemp); uv run james-launch validate research --in packs/jobs/research --json > "$D"; python3 bin/verify_inputs.py envelope "$D" 0 && grep -q '"count": 40' "$D"
python3 bin/verify_inputs.py people packs/jobs/research
grep -q '40' packs/jobs/research/README.md && grep -qi 'launch checklist' packs/jobs/research/README.md
```

**Checkpoint**

```bash
git add -A && git commit -m "step 29: E4-T1 Validate the committed research rows"
git tag step-29-validate-the-committed-research-ro
```

### `E4-T2`: Score the committed rows with a stubbed LLM

**Depends on:** E1-T6, E3-T9, E4-T1 · **Priority:** p0 · **Step:** 30

Stubbed scoring proves the pipeline; never hand-edit scores. The task run sets no JL_ROOT, so it writes the declared repo files packs/jobs/shortlist.jsonl and packs/jobs/selected.json; the section 20.1 gate never runs scoring without JL_ROOT. The live rescoring with the real model is a launch checklist item and overwrites these files then.

**Files**
- `packs/jobs/shortlist.jsonl`
- `packs/jobs/selected.json`

**Acceptance**

1. **WHEN** `score file` runs on the research folder with JL_LLM_MODE stub and no JL_ROOT **THE SYSTEM SHALL** report data.count 40 and write the repo files packs/jobs/shortlist.jsonl and packs/jobs/selected.json
2. **WHEN** `validate shortlist` runs **THE SYSTEM SHALL** exit 0, which proves 40 scores per row, at most 10 selected and a correct shortfall


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
D=$(mktemp -d); s=0; JL_LLM_MODE=stub JL_GATE_MODE=offline uv run james-launch score file --in packs/jobs/research --json > "$D/env.json" || s=$?; { test $s -eq 0 || test $s -eq 2; }; python3 bin/verify_inputs.py envelope "$D/env.json" $s; grep -q '"count": 40' "$D/env.json"
uv run james-launch validate shortlist --json
```

**Checkpoint**

```bash
git add -A && git commit -m "step 30: E4-T2 Score the committed rows with a stubbed LLM"
git tag step-30-score-the-committed-rows-with-a-st
```

### `E4-T3`: Run the graph end to end on stubs

**Depends on:** E2-T8, E3-T4, E3-T10, E4-T2 · **Priority:** p0 · **Step:** 31

Writes into a temp folder so nothing personal is committed by the build. The real first pack (live gates, MiroFish) is a launch checklist item; the .gitignore negation for 2026-11-30-* already exists.

**Files**
- `workflows/langgraph/tests/test_first_pack_stub.py`

**Acceptance**

1. **WHEN** run start --stage all runs with stubbed LLM, no gate host and an unreachable MiroFish **THE SYSTEM SHALL** exit 0 or 2 (never 1, 3 or 4) and the envelope exit SHALL equal the process status
2. **WHEN** `validate pack --dir <JL_ROOT>/packs/deliverables --run <run-id> --ledger <JL_ROOT>/packs/ledger` runs on that run **THE SYSTEM SHALL** exit 0 or 2, proving PACK.md for the current run id and every receipt path exists
3. **WHEN** no gate host is set **THE SYSTEM SHALL** record DEFERRED receipts and no role PASS


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
uv run pytest workflows/langgraph/tests/test_first_pack_stub.py -q
D=$(mktemp -d); s=0; JL_LLM_MODE=stub JL_GATE_MODE=offline JL_ROOT="$D/root" MIROFISH_URL=http://127.0.0.1:9 uv run james-launch run start --stage all --json > "$D/env.json" || s=$?; { test $s -eq 0 || test $s -eq 2; }; python3 bin/verify_inputs.py envelope "$D/env.json" $s; R=$(python3 bin/verify_inputs.py run_id "$D/env.json"); s=0; uv run james-launch validate pack --dir "$D/root/packs/deliverables" --run "$R" --ledger "$D/root/packs/ledger" --json > "$D/vp.json" || s=$?; { test $s -eq 0 || test $s -eq 2; }
```

**Checkpoint**

```bash
git add -A && git commit -m "step 31: E4-T3 Run the graph end to end on stubs"
git tag step-31-run-the-graph-end-to-end-on-stubs
```

---

## Before moving on

- [ ] Every task above is `done` in `tasks.json` and every verify line passed.
- [ ] Every task has its checkpoint tag.
- [ ] No verify command was edited.
