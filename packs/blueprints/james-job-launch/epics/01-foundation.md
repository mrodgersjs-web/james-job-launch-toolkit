# Epic 01: Foundation

> Provisioned inputs are verified; facts, rubric, lint, scoring, the LLM client and a runnable CLI stub exist and their tests pass.

| | |
|---|---|
| **Epic id** | `01-foundation` |
| **Tasks** | `E1-T0`, `E1-T1`, `E1-T2`, `E1-T3`, `E1-T4`, `E1-T5`, `E1-T7`, `E1-T6` |
| **Design phase** | Phase 1 |
| **Depends on** | nothing, start here |
| **Unlocks** | 02-graph |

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

### `E1-T0`: Verify provisioned inputs

**Depends on:** none · **Priority:** p0 · **Step:** 1

Check only; creates nothing. These inputs were provisioned by the parent on 2026-11-30 from James's v21 masters, the v22 build (packs/templates/build_v22.py) and the LinkedIn captures; see section 10 Bootstrap prerequisites. A missing or changed file stops the build here, before any step reads it.

**Files**
- none (git state only)

**Acceptance**

1. **WHEN** the four resume templates are hashed **THE SYSTEM SHALL** match the recorded sha256 values exactly and fail with the path named when a file is missing or differs
2. **WHEN** the provisioned facts, rubric, research and root files are listed **THE SYSTEM SHALL** find every one and fail naming any missing path
3. **WHEN** .env.example is read **THE SYSTEM SHALL** declare JL_LLM_BASE_URL, JL_LLM_API_KEY, JL_LLM_MODEL, JL_GATE_HOST, MIROFISH_URL and ASIDE_SKILLS_DIR


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
python3 bin/verify_inputs.py hashes
python3 bin/verify_inputs.py inputs
python3 bin/verify_inputs.py env_keys
```

**Checkpoint**

```bash
git add -A && git commit --allow-empty -m "step 1: E1-T0 Verify provisioned inputs"
git tag step-01-verify-provisioned-inputs
```

### `E1-T1`: Create pyproject, pinned deps and a minimal CLI

**Depends on:** E1-T0 · **Priority:** p0 · **Step:** 2

Write pyproject.toml exactly as section 19.6 gives it (build backend setuptools, `[tool.setuptools.packages.find] where = ["workflows/langgraph"]`, console script `james-launch = "james_launch.cli:main"`, the pytest block). Use only specs from pins.json; no openai or langchain-openai. `uv sync` installs the package in editable mode, so tests import `james_launch`. cli.py is a minimal argparse stub: `--help` exits 0, any unknown noun or verb prints the envelope with exit 3. E2-T9 extends this same file. .gitignore and .env.example already exist (bootstrap prerequisites) and are not rewritten here.

**Files**
- `pyproject.toml`
- `uv.lock`
- `workflows/langgraph/james_launch/__init__.py`
- `workflows/langgraph/james_launch/cli.py`

**Acceptance**

1. **WHEN** `uv lock && uv sync --frozen` runs **THE SYSTEM SHALL** exit 0 and install langgraph==1.2.24, pydantic==2.14.4, python-docx==1.2.0, httpx==0.29.0, pyyaml==6.0.4 and pytest==9.2.0 exactly as pins.json lists them
2. **WHEN** `uv run james-launch --help` runs **THE SYSTEM SHALL** exit 0 through the console script `james_launch.cli:main`
3. **WHEN** `uv run james-launch nosuch verb --json` runs **THE SYSTEM SHALL** exit 3 (usage)
4. **WHEN** pyproject.toml is read **THE SYSTEM SHALL** contain `[tool.pytest.ini_options]` with testpaths workflows/langgraph/tests and norecursedirs including packs, skills and bin


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
uv lock && uv sync --frozen
uv run james-launch --help
status=0; uv run james-launch nosuch verb --json || status=$?; test "$status" -eq 3
grep -q 'langgraph==1.2.24' pyproject.toml && grep -q 'james_launch.cli:main' pyproject.toml
python3 bin/verify_inputs.py pyproject
```

**Checkpoint**

```bash
git add -A && git commit -m "step 2: E1-T1 Create pyproject, pinned deps and a minimal CLI"
git tag step-02-create-pyproject-pinned-deps-and-a
```

### `E1-T2`: Build confirmed fact base and README

**Depends on:** E1-T0 · **Priority:** p0 · **Step:** 3

Source facts only from packs/facts/*.txt (resume v22, LinkedIn captures) and the diff file. Ids follow F-<ROLE>-NN (F-DEN-01 and so on) as the rubric cites them. Include exit_frame and the 5 received recommendations. Never read james-os.

**Files**
- `packs/facts/james-facts.json`
- `packs/facts/README.md`

**Acceptance**

1. **WHEN** `python3 bin/verify_inputs.py facts` runs **THE SYSTEM SHALL** find a list of facts each with id, value, source and a boolean confirmed field
2. **WHEN** a fact has confirmed false **THE SYSTEM SHALL** also list it as an open question id, never as a CLEAN-eligible fact
3. **WHEN** packs/facts/README.md is read **THE SYSTEM SHALL** state the sha256 of packs/templates/James-Loehr-Resume-v22.docx


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
python3 bin/verify_inputs.py facts
grep -q '611b5b8e479826542d8c209cc183ae1b7b8f29f73b604d3a038e72fbb7b599ea' packs/facts/README.md
```

**Checkpoint**

```bash
git add -A && git commit -m "step 3: E1-T2 Build confirmed fact base and README"
git tag step-03-build-confirmed-fact-base-and-read
```

### `E1-T3`: Write preferences file and open questions

**Depends on:** E1-T2 · **Priority:** p1 · **Step:** 4

Defaults from the design's Open Questions: notes capped at 200 characters until Premium is confirmed; adjacent lanes labeled, not excluded.

**Files**
- `packs/facts/james-preferences.json`
- `packs/facts/open-questions.md`

**Acceptance**

1. **WHEN** packs/facts/james-preferences.json is loaded **THE SYSTEM SHALL** carry sales_navigator, linkedin_tier and accepted_lanes keys with unknown values set to null
2. **WHEN** open-questions.md is read **THE SYSTEM SHALL** list questions Q23 to Q31 and the Fort Myers start date question


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
python3 bin/verify_inputs.py preferences
grep -q 'Q31' packs/facts/open-questions.md
grep -qi 'Fort Myers' packs/facts/open-questions.md
```

**Checkpoint**

```bash
git add -A && git commit -m "step 4: E1-T3 Write preferences file and open questions"
git tag step-04-write-preferences-file-and-open-qu
```

### `E1-T4`: Encode the 40-criterion rubric

**Depends on:** E1-T0 · **Priority:** p0 · **Step:** 5

Copy the table in the design's questionnaire section verbatim: ids, weights, sources, the 9-or-10 evidence column and the gap-to-9 column. Tier rules and the N/A rule go in README.md.

**Files**
- `packs/rubric/criteria-40.json`
- `packs/rubric/README.md`

**Acceptance**

1. **WHEN** criteria-40.json is loaded **THE SYSTEM SHALL** contain exactly 40 criteria, 5 in each of groups A to H, each with id, text, weight, source and anchor fields
2. **WHEN** the fit and actionability composites are read **THE SYSTEM SHALL** list fit as A,B,C,D,E,H1,H3,H5 and actionability as F,G,H2


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
python3 bin/verify_inputs.py rubric
```

**Checkpoint**

```bash
git add -A && git commit -m "step 5: E1-T4 Encode the 40-criterion rubric"
git tag step-05-encode-the-40-criterion-rubric
```

### `E1-T5`: Implement lint rules

**Depends on:** E1-T1 · **Priority:** p0 · **Step:** 6

Banned list from the Lane rules table. Outward artifacts are CLEAN.docx text, messages, notes, asks, packet.md and PACK.md. The fixture file holds banned phrases on purpose.

**Files**
- `workflows/langgraph/james_launch/lint.py`
- `workflows/langgraph/tests/test_lint.py`
- `workflows/langgraph/tests/fixtures/banned.md`

**Acceptance**

1. **WHEN** lint runs on text containing any banned phrase, an em dash, a dollar figure in an outward artifact or the string james-os **THE SYSTEM SHALL** report a FAIL naming the span
2. **WHEN** lint runs on text with '95% likely' lacking the exact disclaimer **THE SYSTEM SHALL** report a FAIL
3. **WHEN** lint runs on a JL_LLM_MODEL value containing flash **THE SYSTEM SHALL** report a FAIL
4. **WHEN** lint runs on files under tests/fixtures **THE SYSTEM SHALL** skip them as allowed exceptions


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
uv run pytest workflows/langgraph/tests/test_lint.py -q
```

**Checkpoint**

```bash
git add -A && git commit -m "step 6: E1-T5 Implement lint rules"
git tag step-06-implement-lint-rules
```

### `E1-T7`: Implement LLM client with Flash rejection

**Depends on:** E1-T1 · **Priority:** p0 · **Step:** 7

Plain httpx POST to JL_LLM_BASE_URL/chat/completions, temperature 0. Load .env with a small stdlib loader at module import; no python-dotenv dependency. JL_LLM_MODE=stub returns canned deterministic judgments with no network call.

**Files**
- `workflows/langgraph/james_launch/llm.py`
- `workflows/langgraph/tests/test_llm.py`

**Acceptance**

1. **WHEN** JL_LLM_MODEL contains flash in any case **THE SYSTEM SHALL** raise before any HTTP call
2. **WHEN** the endpoint errors **THE SYSTEM SHALL** return a BLOCKED:LLM result instead of raising into the graph
3. **WHEN** JL_LLM_MODE is stub **THE SYSTEM SHALL** return deterministic canned judgments with no HTTP call, for tests and the stubbed first-pack run


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
uv run pytest workflows/langgraph/tests/test_llm.py -q
```

**Checkpoint**

```bash
git add -A && git commit -m "step 7: E1-T7 Implement LLM client with Flash rejection"
git tag step-07-implement-llm-client-with-flash-re
```

### `E1-T6`: Implement deterministic scoring and tiers

**Depends on:** E1-T1, E1-T4, E1-T7 · **Priority:** p0 · **Step:** 8

G1, H1, H5, C1, C2 are deterministic rules; other criteria call llm.judge at temperature 0 (from E1-T7; stubbed in tests via JL_LLM_MODE=stub). Tiers A, B, C exactly as the design states.

**Files**
- `workflows/langgraph/james_launch/scoring.py`
- `workflows/langgraph/tests/test_scoring.py`
- `workflows/langgraph/tests/fixtures/role-sample.jsonl`

**Acceptance**

1. **WHEN** a role is scored **THE SYSTEM SHALL** emit 40 score entries each with score 0-10, an evidence string and an na flag
2. **WHEN** a 9 or 10 lacks a fact id, posting quote or research record **THE SYSTEM SHALL** cap it at 8
3. **WHEN** fewer than 30 criteria are scored **THE SYSTEM SHALL** assign tier C with gap_to_9.reason undersourced
4. **WHEN** the same role record is scored twice **THE SYSTEM SHALL** reuse the cached scores keyed by the record hash
5. **WHEN** the scoring module scores the same fixture twice in stub mode **THE SYSTEM SHALL** write byte-identical shortlist and selected files into two separate temporary directories with no timestamp field (asserted in test_scoring.py)


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
uv run pytest workflows/langgraph/tests/test_scoring.py -q
```

**Checkpoint**

```bash
git add -A && git commit -m "step 8: E1-T6 Implement deterministic scoring and tiers"
git tag step-08-implement-deterministic-scoring-an
```

---

## Before moving on

- [ ] Every task above is `done` in `tasks.json` and every verify line passed.
- [ ] Every task has its checkpoint tag.
- [ ] No verify command was edited.
