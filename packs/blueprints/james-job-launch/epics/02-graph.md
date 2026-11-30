# Epic 02: Graph and CLI

> The LangGraph spine, gates, resume, panel, ledger and the full james-launch CLI run end to end on fixtures.

| | |
|---|---|
| **Epic id** | `02-graph` |
| **Tasks** | `E2-T1`, `E2-T2`, `E2-T3`, `E2-T4`, `E2-T5`, `E2-T6`, `E2-T7`, `E2-T8`, `E2-T9` |
| **Design phase** | Phase 2 |
| **Depends on** | E1 |
| **Unlocks** | 03-skills-installer-windmill |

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

### `E2-T1`: Define typed run state

**Depends on:** E1-T1 · **Priority:** p0 · **Step:** 9

TypedDict plus run-id helper `<date>-<hhmm>[-b]`.

**Files**
- `workflows/langgraph/james_launch/state.py`
- `workflows/langgraph/tests/test_state.py`

**Acceptance**

1. **WHEN** JLState is imported **THE SYSTEM SHALL** expose the keys run_id, date, paths, facts, rubric, candidates, scored, selected, role_packs, kpis, holds, receipts and status_counts
2. **WHEN** a run id is minted twice in the same minute **THE SYSTEM SHALL** append -b to the second


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
uv run pytest workflows/langgraph/tests/test_state.py -q
```

**Checkpoint**

```bash
git add -A && git commit -m "step 9: E2-T1 Define typed run state"
git tag step-09-define-typed-run-state
```

### `E2-T2`: Implement gate_run transports and receipts

**Depends on:** E2-T1 · **Priority:** p0 · **Step:** 10

One function gate_run(command, artifact) -> receipt, order local, ssh, none. Receipt schema from the design's Data contracts. Tests stub subprocess. Offline mode: when JL_GATE_MODE=offline, gate_run returns a DEFERRED receipt with transport offline for s1gate, jev_image and jev_median3 and never calls a local binary or ssh; receipts go under <JL_ROOT>/packs when JL_ROOT is set (section 10). Negative tests: a fake local gate binary on PATH in offline mode still yields DEFERRED; a JL_ROOT run leaves the repo tree clean.

**Files**
- `workflows/langgraph/james_launch/gates.py`
- `workflows/langgraph/tests/test_gates.py`

**Acceptance**

1. **WHEN** a gate binary exists locally **THE SYSTEM SHALL** run it with transport local and write a receipt with subject <artifact-id>:<sha12>
2. **WHEN** the binary is absent and JL_GATE_HOST is set **THE SYSTEM SHALL** send the artifact over ssh stdin and record transport ssh
3. **WHEN** neither is available **THE SYSTEM SHALL** write a DEFERRED receipt with transport none and never PASS
4. **WHEN** JL_GATE_MODE is offline **THE SYSTEM SHALL** return DEFERRED receipts with transport offline for s1gate, jev_image and jev_median3 without calling any local binary or ssh, even when a fake gate binary is on PATH
5. **WHEN** JL_ROOT is set **THE SYSTEM SHALL** write every receipt under <JL_ROOT>/packs and leave the repo tree unchanged


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
uv run pytest workflows/langgraph/tests/test_gates.py -q
```

**Checkpoint**

```bash
git add -A && git commit -m "step 10: E2-T2 Implement gate_run transports and receipts"
git tag step-10-implement-gate-run-transports-and
```

### `E2-T3`: Implement resume build and fact audit

**Depends on:** E1-T0, E1-T2, E1-T5, E2-T1 · **Priority:** p0 · **Step:** 11

Replace paragraphs in place with python-docx. REVIEW-RED adds up to two red (FF0000) UNCONFIRMED bullets. Page-1 term mirror coverage goes to jd-map.md.

**Files**
- `workflows/langgraph/james_launch/resume.py`
- `workflows/langgraph/tests/test_resume.py`

**Acceptance**

1. **WHEN** CLEAN text contains a numeral not in a confirmed fact **THE SYSTEM SHALL** write HOLD:FACT_AUDIT with the offending span and not write CLEAN.docx
2. **WHEN** CLEAN text contains a [bracket] **THE SYSTEM SHALL** fail the fact audit
3. **WHEN** a resume builds from packs/templates/James-Loehr-Resume-v22.docx **THE SYSTEM SHALL** keep the template file sha256 unchanged


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
uv run pytest workflows/langgraph/tests/test_resume.py -q
python3 bin/verify_inputs.py hashes
```

**Checkpoint**

```bash
git add -A && git commit -m "step 11: E2-T3 Implement resume build and fact audit"
git tag step-11-implement-resume-build-and-fact-au
```

### `E2-T4`: Implement panel and MiroFish client

**Depends on:** E2-T2 · **Priority:** p0 · **Step:** 12

HTTP sequence and timeouts exactly as the design lists; 2 retries on connection errors, none on 4xx. Tests use an httpx MockTransport. When JL_GATE_MODE=offline, panel.py uses local_panel with no HTTP call. advance_rate_pct = 100 x ADVANCE seats / 5; tests: four ADVANCE seats gives 80 and is not PASS, five gives 100.

**Files**
- `workflows/langgraph/james_launch/panel.py`
- `workflows/langgraph/tests/test_panel.py`

**Acceptance**

1. **WHEN** composite >= 95 AND advance_rate_pct >= 95 (advance_rate_pct = 100 x seats with ADVANCE / 5) AND both Jev medians >= 0.90 **THE SYSTEM SHALL** set status PASS
2. **WHEN** four of five seats return ADVANCE **THE SYSTEM SHALL** record advance_rate_pct 80 and not PASS; WHEN five return ADVANCE it SHALL record 100
3. **WHEN** MiroFish is unreachable **THE SYSTEM SHALL** fall back to local_panel and set status DEFERRED_MIROFISH
4. **WHEN** three iterations end below the rule **THE SYSTEM SHALL** set HOLD and never PASS
5. **WHEN** verdict.json is written **THE SYSTEM SHALL** carry metric_type simulated_panel_composite and the exact disclaimer
6. **WHEN** JL_GATE_MODE is offline **THE SYSTEM SHALL** use local_panel with no HTTP call and set status DEFERRED_MIROFISH


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
uv run pytest workflows/langgraph/tests/test_panel.py -q
```

**Checkpoint**

```bash
git add -A && git commit -m "step 12: E2-T4 Implement panel and MiroFish client"
git tag step-12-implement-panel-and-mirofish-clien
```

### `E2-T5`: Implement outreach drafting

**Depends on:** E1-T5, E2-T2 · **Priority:** p0 · **Step:** 13

Recommendation ask only for peers and would-report-to contacts. No send function exists.

**Files**
- `workflows/langgraph/james_launch/outreach.py`
- `workflows/langgraph/tests/test_outreach.py`

**Acceptance**

1. **WHEN** a note is drafted **THE SYSTEM SHALL** keep it at 200 characters or fewer and a DM at 120 words or fewer
2. **WHEN** Sales Navigator is not confirmed **THE SYSTEM SHALL** set inmail to null
3. **WHEN** a message fails SlopMonster after 2 rewrites **THE SYSTEM SHALL** mark it FAIL


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
uv run pytest workflows/langgraph/tests/test_outreach.py -q
```

**Checkpoint**

```bash
git add -A && git commit -m "step 13: E2-T5 Implement outreach drafting"
git tag step-13-implement-outreach-drafting
```

### `E2-T6`: Implement ledger with lock and KPI

**Depends on:** E2-T1 · **Priority:** p0 · **Step:** 14

Append-only jsonl; rows from a withdrawn run are excluded by run id.

**Files**
- `workflows/langgraph/james_launch/ledger.py`
- `workflows/langgraph/james_launch/kpi.py`
- `workflows/langgraph/tests/test_ledger.py`
- `workflows/langgraph/tests/test_kpi.py`
- `workflows/langgraph/tests/fixtures/ledger/`

**Acceptance**

1. **WHEN** two writers append at once **THE SYSTEM SHALL** serialize through packs/ledger/.lock and keep every row
2. **WHEN** kpi runs on the fixture ledger **THE SYSTEM SHALL** report interviews against target 2, response rate, networking share and next_change from the decision table
3. **WHEN** the ledger is empty **THE SYSTEM SHALL** return zeros with empty_ledger true


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
uv run pytest workflows/langgraph/tests/test_ledger.py workflows/langgraph/tests/test_kpi.py -q
```

**Checkpoint**

```bash
git add -A && git commit -m "step 14: E2-T6 Implement ledger with lock and KPI"
git tag step-14-implement-ledger-with-lock-and-kpi
```

### `E2-T7`: Implement graph nodes

**Depends on:** E1-T6, E1-T7, E2-T3, E2-T4, E2-T5, E2-T6 · **Priority:** p0 · **Step:** 15

One function per node in the Node contracts table, each returning a partial JLState update and appending receipts.

**Files**
- `workflows/langgraph/james_launch/nodes.py`
- `workflows/langgraph/tests/test_nodes.py`

**Acceptance**

1. **WHEN** discover reads a row failing the role schema **THE SYSTEM SHALL** drop it and write a lint FAIL receipt
2. **WHEN** a role posting is over 30 days old without recency_override **THE SYSTEM SHALL** label it knockout
3. **WHEN** fewer than 3 contacts cover 2 relationship categories **THE SYSTEM SHALL** set HOLD:CONTACTS naming the missing categories


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
uv run pytest workflows/langgraph/tests/test_nodes.py -q
```

**Checkpoint**

```bash
git add -A && git commit -m "step 15: E2-T7 Implement graph nodes"
git tag step-15-implement-graph-nodes
```

### `E2-T8`: Wire the StateGraph

**Depends on:** E2-T7 · **Priority:** p0 · **Step:** 16

Edges discover, knockouts, score40, rank_select, per-role chain, pack, kpi, followup. Role status is the worst item status.

**Files**
- `workflows/langgraph/james_launch/graph.py`
- `workflows/langgraph/tests/test_graph.py`

**Acceptance**

1. **WHEN** the graph runs on the fixture research **THE SYSTEM SHALL** write a per-role folder for every selected role including held ones
2. **WHEN** one role holds **THE SYSTEM SHALL** still complete every other role and reach pack


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
uv run pytest workflows/langgraph/tests/test_graph.py -q
```

**Checkpoint**

```bash
git add -A && git commit -m "step 16: E2-T8 Wire the StateGraph"
git tag step-16-wire-the-stategraph
```

### `E2-T9`: Extend the CLI with every noun, envelope and exit codes

**Depends on:** E2-T8 · **Priority:** p0 · **Step:** 17

Extends the cli.py stub from E1-T1 to the full grammar of the design CLI section. doctor reports linkedin_identity unknown and linkedin_batch3 unknown. The process exit status always equals the envelope exit field. Honors JL_ROOT and JL_GATE_MODE per section 10 (process environment overrides .env); every mutable output (deliverables, ledger, shortlist.jsonl, selected.json) resolves under <JL_ROOT>/packs when set. Negative tests: JL_ROOT redirects a run and leaves the repo tree clean; offline mode with a fake gate binary on PATH still records DEFERRED.

**Files**
- `workflows/langgraph/james_launch/cli.py`
- `workflows/langgraph/tests/test_cli.py (asserts data.run_id in the run start envelope)`

**Acceptance**

1. **WHEN** any command runs with --json **THE SYSTEM SHALL** print the envelope with ok, noun, verb, exit, data, receipts, holds and generated_at
2. **WHEN** an unknown verb is given **THE SYSTEM SHALL** exit 3
3. **WHEN** the CLI help is listed **THE SYSTEM SHALL** expose no send or submit verb
4. **WHEN** JL_ROOT is set **THE SYSTEM SHALL** write deliverables, ledger, shortlist.jsonl and selected.json under <JL_ROOT>/packs, read provisioned inputs from the repo, and leave git status clean; process environment overrides .env
5. **WHEN** JL_GATE_MODE is offline and a fake gate binary is on PATH **THE SYSTEM SHALL** still record DEFERRED receipts
6. **WHEN** `run start` succeeds **THE SYSTEM SHALL** return data.run_id equal to the folder name under <JL_ROOT>/packs/deliverables


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
uv run pytest workflows/langgraph/tests/test_cli.py -q
status=0; uv run james-launch nosuch verb --json || status=$?; test "$status" -eq 3
uv run pytest -k "lint or scoring" -q
```

**Checkpoint**

```bash
git add -A && git commit -m "step 17: E2-T9 Extend the CLI with every noun, envelope and exit codes"
git tag step-17-extend-the-cli-with-every-noun-env
```

---

## Before moving on

- [ ] Every task above is `done` in `tasks.json` and every verify line passed.
- [ ] Every task has its checkpoint tag.
- [ ] No verify command was edited.
