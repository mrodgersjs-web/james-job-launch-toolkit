# james-job-launch: Blueprint

> Shape: cli-library-mcp (CLI plus skills package). Runtime track: python. Emission mode: bundle. Date: 2026-11-30.
> Source of truth: `egm/design_draft.md` (Draft v2, reviewed). Versions: `pins.json` and `stack-research.md`. This blueprint does not redesign; where it is silent, the design rules.

## 1. Project Overview & Non-Goals

### Vision
A private repo James Loehr installs on his own Windows machine through Aside. It turns his v22 resume into a daily routine: find live roles, score them on 40 criteria, select up to 10, map every job line to evidence or a named gap, tailor a resume from confirmed facts, name 3 or more people per company, draft outreach, and verify each role with a simulated five-seat panel plus hosted Jev. Outcome measured: interviews per week, target 2.

### Users
- James Loehr (operator and his own approver).
- James's Aside agent (runs skills and the CLI).
- Mike (builds, hosts the gates, approves the push).

### Goals: v1 scope
Goals 1 to 6 of the design, each with its verify command, carried into section 9 tasks E1-T0 to E5-T1. Live research, live scoring, the real first pack, the push and the collaborator invite are in the Launch checklist, reported separately from the software build.

### Non-Goals: explicitly out of scope for v1
| Non-goal | Why | Trigger to revisit |
|---|---|---|
| Auto-apply | James applies himself | never in v1 |
| LinkedIn writes by the agent | identity guard, lane rules | James instructs his own agent per draft |
| Hiring-probability prediction | panel is a simulated composite | never |
| Hosted service | single user, local | more than one user |
| Sales Navigator InMail drafts | tier unknown | James confirms Sales Navigator |

### Success metrics
- `score file` reports 20 or more scored roles.
- `bash bin/verify.sh` exits 0 (software build).
- Launch checklist items L1 to L7 each recorded in EVIDENCE.md under Launch checklist (launch, reported separately).
- KPI ledger shows interviews per week against target 2.

## 2. Tech Stack

| Layer | Choice | Version source |
|---|---|---|
| Runtime | Python >=3.11,<4.0 (Windows recommended 3.12.16) | pins.json |
| Package manager | uv 0.13.10 | pins.json |
| Graph | LangGraph 1.2.24 (plain StateGraph, no LangChain wrappers) | pins.json |
| LLM client | httpx 0.29.0 against an OpenAI-compatible endpoint | pins.json llm_client_recommendation |
| Documents | python-docx 1.2.0 (stale on PyPI, still maintained; recorded) | pins.json |
| Scheduler (optional) | Windmill image ghcr.io/windmill-labs/windmill:1.891.0, CLI windmill-cli@1.892.0 | pins.json windmill |
| Primary scheduler | Aside routine | design |

### Compatibility check
langchain-core 1.8.5 needs Python >=3.11 and arrives with langgraph 1.2.24, which sets the floor at 3.11. langgraph-checkpoint-sqlite has no win_arm64 wheel, so it is not used. openai and langchain-openai are deliberately not installed.

## 3. Directory Structure

Exactly four top-level folders. Mike's words; never reversed. No top-level LICENSE.

```text
james-job-launch/
  bin/          james-launch, install.ps1, install.sh, verify.sh
  packs/        blueprints/, facts/, rubric/, templates/, jobs/, ledger/, deliverables/, jev/
  skills/       james-launch/, jl-*/, lucy-skills/, slopmonster/ (keeps its own LICENSE)
  workflows/    langgraph/james_launch/ + tests/, windmill/
  pyproject.toml  uv.lock  README.md  AGENTS.md  EVIDENCE.md  .gitignore  .env.example
```

## 4. Data Model

File based. Contracts (role record, person record, shortlist row, selected, per-role folder, receipt, verdict.json, JLState, ledger rows) are defined verbatim in the design's Data contracts and Ledger sections; tasks restate the parts they check.

## 5. API Design

CLI only: `james-launch <noun> <verb> [flags] --json`. Envelope `{ok, noun, verb, exit, data, receipts, holds, generated_at}`. Exit codes: 0 ok, 1 FAIL, 2 HOLD or DEFERRED, 3 usage, 4 blocked. Verbs as listed in the design's CLI grammar. No send or submit verb exists.

## 6. Frontend Architecture

NOT APPLICABLE (no UI).

## 7. Design System

NOT APPLICABLE.

## 8. Authentication & Authorization

No app auth. Repo access: James is a pull collaborator. Gates reached over the existing SSH path (`JL_GATE_HOST`). Secrets only in `.env`.

## 9. BUILD ORDER

One step equals one `tasks.json` task (a bare JSON array). Full blocks also live in the epic files; acceptance strings are identical. All verify commands run from `/Users/rig128gb/Developer/james-job-launch`. The software build gates only on committed inputs and stubbed services (JL_LLM_MODE=stub, no gate host, unreachable MiroFish); nothing in section 9 needs a live service, an outside party or an approval.

### Step map

| Step | Task | Title | Depends on | Checkpoint |
|---|---|---|---|---|
| 1 | E1-T0 | Verify provisioned inputs | none | `step-01-verify-provisioned-inputs` |
| 2 | E1-T1 | Create pyproject, pinned deps and a minimal CLI | E1-T0 | `step-02-create-pyproject-pinned-deps-and-a` |
| 3 | E1-T2 | Build confirmed fact base and README | E1-T0 | `step-03-build-confirmed-fact-base-and-read` |
| 4 | E1-T3 | Write preferences file and open questions | E1-T2 | `step-04-write-preferences-file-and-open-qu` |
| 5 | E1-T4 | Encode the 40-criterion rubric | E1-T0 | `step-05-encode-the-40-criterion-rubric` |
| 6 | E1-T5 | Implement lint rules | E1-T1 | `step-06-implement-lint-rules` |
| 7 | E1-T7 | Implement LLM client with Flash rejection | E1-T1 | `step-07-implement-llm-client-with-flash-re` |
| 8 | E1-T6 | Implement deterministic scoring and tiers | E1-T1, E1-T4, E1-T7 | `step-08-implement-deterministic-scoring-an` |
| 9 | E2-T1 | Define typed run state | E1-T1 | `step-09-define-typed-run-state` |
| 10 | E2-T2 | Implement gate_run transports and receipts | E2-T1 | `step-10-implement-gate-run-transports-and` |
| 11 | E2-T3 | Implement resume build and fact audit | E1-T0, E1-T2, E1-T5, E2-T1 | `step-11-implement-resume-build-and-fact-au` |
| 12 | E2-T4 | Implement panel and MiroFish client | E2-T2 | `step-12-implement-panel-and-mirofish-clien` |
| 13 | E2-T5 | Implement outreach drafting | E1-T5, E2-T2 | `step-13-implement-outreach-drafting` |
| 14 | E2-T6 | Implement ledger with lock and KPI | E2-T1 | `step-14-implement-ledger-with-lock-and-kpi` |
| 15 | E2-T7 | Implement graph nodes | E1-T6, E1-T7, E2-T3, E2-T4, E2-T5, E2-T6 | `step-15-implement-graph-nodes` |
| 16 | E2-T8 | Wire the StateGraph | E2-T7 | `step-16-wire-the-stategraph` |
| 17 | E2-T9 | Extend the CLI with every noun, envelope and exit codes | E2-T8 | `step-17-extend-the-cli-with-every-noun-env` |
| 18 | E3-T1 | Write front-door skill and routine contract | E2-T9 | `step-18-write-front-door-skill-and-routine` |
| 19 | E3-T2 | Write jl step skills, part 1 of 2 | E3-T1 | `step-19-write-jl-step-skills-part-1-of-2` |
| 20 | E3-T8 | Write jl step skills, part 2 of 2 | E3-T2 | `step-20-write-jl-step-skills-part-2-of-2` |
| 21 | E3-T3 | Verify the vendored Lucy corpus (documented exception) | E1-T0 | `step-21-verify-the-vendored-lucy-corpus-do` |
| 22 | E3-T4 | Verify vendored SlopMonster with its license (exception) | E1-T0 | `step-22-verify-vendored-slopmonster-with-i` |
| 23 | E3-T9 | Add validate research and validate shortlist commands | E2-T9 | `step-23-add-validate-research-and-validate` |
| 24 | E3-T10 | Add validate pack command with receipt checks | E3-T9 | `step-24-add-validate-pack-command-with-rec` |
| 25 | E3-T6 | Create Windmill config, compose and validator | E2-T9 | `step-25-create-windmill-config-compose-and` |
| 26 | E3-T11 | Create Windmill flows and schedules, schedules off | E3-T6 | `step-26-create-windmill-flows-and-schedule` |
| 27 | E3-T5 | Write bin launcher, installers and verifier | E2-T9, E3-T1, E3-T6, E3-T9, E3-T10 | `step-27-write-bin-launcher-installers-and` |
| 28 | E3-T7 | Update top-level docs and run the full gate | E3-T5, E3-T6, E3-T8, E3-T10, E3-T11 | `step-28-update-top-level-docs-and-run-the` |
| 29 | E4-T1 | Validate the committed research rows | E1-T0, E3-T9 | `step-29-validate-the-committed-research-ro` |
| 30 | E4-T2 | Score the committed rows with a stubbed LLM | E1-T6, E3-T9, E4-T1 | `step-30-score-the-committed-rows-with-a-st` |
| 31 | E4-T3 | Run the graph end to end on stubs | E2-T8, E3-T4, E3-T10, E4-T2 | `step-31-run-the-graph-end-to-end-on-stubs` |
| 32 | E5-T2 | Record evidence for every task before release | E3-T7, E4-T3 | `step-32-record-evidence-for-every-task-bef` |
| 33 | E5-T1 | Prepare release: tag v0.1.0 locally, no push | E5-T2 | `step-33-prepare-release-tag-v0-1-0-locally` |

It writes one build-evidence row per manifest task id (33 rows for this bundle) under the task table in EVIDENCE.md, while the verification stays id-based.

#### Step 1: Verify provisioned inputs (E1-T0)

**Do**
Check only; creates nothing. These inputs were provisioned by the parent on 2026-11-30 from James's v21 masters, the v22 build (packs/templates/build_v22.py) and the LinkedIn captures; see section 10 Bootstrap prerequisites. A missing or changed file stops the build here, before any step reads it. Files: none (git state only).

**Done when**
- [ ] WHEN the four resume templates are hashed THE SYSTEM SHALL match the recorded sha256 values exactly and fail with the path named when a file is missing or differs
- [ ] WHEN the provisioned facts, rubric, research and root files are listed THE SYSTEM SHALL find every one and fail naming any missing path
- [ ] WHEN .env.example is read THE SYSTEM SHALL declare JL_LLM_BASE_URL, JL_LLM_API_KEY, JL_LLM_MODEL, JL_GATE_HOST, MIROFISH_URL and ASIDE_SKILLS_DIR

**Verify**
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

#### Step 2: Create pyproject, pinned deps and a minimal CLI (E1-T1)

**Do**
Write pyproject.toml exactly as section 19.6 gives it (build backend setuptools, `[tool.setuptools.packages.find] where = ["workflows/langgraph"]`, console script `james-launch = "james_launch.cli:main"`, the pytest block). Use only specs from pins.json; no openai or langchain-openai. `uv sync` installs the package in editable mode, so tests import `james_launch`. cli.py is a minimal argparse stub: `--help` exits 0, any unknown noun or verb prints the envelope with exit 3. E2-T9 extends this same file. .gitignore and .env.example already exist (bootstrap prerequisites) and are not rewritten here. Files: `pyproject.toml`, `uv.lock`, `workflows/langgraph/james_launch/__init__.py`, `workflows/langgraph/james_launch/cli.py`.

**Done when**
- [ ] WHEN `uv lock && uv sync --frozen` runs THE SYSTEM SHALL exit 0 and install langgraph==1.2.24, pydantic==2.14.4, python-docx==1.2.0, httpx==0.29.0, pyyaml==6.0.4 and pytest==9.2.0 exactly as pins.json lists them
- [ ] WHEN `uv run james-launch --help` runs THE SYSTEM SHALL exit 0 through the console script `james_launch.cli:main`
- [ ] WHEN `uv run james-launch nosuch verb --json` runs THE SYSTEM SHALL exit 3 (usage)
- [ ] WHEN pyproject.toml is read THE SYSTEM SHALL contain `[tool.pytest.ini_options]` with testpaths workflows/langgraph/tests and norecursedirs including packs, skills and bin

**Verify**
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

#### Step 3: Build confirmed fact base and README (E1-T2)

**Do**
Source facts only from packs/facts/*.txt (resume v22, LinkedIn captures) and the diff file. Ids follow F-<ROLE>-NN (F-DEN-01 and so on) as the rubric cites them. Include exit_frame and the 5 received recommendations. Never read james-os. Files: `packs/facts/james-facts.json`, `packs/facts/README.md`.

**Done when**
- [ ] WHEN `python3 bin/verify_inputs.py facts` runs THE SYSTEM SHALL find a list of facts each with id, value, source and a boolean confirmed field
- [ ] WHEN a fact has confirmed false THE SYSTEM SHALL also list it as an open question id, never as a CLEAN-eligible fact
- [ ] WHEN packs/facts/README.md is read THE SYSTEM SHALL state the sha256 of packs/templates/James-Loehr-Resume-v22.docx

**Verify**
```bash
python3 bin/verify_inputs.py facts
grep -q '611b5b8e479826542d8c209cc183ae1b7b8f29f73b604d3a038e72fbb7b599ea' packs/facts/README.md
```

**Checkpoint**
```bash
git add -A && git commit -m "step 3: E1-T2 Build confirmed fact base and README"
git tag step-03-build-confirmed-fact-base-and-read
```

#### Step 4: Write preferences file and open questions (E1-T3)

**Do**
Defaults from the design's Open Questions: notes capped at 200 characters until Premium is confirmed; adjacent lanes labeled, not excluded. Files: `packs/facts/james-preferences.json`, `packs/facts/open-questions.md`.

**Done when**
- [ ] WHEN packs/facts/james-preferences.json is loaded THE SYSTEM SHALL carry sales_navigator, linkedin_tier and accepted_lanes keys with unknown values set to null
- [ ] WHEN open-questions.md is read THE SYSTEM SHALL list questions Q23 to Q31 and the Fort Myers start date question

**Verify**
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

#### Step 5: Encode the 40-criterion rubric (E1-T4)

**Do**
Copy the table in the design's questionnaire section verbatim: ids, weights, sources, the 9-or-10 evidence column and the gap-to-9 column. Tier rules and the N/A rule go in README.md. Files: `packs/rubric/criteria-40.json`, `packs/rubric/README.md`.

**Done when**
- [ ] WHEN criteria-40.json is loaded THE SYSTEM SHALL contain exactly 40 criteria, 5 in each of groups A to H, each with id, text, weight, source and anchor fields
- [ ] WHEN the fit and actionability composites are read THE SYSTEM SHALL list fit as A,B,C,D,E,H1,H3,H5 and actionability as F,G,H2

**Verify**
```bash
python3 bin/verify_inputs.py rubric
```

**Checkpoint**
```bash
git add -A && git commit -m "step 5: E1-T4 Encode the 40-criterion rubric"
git tag step-05-encode-the-40-criterion-rubric
```

#### Step 6: Implement lint rules (E1-T5)

**Do**
Banned list from the Lane rules table. Outward artifacts are CLEAN.docx text, messages, notes, asks, packet.md and PACK.md. The fixture file holds banned phrases on purpose. Files: `workflows/langgraph/james_launch/lint.py`, `workflows/langgraph/tests/test_lint.py`, `workflows/langgraph/tests/fixtures/banned.md`.

**Done when**
- [ ] WHEN lint runs on text containing any banned phrase, an em dash, a dollar figure in an outward artifact or the string james-os THE SYSTEM SHALL report a FAIL naming the span
- [ ] WHEN lint runs on text with '95% likely' lacking the exact disclaimer THE SYSTEM SHALL report a FAIL
- [ ] WHEN lint runs on a JL_LLM_MODEL value containing flash THE SYSTEM SHALL report a FAIL
- [ ] WHEN lint runs on files under tests/fixtures THE SYSTEM SHALL skip them as allowed exceptions

**Verify**
```bash
uv run pytest workflows/langgraph/tests/test_lint.py -q
```

**Checkpoint**
```bash
git add -A && git commit -m "step 6: E1-T5 Implement lint rules"
git tag step-06-implement-lint-rules
```

#### Step 7: Implement LLM client with Flash rejection (E1-T7)

**Do**
Plain httpx POST to JL_LLM_BASE_URL/chat/completions, temperature 0. Load .env with a small stdlib loader at module import; no python-dotenv dependency. JL_LLM_MODE=stub returns canned deterministic judgments with no network call. Files: `workflows/langgraph/james_launch/llm.py`, `workflows/langgraph/tests/test_llm.py`.

**Done when**
- [ ] WHEN JL_LLM_MODEL contains flash in any case THE SYSTEM SHALL raise before any HTTP call
- [ ] WHEN the endpoint errors THE SYSTEM SHALL return a BLOCKED:LLM result instead of raising into the graph
- [ ] WHEN JL_LLM_MODE is stub THE SYSTEM SHALL return deterministic canned judgments with no HTTP call, for tests and the stubbed first-pack run

**Verify**
```bash
uv run pytest workflows/langgraph/tests/test_llm.py -q
```

**Checkpoint**
```bash
git add -A && git commit -m "step 7: E1-T7 Implement LLM client with Flash rejection"
git tag step-07-implement-llm-client-with-flash-re
```

#### Step 8: Implement deterministic scoring and tiers (E1-T6)

**Do**
G1, H1, H5, C1, C2 are deterministic rules; other criteria call llm.judge at temperature 0 (from E1-T7; stubbed in tests via JL_LLM_MODE=stub). Tiers A, B, C exactly as the design states. Files: `workflows/langgraph/james_launch/scoring.py`, `workflows/langgraph/tests/test_scoring.py` (includes a determinism test: score the same fixture twice into two tmp_path dirs and compare bytes), `workflows/langgraph/tests/fixtures/role-sample.jsonl`.

**Done when**
- [ ] WHEN a role is scored THE SYSTEM SHALL emit 40 score entries each with score 0-10, an evidence string and an na flag
- [ ] WHEN a 9 or 10 lacks a fact id, posting quote or research record THE SYSTEM SHALL cap it at 8
- [ ] WHEN fewer than 30 criteria are scored THE SYSTEM SHALL assign tier C with gap_to_9.reason undersourced
- [ ] WHEN the same role record is scored twice THE SYSTEM SHALL reuse the cached scores keyed by the record hash
- [ ] WHEN the scoring module scores the same fixture twice in stub mode THE SYSTEM SHALL write byte-identical shortlist and selected files into two separate temporary directories with no timestamp field (asserted in test_scoring.py)

**Verify**
```bash
uv run pytest workflows/langgraph/tests/test_scoring.py -q
```

**Checkpoint**
```bash
git add -A && git commit -m "step 8: E1-T6 Implement deterministic scoring and tiers"
git tag step-08-implement-deterministic-scoring-an
```

#### Step 9: Define typed run state (E2-T1)

**Do**
TypedDict plus run-id helper `<date>-<hhmm>[-b]`. Files: `workflows/langgraph/james_launch/state.py`, `workflows/langgraph/tests/test_state.py`.

**Done when**
- [ ] WHEN JLState is imported THE SYSTEM SHALL expose the keys run_id, date, paths, facts, rubric, candidates, scored, selected, role_packs, kpis, holds, receipts and status_counts
- [ ] WHEN a run id is minted twice in the same minute THE SYSTEM SHALL append -b to the second

**Verify**
```bash
uv run pytest workflows/langgraph/tests/test_state.py -q
```

**Checkpoint**
```bash
git add -A && git commit -m "step 9: E2-T1 Define typed run state"
git tag step-09-define-typed-run-state
```

#### Step 10: Implement gate_run transports and receipts (E2-T2)

**Do**
One function gate_run(command, artifact) -> receipt, order local, ssh, none. Receipt schema from the design's Data contracts. Tests stub subprocess. Offline mode: when JL_GATE_MODE=offline, gate_run returns a DEFERRED receipt with transport offline for s1gate, jev_image and jev_median3 and never calls a local binary or ssh; receipts go under <JL_ROOT>/packs when JL_ROOT is set (section 10). Negative tests: a fake local gate binary on PATH in offline mode still yields DEFERRED; a JL_ROOT run leaves the repo tree clean. Files: `workflows/langgraph/james_launch/gates.py`, `workflows/langgraph/tests/test_gates.py`.

**Done when**
- [ ] WHEN a gate binary exists locally THE SYSTEM SHALL run it with transport local and write a receipt with subject <artifact-id>:<sha12>
- [ ] WHEN the binary is absent and JL_GATE_HOST is set THE SYSTEM SHALL send the artifact over ssh stdin and record transport ssh
- [ ] WHEN neither is available THE SYSTEM SHALL write a DEFERRED receipt with transport none and never PASS
- [ ] WHEN JL_GATE_MODE is offline THE SYSTEM SHALL return DEFERRED receipts with transport offline for s1gate, jev_image and jev_median3 without calling any local binary or ssh, even when a fake gate binary is on PATH
- [ ] WHEN JL_ROOT is set THE SYSTEM SHALL write every receipt under <JL_ROOT>/packs and leave the repo tree unchanged

**Verify**
```bash
uv run pytest workflows/langgraph/tests/test_gates.py -q
```

**Checkpoint**
```bash
git add -A && git commit -m "step 10: E2-T2 Implement gate_run transports and receipts"
git tag step-10-implement-gate-run-transports-and
```

#### Step 11: Implement resume build and fact audit (E2-T3)

**Do**
Replace paragraphs in place with python-docx. REVIEW-RED adds up to two red (FF0000) UNCONFIRMED bullets. Page-1 term mirror coverage goes to jd-map.md. Files: `workflows/langgraph/james_launch/resume.py`, `workflows/langgraph/tests/test_resume.py`.

**Done when**
- [ ] WHEN CLEAN text contains a numeral not in a confirmed fact THE SYSTEM SHALL write HOLD:FACT_AUDIT with the offending span and not write CLEAN.docx
- [ ] WHEN CLEAN text contains a [bracket] THE SYSTEM SHALL fail the fact audit
- [ ] WHEN a resume builds from packs/templates/James-Loehr-Resume-v22.docx THE SYSTEM SHALL keep the template file sha256 unchanged

**Verify**
```bash
uv run pytest workflows/langgraph/tests/test_resume.py -q
python3 bin/verify_inputs.py hashes
```

**Checkpoint**
```bash
git add -A && git commit -m "step 11: E2-T3 Implement resume build and fact audit"
git tag step-11-implement-resume-build-and-fact-au
```

#### Step 12: Implement panel and MiroFish client (E2-T4)

**Do**
HTTP sequence and timeouts exactly as the design lists; 2 retries on connection errors, none on 4xx. Tests use an httpx MockTransport. When JL_GATE_MODE=offline, panel.py uses local_panel with no HTTP call. advance_rate_pct = 100 x ADVANCE seats / 5; tests: four ADVANCE seats gives 80 and is not PASS, five gives 100. Files: `workflows/langgraph/james_launch/panel.py`, `workflows/langgraph/tests/test_panel.py`.

**Done when**
- [ ] WHEN composite >= 95 AND advance_rate_pct >= 95 (advance_rate_pct = 100 x seats with ADVANCE / 5) AND both Jev medians >= 0.90 THE SYSTEM SHALL set status PASS
- [ ] WHEN four of five seats return ADVANCE THE SYSTEM SHALL record advance_rate_pct 80 and not PASS; WHEN five return ADVANCE it SHALL record 100
- [ ] WHEN MiroFish is unreachable THE SYSTEM SHALL fall back to local_panel and set status DEFERRED_MIROFISH
- [ ] WHEN three iterations end below the rule THE SYSTEM SHALL set HOLD and never PASS
- [ ] WHEN verdict.json is written THE SYSTEM SHALL carry metric_type simulated_panel_composite and the exact disclaimer
- [ ] WHEN JL_GATE_MODE is offline THE SYSTEM SHALL use local_panel with no HTTP call and set status DEFERRED_MIROFISH

**Verify**
```bash
uv run pytest workflows/langgraph/tests/test_panel.py -q
```

**Checkpoint**
```bash
git add -A && git commit -m "step 12: E2-T4 Implement panel and MiroFish client"
git tag step-12-implement-panel-and-mirofish-clien
```

#### Step 13: Implement outreach drafting (E2-T5)

**Do**
Recommendation ask only for peers and would-report-to contacts. No send function exists. Files: `workflows/langgraph/james_launch/outreach.py`, `workflows/langgraph/tests/test_outreach.py`.

**Done when**
- [ ] WHEN a note is drafted THE SYSTEM SHALL keep it at 200 characters or fewer and a DM at 120 words or fewer
- [ ] WHEN Sales Navigator is not confirmed THE SYSTEM SHALL set inmail to null
- [ ] WHEN a message fails SlopMonster after 2 rewrites THE SYSTEM SHALL mark it FAIL

**Verify**
```bash
uv run pytest workflows/langgraph/tests/test_outreach.py -q
```

**Checkpoint**
```bash
git add -A && git commit -m "step 13: E2-T5 Implement outreach drafting"
git tag step-13-implement-outreach-drafting
```

#### Step 14: Implement ledger with lock and KPI (E2-T6)

**Do**
Append-only jsonl; rows from a withdrawn run are excluded by run id. Files: `workflows/langgraph/james_launch/ledger.py`, `workflows/langgraph/james_launch/kpi.py`, `workflows/langgraph/tests/test_ledger.py`, `workflows/langgraph/tests/test_kpi.py`, `workflows/langgraph/tests/fixtures/ledger/`.

**Done when**
- [ ] WHEN two writers append at once THE SYSTEM SHALL serialize through packs/ledger/.lock and keep every row
- [ ] WHEN kpi runs on the fixture ledger THE SYSTEM SHALL report interviews against target 2, response rate, networking share and next_change from the decision table
- [ ] WHEN the ledger is empty THE SYSTEM SHALL return zeros with empty_ledger true

**Verify**
```bash
uv run pytest workflows/langgraph/tests/test_ledger.py workflows/langgraph/tests/test_kpi.py -q
```

**Checkpoint**
```bash
git add -A && git commit -m "step 14: E2-T6 Implement ledger with lock and KPI"
git tag step-14-implement-ledger-with-lock-and-kpi
```

#### Step 15: Implement graph nodes (E2-T7)

**Do**
One function per node in the Node contracts table, each returning a partial JLState update and appending receipts. Files: `workflows/langgraph/james_launch/nodes.py`, `workflows/langgraph/tests/test_nodes.py`.

**Done when**
- [ ] WHEN discover reads a row failing the role schema THE SYSTEM SHALL drop it and write a lint FAIL receipt
- [ ] WHEN a role posting is over 30 days old without recency_override THE SYSTEM SHALL label it knockout
- [ ] WHEN fewer than 3 contacts cover 2 relationship categories THE SYSTEM SHALL set HOLD:CONTACTS naming the missing categories

**Verify**
```bash
uv run pytest workflows/langgraph/tests/test_nodes.py -q
```

**Checkpoint**
```bash
git add -A && git commit -m "step 15: E2-T7 Implement graph nodes"
git tag step-15-implement-graph-nodes
```

#### Step 16: Wire the StateGraph (E2-T8)

**Do**
Edges discover, knockouts, score40, rank_select, per-role chain, pack, kpi, followup. Role status is the worst item status. Files: `workflows/langgraph/james_launch/graph.py`, `workflows/langgraph/tests/test_graph.py`.

**Done when**
- [ ] WHEN the graph runs on the fixture research THE SYSTEM SHALL write a per-role folder for every selected role including held ones
- [ ] WHEN one role holds THE SYSTEM SHALL still complete every other role and reach pack

**Verify**
```bash
uv run pytest workflows/langgraph/tests/test_graph.py -q
```

**Checkpoint**
```bash
git add -A && git commit -m "step 16: E2-T8 Wire the StateGraph"
git tag step-16-wire-the-stategraph
```

#### Step 17: Extend the CLI with every noun, envelope and exit codes (E2-T9)

**Do**
Extends the cli.py stub from E1-T1 to the full grammar of the design CLI section. doctor reports linkedin_identity unknown and linkedin_batch3 unknown. The process exit status always equals the envelope exit field. Honors JL_ROOT and JL_GATE_MODE per section 10 (process environment overrides .env); every mutable output (deliverables, ledger, shortlist.jsonl, selected.json) resolves under <JL_ROOT>/packs when set. Negative tests: JL_ROOT redirects a run and leaves the repo tree clean; offline mode with a fake gate binary on PATH still records DEFERRED. Files: `workflows/langgraph/james_launch/cli.py`, `workflows/langgraph/tests/test_cli.py (asserts data.run_id in the run start envelope)`.

**Done when**
- [ ] WHEN any command runs with --json THE SYSTEM SHALL print the envelope with ok, noun, verb, exit, data, receipts, holds and generated_at
- [ ] WHEN an unknown verb is given THE SYSTEM SHALL exit 3
- [ ] WHEN the CLI help is listed THE SYSTEM SHALL expose no send or submit verb
- [ ] WHEN JL_ROOT is set THE SYSTEM SHALL write deliverables, ledger, shortlist.jsonl and selected.json under <JL_ROOT>/packs, read provisioned inputs from the repo, and leave git status clean; process environment overrides .env
- [ ] WHEN JL_GATE_MODE is offline and a fake gate binary is on PATH THE SYSTEM SHALL still record DEFERRED receipts
- [ ] WHEN `run start` succeeds THE SYSTEM SHALL return data.run_id equal to the folder name under <JL_ROOT>/packs/deliverables

**Verify**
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

#### Step 18: Write front-door skill and routine contract (E3-T1)

**Do**
Front door routes to the jl-* step skills. Routine never sends; it hands James held drafts and names a non-Flash model. Files: `skills/james-launch/SKILL.md`, `skills/james-launch/ROUTINE.md`.

**Done when**
- [ ] WHEN ROUTINE.md is read THE SYSTEM SHALL state the identity guard for james-loehr-b40ab069 with exit 4 and LINKEDIN:BLOCKED on any mismatch, login, checkpoint, CAPTCHA or HTTP 999
- [ ] WHEN ROUTINE.md is read THE SYSTEM SHALL state the daily caps 10 notes or DMs, 15 follows, 5 comments and 3 contacts per company per 24 hours

**Verify**
```bash
grep -q 'james-loehr-b40ab069' skills/james-launch/ROUTINE.md
grep -q 'LINKEDIN:BLOCKED' skills/james-launch/ROUTINE.md
uv run james-launch lint check --path skills/james-launch --json
```

**Checkpoint**
```bash
git add -A && git commit -m "step 18: E3-T1 Write front-door skill and routine contract"
git tag step-18-write-front-door-skill-and-routine
```

#### Step 19: Write jl step skills, part 1 of 2 (E3-T2)

**Do**
Each skill calls one CLI noun-verb and names its output file. Five files only. Files: `skills/jl-discover/SKILL.md`, `skills/jl-score40/SKILL.md`, `skills/jl-jd-reverse/SKILL.md`, `skills/jl-resume/SKILL.md`, `skills/jl-contacts/SKILL.md`.

**Done when**
- [ ] WHEN the skills folder is listed THE SYSTEM SHALL contain SKILL.md for jl-discover, jl-score40, jl-jd-reverse, jl-resume and jl-contacts
- [ ] WHEN any of these SKILL.md files names a CLI command THE SYSTEM SHALL name exactly one noun-verb pair and its output file
- [ ] WHEN lint runs over these files THE SYSTEM SHALL report no FAIL

**Verify**
```bash
for s in discover score40 jd-reverse resume contacts; do test -f skills/jl-$s/SKILL.md || exit 1; done
uv run james-launch lint check --path skills --json
```

**Checkpoint**
```bash
git add -A && git commit -m "step 19: E3-T2 Write jl step skills, part 1 of 2"
git tag step-19-write-jl-step-skills-part-1-of-2
```

#### Step 20: Write jl step skills, part 2 of 2 (E3-T8)

**Do**
Same pattern as E3-T2. jl-apply states James submits applications himself; no skill sends or submits. Files: `skills/jl-outreach/SKILL.md`, `skills/jl-mirofish/SKILL.md`, `skills/jl-apply/SKILL.md`, `skills/jl-followup/SKILL.md`, `skills/jl-kpi/SKILL.md`.

**Done when**
- [ ] WHEN the skills folder is listed THE SYSTEM SHALL contain SKILL.md for jl-outreach, jl-mirofish, jl-apply, jl-followup and jl-kpi
- [ ] WHEN jl-apply/SKILL.md is read THE SYSTEM SHALL state that James submits applications himself
- [ ] WHEN lint runs over these files THE SYSTEM SHALL report no FAIL

**Verify**
```bash
for s in outreach mirofish apply followup kpi; do test -f skills/jl-$s/SKILL.md || exit 1; done
grep -qi 'James submits' skills/jl-apply/SKILL.md
uv run james-launch lint check --path skills --json
```

**Checkpoint**
```bash
git add -A && git commit -m "step 20: E3-T8 Write jl step skills, part 2 of 2"
git tag step-20-write-jl-step-skills-part-2-of-2
```

#### Step 21: Verify the vendored Lucy corpus (documented exception) (E3-T3)

**Do**
DOCUMENTED EXCEPTION to the five-file rule: these files were copied verbatim on 2026-11-30 from ~/.omp/agent/skills/lucy-skills/ (copied, not authored), plus NOTICE.md. This task authors nothing; it proves the copy is exactly the allowlist. Allowlist: NOTICE.md, SKILL.md, playbooks/interview-practice.md, playbooks/optimize-linkedin.md, scripts/linkedin_profile_audit.js, scripts/outreach_lint.mjs, scripts/packet_lint.mjs, scripts/profile_keyword_gap.py, scripts/selftest.mjs, scripts/tailor_resume.py, scripts/warm_network_scan.js, sub-skills/career-growth.md, sub-skills/interview.md, sub-skills/job-lane/apply-run.md, sub-skills/job-lane/apply-standard.md, sub-skills/job-lane/daily-rhythm.md, sub-skills/job-lane/interview-traject.md, sub-skills/job-lane/outreach.md, sub-skills/job-lane/warm-network.md, sub-skills/job-search.md, sub-skills/linkedin-activity.md, sub-skills/linkedin-profile/_principles-mistakes-contradictions.md, sub-skills/linkedin-profile/about.md, sub-skills/linkedin-profile/banner.md, sub-skills/linkedin-profile/contact-privacy.md, sub-skills/linkedin-profile/creator-other.md, sub-skills/linkedin-profile/custom-url.md, sub-skills/linkedin-profile/discoverability.md, sub-skills/linkedin-profile/education.md, sub-skills/linkedin-profile/experience.md, sub-skills/linkedin-profile/featured.md, sub-skills/linkedin-profile/headline.md, sub-skills/linkedin-profile/licenses-certs.md, sub-skills/linkedin-profile/location-preferences.md, sub-skills/linkedin-profile/open-to-work.md, sub-skills/linkedin-profile/photo.md, sub-skills/linkedin-profile/recommendations.md, sub-skills/linkedin-profile/recruiter-settings.md, sub-skills/linkedin-profile/skills.md, sub-skills/linkedin-profile/verification.md, sub-skills/positioning.md, sub-skills/resume.md, sub-skills/salary-negotiation.md. If a file is missing, recopy only that file from the source path. bin/verify_inputs.py lucy_allowlist and slop_allowlist compare the discovered file set with the exact expected set and print missing and unexpected paths; workflows/langgraph/tests/test_verify_inputs.py covers a tmp tree with a missing sub-skill and one with an unexpected file (both exit 1). Files: `skills/lucy-skills/** (vendored exception: exact 43-file allowlist in the Do text)`, `workflows/langgraph/tests/test_verify_inputs.py`.

**Done when**
- [ ] WHEN skills/lucy-skills is listed THE SYSTEM SHALL contain exactly the 43 allowlisted files, no more and no fewer, and bin/verify_inputs.py lucy_allowlist SHALL print every missing and unexpected path and exit 1 on any difference
- [ ] WHEN the folder is listed THE SYSTEM SHALL contain no state/ folder and no *.bak* file

**Verify**
```bash
python3 bin/verify_inputs.py lucy_allowlist
test -z "$(find skills/lucy-skills \( -path '*state*' -o -name '*.bak*' \) -print)"
uv run pytest workflows/langgraph/tests/test_verify_inputs.py -q
```

**Checkpoint**
```bash
git add -A && git commit -m "step 21: E3-T3 Verify the vendored Lucy corpus (documented exception)"
git tag step-21-verify-the-vendored-lucy-corpus-do
```

#### Step 22: Verify vendored SlopMonster with its license (exception) (E3-T4)

**Do**
DOCUMENTED EXCEPTION: copied verbatim on 2026-11-30 from ~/Developer/SlopMonster (MIT); LICENSE stays inside this folder (sha256 c0f18cfb62c0745fc89316fd691678f594dcf06b9a018ee2c78a5f202e214ab0), never at repo top level. Allowlist: LICENSE, NOTICE.md, README.md, SKILL.md, references/principles.md, references/signs-of-ai-writing.md, references/sources.md, tools/cleanse.sh, tools/deslop.py. Files: `skills/slopmonster/** (vendored exception: exact 9-file allowlist in the Do text)`.

**Done when**
- [ ] WHEN skills/slopmonster is listed THE SYSTEM SHALL contain exactly the 9 allowlisted files including LICENSE, no more and no fewer, and exit 1 naming any missing or unexpected path
- [ ] WHEN deslop.py runs on clean sample text THE SYSTEM SHALL exit 0

**Verify**
```bash
python3 bin/verify_inputs.py slop_allowlist
python3 bin/verify_inputs.py license
D=$(mktemp); echo 'James led airport operations across twelve sites.' > "$D" && python3 skills/slopmonster/tools/deslop.py "$D"
```

**Checkpoint**
```bash
git add -A && git commit -m "step 22: E3-T4 Verify vendored SlopMonster with its license (exception)"
git tag step-22-verify-vendored-slopmonster-with-i
```

#### Step 23: Add validate research and validate shortlist commands (E3-T9)

**Do**
Adds the `validate` noun to cli.py. Tests cover: missing field, a malformed posted_date, a verified_at in each accepted Z form plus one malformed value, duplicate id, a row with 39 scores, 11 selected, a wrong shortfall. Each failure case asserts exit 1 and the envelope exit 1. Files: `workflows/langgraph/james_launch/validate.py`, `workflows/langgraph/james_launch/cli.py`, `workflows/langgraph/tests/test_validate_research.py`, `workflows/langgraph/tests/fixtures/bad-research/slice-x.jsonl`, `workflows/langgraph/tests/fixtures/bad-shortlist/shortlist.jsonl`.

**Done when**
- [ ] WHEN `validate research --in <dir>` reads rows THE SYSTEM SHALL check every role row against the design role schema (id, company, title, url, posted_date, verified_at as a UTC ISO 8601 datetime with the committed Z forms, must_haves, lane), reject duplicate ids, and exit 1 naming each bad row
- [ ] WHEN `validate shortlist` reads packs/jobs/shortlist.jsonl and selected.json THE SYSTEM SHALL require 40 score entries per row, tiers A, B or C, at most 10 selected, and selected.shortfall equal to the integer max(0, 10 - count of selected tier A or B roles); tier C never fills by default and a flagged tier C fill does not reduce shortfall when that count is below 10, else exit 1
- [ ] WHEN validation fails THE SYSTEM SHALL preserve the failing exit code in both the process status and the envelope exit field

**Verify**
```bash
uv run pytest workflows/langgraph/tests/test_validate_research.py -q
uv run james-launch validate research --in packs/jobs/research --json
D=$(mktemp); status=0; uv run james-launch validate research --in workflows/langgraph/tests/fixtures/bad-research --json > "$D" || status=$?; test "$status" -eq 1 && python3 bin/verify_inputs.py envelope "$D" 1
```

**Checkpoint**
```bash
git add -A && git commit -m "step 23: E3-T9 Add validate research and validate shortlist commands"
git tag step-23-add-validate-research-and-validate
```

#### Step 24: Add validate pack command with receipt checks (E3-T10)

**Do**
Failure fixtures: missing receipt file, wrong metric_type, stale PACK.md from an older run id. Each asserts exit 1. Files: `workflows/langgraph/james_launch/validate.py`, `workflows/langgraph/tests/test_validate_pack.py`, `workflows/langgraph/tests/fixtures/bad-pack/`.

**Done when**
- [ ] WHEN `validate pack --dir <deliverables> --run <run-id> --ledger <ledger-dir>` runs THE SYSTEM SHALL use --run (else the newest run id in <ledger-dir>/runs.jsonl), require PACK.md in that run folder and ignore older run folders; on failure the envelope names the error identifier (missing_receipt, wrong_metric_type, stale_pack) and the offending path
- [ ] WHEN a role verdict.json is read THE SYSTEM SHALL require metric_type simulated_panel_composite, a status in PASS, HOLD, FAIL or DEFERRED_*, and every listed receipt path to exist, else exit 1 with error identifier missing_receipt naming the missing path
- [ ] WHEN PACK.md belongs to an older run id than the current run THE SYSTEM SHALL exit 1 with error identifier stale_pack

**Verify**
```bash
uv run pytest workflows/langgraph/tests/test_validate_pack.py -q
D=$(mktemp); status=0; uv run james-launch validate pack --dir workflows/langgraph/tests/fixtures/bad-pack --run fixture-run-1 --ledger workflows/langgraph/tests/fixtures/bad-pack/ledger --json > "$D" || status=$?; test "$status" -eq 1 && python3 bin/verify_inputs.py envelope "$D" 1 missing_receipt
```

**Checkpoint**
```bash
git add -A && git commit -m "step 24: E3-T10 Add validate pack command with receipt checks"
git tag step-24-add-validate-pack-command-with-rec
```

#### Step 25: Create Windmill config, compose and validator (E3-T6)

**Do**
Layout and pins from pins.json windmill block. folder.meta.yaml is written by E3-T11 with the flows. validate.py passes on an empty f/ tree and fails on bad fixtures written to tmp_path in the test. Import (wmill sync push) is a launch checklist item, not a gate. Files: `workflows/windmill/wmill.yaml`, `workflows/windmill/docker-compose.yml`, `workflows/windmill/README.md`, `workflows/windmill/validate.py`, `workflows/langgraph/tests/test_windmill_validate.py`.

**Done when**
- [ ] WHEN validate.py runs THE SYSTEM SHALL confirm wmill.yaml has nonDottedPaths true, every flow lives under f/james_launch/<name>__flow/flow.yaml and every schedule has a 6-field cron and enabled false
- [ ] WHEN validate.py runs on a fixture schedule with enabled true or a 5-field cron THE SYSTEM SHALL exit non-zero
- [ ] WHEN docker-compose.yml is read THE SYSTEM SHALL pin image ghcr.io/windmill-labs/windmill:1.891.0

**Verify**
```bash
uv run python workflows/windmill/validate.py
grep -q 'ghcr.io/windmill-labs/windmill:1.891.0' workflows/windmill/docker-compose.yml
uv run pytest workflows/langgraph/tests/test_windmill_validate.py -q
```

**Checkpoint**
```bash
git add -A && git commit -m "step 25: E3-T6 Create Windmill config, compose and validator"
git tag step-25-create-windmill-config-compose-and
```

#### Step 26: Create Windmill flows and schedules, schedules off (E3-T11)

**Do**
Raw-sync layout per pins.json; 6-field cron starting with seconds; enabled: false on both schedules. Documented exception (like the vendoring tasks): this step writes 15 layout artifacts as vendored-layout files, not authored modules: 9 script artifacts (daily, weekly and artifact_gate, each as .sh plus its .script.yaml metadata sidecar and .script.lock sidecar, the raw-sync contract), 3 flow.yaml, 2 schedule.yaml and folder.meta.yaml. validate.py and bin/verify_inputs.py windmill_scripts check both sidecars exist for each named script. Files: `workflows/windmill/f/james_launch/folder.meta.yaml`, `workflows/windmill/f/james_launch/{daily,weekly_review,artifact_gate}__flow/flow.yaml (3)`, `workflows/windmill/f/james_launch/scripts/{daily,weekly,artifact_gate}.sh + .script.yaml + .script.lock (9, generated triples)`, `workflows/windmill/f/james_launch/{weekday_morning,weekly}.schedule.yaml (2)`.

**Done when**
- [ ] WHEN validate.py runs THE SYSTEM SHALL find daily, weekly_review and artifact_gate flows and two schedules, all enabled false
- [ ] WHEN the scripts folder is read THE SYSTEM SHALL contain the three named readable scripts (daily.sh, weekly.sh, artifact_gate.sh), each with its .script.yaml and .script.lock sidecars, each invoking bin/james-launch with only draft-safe verbs and none containing send, submit, publish or post (bin/verify_inputs.py windmill_scripts)

**Verify**
```bash
uv run python workflows/windmill/validate.py
test "$(find workflows/windmill/f/james_launch -name flow.yaml | wc -l | tr -d ' ')" -eq 3
python3 bin/verify_inputs.py windmill_scripts
```

**Checkpoint**
```bash
git add -A && git commit -m "step 26: E3-T11 Create Windmill flows and schedules, schedules off"
git tag step-26-create-windmill-flows-and-schedule
```

#### Step 27: Write bin launcher, installers and verifier (E3-T5)

**Do**
install.ps1 offers the pinned uv command from pins.json uv_windows_install_command. Skills are copied, never symlinked, into ASIDE_SKILLS_DIR (default: the Aside skills folder). bin/verify.sh is the section 20.1 gate body; its shortlist validation runs only when packs/jobs/shortlist.jsonl exists (E4-T2 creates it), so the step-28 gate passes before step 30. Files: `bin/james-launch`, `bin/install.ps1`, `bin/install.sh`, `bin/verify.sh`.

**Done when**
- [ ] WHEN bin/install.sh runs on macOS THE SYSTEM SHALL run uv sync --frozen, copy (not symlink) skills into the target Aside skills folder and run doctor
- [ ] WHEN git, Python 3.11+ or uv is missing THE SYSTEM SHALL stop with a named message
- [ ] WHEN bin/verify.sh runs THE SYSTEM SHALL run pytest, lint, doctor, the Windmill schema check, the four-folder and no-license check, and research and pack validation on stubs plus shortlist validation when packs/jobs/shortlist.jsonl exists (E4-T2 creates it), and exit 0 only if all pass

**Verify**
```bash
test -x bin/verify.sh && test -x bin/james-launch && bin/james-launch --help >/dev/null
ASIDE_SKILLS_DIR=$(mktemp -d) bash bin/install.sh --dry-run
grep -q 'uv sync --frozen' bin/install.ps1
uv run james-launch doctor check --json
grep -q 'validate pack' bin/verify.sh && grep -q 'windmill/validate.py' bin/verify.sh
```

**Checkpoint**
```bash
git add -A && git commit -m "step 27: E3-T5 Write bin launcher, installers and verifier"
git tag step-27-write-bin-launcher-installers-and
```

#### Step 28: Update top-level docs and run the full gate (E3-T7)

**Do**
README.md and AGENTS.md exist as bootstrap prerequisites; this step updates README.md (install and the command table) and verifies AGENTS.md at the root carries the lane rules without editing it (the root file is the fuller one and is not replaced by workspace/AGENTS.md, which is the shorter mirror). EVIDENCE.md is updated in E5-T2. Files: `README.md`.

**Done when**
- [ ] WHEN the repo root is enumerated with Python, excluding only .git and .venv, THE SYSTEM SHALL find exactly bin, packs, skills and workflows
- [ ] WHEN the repo root is listed THE SYSTEM SHALL contain no top-level LICENSE file
- [ ] WHEN bin/verify.sh runs THE SYSTEM SHALL exit 0

**Verify**
```bash
python3 bin/verify_inputs.py four_folders
grep -q 'james-loehr-b40ab069' AGENTS.md && grep -q 'Never submit an application' AGENTS.md && test -f CLAUDE.md
bash bin/verify.sh
```

**Checkpoint**
```bash
git add -A && git commit -m "step 28: E3-T7 Update top-level docs and run the full gate"
git tag step-28-update-top-level-docs-and-run-the
```

#### Step 29: Validate the committed research rows (E4-T1)

**Do**
The 40 rows were researched from employer pages on 2026-11-30 (slices 1 to 3 plus the slice-1 override) and are committed inputs. No live fetch in the build. Write a short README naming the slices and counts. Files: `packs/jobs/research/README.md`.

**Done when**
- [ ] WHEN `validate research` runs on packs/jobs/research THE SYSTEM SHALL report data.count equal to 40 valid role rows and exit 0
- [ ] WHEN a people row is read THE SYSTEM SHALL carry linkedin_verified false in this build
- [ ] WHEN packs/jobs/research/README.md is read THE SYSTEM SHALL record the row count and that live research refresh is a launch checklist item

**Verify**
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

#### Step 30: Score the committed rows with a stubbed LLM (E4-T2)

**Do**
Stubbed scoring proves the pipeline; never hand-edit scores. The task run sets no JL_ROOT, so it writes the declared repo files packs/jobs/shortlist.jsonl and packs/jobs/selected.json; the section 20.1 gate never runs scoring without JL_ROOT. The live rescoring with the real model is a launch checklist item and overwrites these files then. Files: `packs/jobs/shortlist.jsonl`, `packs/jobs/selected.json`.

**Done when**
- [ ] WHEN `score file` runs on the research folder with JL_LLM_MODE stub and no JL_ROOT THE SYSTEM SHALL report data.count 40 and write the repo files packs/jobs/shortlist.jsonl and packs/jobs/selected.json
- [ ] WHEN `validate shortlist` runs THE SYSTEM SHALL exit 0, which proves 40 scores per row, at most 10 selected and a correct shortfall

**Verify**
```bash
D=$(mktemp -d); s=0; JL_LLM_MODE=stub JL_GATE_MODE=offline uv run james-launch score file --in packs/jobs/research --json > "$D/env.json" || s=$?; { test $s -eq 0 || test $s -eq 2; }; python3 bin/verify_inputs.py envelope "$D/env.json" $s; grep -q '"count": 40' "$D/env.json"
uv run james-launch validate shortlist --json
```

**Checkpoint**
```bash
git add -A && git commit -m "step 30: E4-T2 Score the committed rows with a stubbed LLM"
git tag step-30-score-the-committed-rows-with-a-st
```

#### Step 31: Run the graph end to end on stubs (E4-T3)

**Do**
Writes into a temp folder so nothing personal is committed by the build. The real first pack (live gates, MiroFish) is a launch checklist item; the .gitignore negation for 2026-11-30-* already exists. Files: `workflows/langgraph/tests/test_first_pack_stub.py`.

**Done when**
- [ ] WHEN run start --stage all runs with stubbed LLM, no gate host and an unreachable MiroFish THE SYSTEM SHALL exit 0 or 2 (never 1, 3 or 4) and the envelope exit SHALL equal the process status
- [ ] WHEN `validate pack --dir <JL_ROOT>/packs/deliverables --run <run-id> --ledger <JL_ROOT>/packs/ledger` runs on that run THE SYSTEM SHALL exit 0 or 2, proving PACK.md for the current run id and every receipt path exists
- [ ] WHEN no gate host is set THE SYSTEM SHALL record DEFERRED receipts and no role PASS

**Verify**
```bash
uv run pytest workflows/langgraph/tests/test_first_pack_stub.py -q
D=$(mktemp -d); s=0; JL_LLM_MODE=stub JL_GATE_MODE=offline JL_ROOT="$D/root" MIROFISH_URL=http://127.0.0.1:9 uv run james-launch run start --stage all --json > "$D/env.json" || s=$?; { test $s -eq 0 || test $s -eq 2; }; python3 bin/verify_inputs.py envelope "$D/env.json" $s; R=$(python3 bin/verify_inputs.py run_id "$D/env.json"); s=0; uv run james-launch validate pack --dir "$D/root/packs/deliverables" --run "$R" --ledger "$D/root/packs/ledger" --json > "$D/vp.json" || s=$?; { test $s -eq 0 || test $s -eq 2; }
```

**Checkpoint**
```bash
git add -A && git commit -m "step 31: E4-T3 Run the graph end to end on stubs"
git tag step-31-run-the-graph-end-to-end-on-stubs
```

#### Step 32: Record evidence for every task before release (E5-T2)

**Do**
Committed before the release tag (M8). Three separate claims: software build, first pack (launch), post-install (launch). Launch items stay PENDING here and are filled in later under Launch checklist. Files: `EVIDENCE.md`. It writes one build-evidence row per manifest task id (33 rows for this bundle) under the task table in EVIDENCE.md; verification stays id-based and requires exactly one row per id.

**Done when**
- [ ] WHEN EVIDENCE.md is read THE SYSTEM SHALL contain a table row starting `| <id> |` for every task id in tasks.json
- [ ] WHEN EVIDENCE.md is read THE SYSTEM SHALL list the install claim as UNVERIFIED_ON_WINDOWS until James's installer run is recorded
- [ ] WHEN EVIDENCE.md is read THE SYSTEM SHALL carry a Launch checklist section, separate from build evidence

**Verify**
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

#### Step 33: Prepare release: tag v0.1.0 locally, no push (E5-T1)

**Do**
Do, in this one order: write status done for this task to the manifest; commit once (`git add -A && git commit -m 'status: E5-T1 done' --allow-empty`); run `bash bin/verify.sh`; assert a clean tree; `git tag -a v0.1.0 -m "v0.1.0"`. Verify makes no commit. The tag stays local until the launch checklist push. The build runs in the builder's sandbox with network denied, so no remote is queried. Files: none (git state only).

**Done when**
- [ ] WHEN the release step completes THE SYSTEM SHALL have a local annotated tag v0.1.0 on the single status commit that passed bin/verify.sh after the status write-back, with a clean working tree
- [ ] WHEN the build finishes THE SYSTEM SHALL have made no network call (sandbox-denied; the allowlist names no network command)

**Verify**
```bash
test -z "$(git status --porcelain)"
test "$(git rev-list -n1 v0.1.0)" = "$(git rev-parse HEAD)"
python3 bin/verify_inputs.py evidence EVIDENCE.md packs/blueprints/james-job-launch/tasks.json
```

**Checkpoint**
```bash
git tag step-33-prepare-release-tag-v0-1-0-locally  # same commit as v0.1.0; no further commit
```

### 9.1 Parity and cutover

NOT APPLICABLE (greenfield).

## Launch checklist

Reported separately from the software build. None of these gates section 9 or section 20.1. Each needs a live service, an outside party or an approval; record each result in EVIDENCE.md under `## Launch checklist` with date and receipt path (M8).

| # | Item | Needs | Command | Done when |
|---|---|---|---|---|
| L1 | Live research refresh | network, employer pages | Aside research workers append new `packs/jobs/research/slice-<n>.jsonl`, then `uv run james-launch validate research --in packs/jobs/research --json` | exit 0 |
| L2 | Live scoring | JL_LLM_BASE_URL, JL_LLM_API_KEY, non-Flash JL_LLM_MODEL | `uv run james-launch score file --in packs/jobs/research --json && uv run james-launch validate shortlist --json` | both exit 0 |
| L3 | First real pack | L2, JL_GATE_HOST, MiroFish tunnel | `uv run james-launch run start --stage all --json; uv run james-launch validate pack --dir packs/deliverables --json` | run exits 0 or 2, validate exits 0; Jev `done.claim` exits 0 or ESCALATE |
| L4 | Mike approves the push (outward) | Mike's exact approval | none until approved | approval quoted in EVIDENCE.md |
| L4b | Commit the reviewed first pack and tag it | Mike's approval of L3 | `git add packs/deliverables/<run-id> && git commit -m 'pack: first reviewed pack' && git tag -a v0.1.0-pack -m 'v0.1.0-pack: first reviewed pack'` | `test "$(git rev-list -n1 v0.1.0-pack)" = "$(git rev-parse HEAD)"` |
| L5 | Publish private repo and push both tags | L4, L4b | `gh repo create mrodgersjs-web/james-job-launch --private --source . --push && git push origin v0.1.0 v0.1.0-pack` | `git ls-remote --tags origin \| grep -q refs/tags/v0.1.0-pack` |
| L6 | Invite James read-only | L4, L5 | `gh api -X PUT repos/mrodgersjs-web/james-job-launch/collaborators/jloehr2131 -f permission=pull` | permission query returns pull or read after James accepts |
| L7 | James's Windows install | James | `bin/install.ps1 -Tag v0.1.0-pack` on his machine | doctor exit 0 recorded; UNVERIFIED_ON_WINDOWS cleared |
| L8 | Optional Windmill import | Docker on James's machine | `npx --yes windmill-cli@1.892.0 sync push --yes --include-schedules ...` | import succeeds; schedules stay off |

## 10. Environment Setup

### Prerequisites
git, Python 3.11+, uv 0.13.10 (Windows install: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/0.13.10/install.ps1 | iex"`).

### Environment variables
All are declared in `.env.example` (a bootstrap prerequisite) and loaded by the stdlib `.env` loader in `llm.py` and `gates.py`; the CLI imports both, and `bin/install.sh` / `bin/install.ps1` read ASIDE_SKILLS_DIR from the process environment.

| Var | Purpose | Required by step |
|---|---|---|
| JL_LLM_BASE_URL | OpenAI-compatible endpoint | launch L2, L3 (not needed by the build) |
| JL_LLM_API_KEY | key for that endpoint; never printed | launch L2, L3 |
| JL_LLM_MODEL | non-Flash model id | E1-T7 (tests set it), launch L2 |
| JL_LLM_MODE | `stub` returns canned judgments with no network; unset means live | E1-T7, E4-T2, E4-T3 |
| JL_GATE_HOST | ssh host for gates; empty means transport none (DEFERRED) | E2-T2, E4-T3 (empty), launch L3 |
| MIROFISH_URL | default http://127.0.0.1:5001 | E2-T4, E4-T3 (unreachable on purpose) |
| ASIDE_SKILLS_DIR | target folder the installers copy skills into; default the Aside skills folder | E3-T5, launch L7 |
| JL_GATE_MODE | `auto` (default: local, then ssh, then none) or `offline`: gates.py returns DEFERRED receipts with transport `offline` for s1gate, jev_image and jev_median3 without calling local binaries or ssh, and panel.py uses local_panel with no HTTP | E2-T2, E2-T4, E2-T9, E4-T2, E4-T3, 20.1 |
| JL_ROOT | optional path; when set every mutable output goes under it: `<JL_ROOT>/packs/deliverables`, `<JL_ROOT>/packs/ledger`, `<JL_ROOT>/packs/jobs/shortlist.jsonl` and `selected.json`; provisioned read-only inputs are still read from the repo | E2-T2, E2-T9, E4-T3, 20.1 |

JL_LLM_MODE is set inline by verify commands; it carries no secret and needs no .env entry. The process environment overrides .env for every variable. Implementation owners: gates.py (E2-T2), panel.py (E2-T4) and cli.py (E2-T9), each with a negative test (offline mode with a fake local gate binary on PATH still yields DEFERRED; a JL_ROOT run leaves the repo tree clean).

Network: the build runs inside the builder's sandbox with network denied. The section 19.3 allowlist names no network command and the deny list blocks git remote commands, gh, curl, wget, ssh, npx, sc and wmill.

### Bootstrap prerequisites (already present, 2026-11-30)
Produced by the parent before this blueprint; E1-T0 verifies them, no step creates them: `.gitignore`, `README.md`, `AGENTS.md`, `EVIDENCE.md`, `.env.example`, `packs/templates/` (v21 masters and v22 docx/pdf with the sha256 values in E1-T0, `build_v22.py`), `packs/facts/` (james-facts.json, james-preferences.json, open-questions.md, README.md, resume text, 6 LinkedIn captures plus the diff, the diff), `packs/rubric/` (criteria-40.json with 40 criteria, README.md), `packs/jobs/research/` (40 role rows over slice-1, slice-1-overrides, slice-2, slice-3; 22 people rows), `packs/ledger/`, `packs/jev/`, `skills/lucy-skills/`, `skills/slopmonster/`.

### Bootstrap
```bash
cd /Users/rig128gb/Developer/james-job-launch
git rev-parse --git-dir >/dev/null 2>&1 || git init -b main   # repo already initialised; no-op on rerun
test -f CLAUDE.md || cp packs/blueprints/james-job-launch/workspace/CLAUDE.md CLAUDE.md   # only CLAUDE.md, only if absent; the root AGENTS.md is the fuller file and stays; settings.json stays in the bundle (19.3)
git rev-parse --verify HEAD >/dev/null 2>&1 || { git add -A && git commit -m 'bootstrap: provisioned inputs'; }   # first commit only once
```
`cp` only adds CLAUDE.md when it is absent and never touches pyproject.toml, uv.lock or AGENTS.md. The workspace holds no `.claude/` directory at the repo root; settings.json content in 19.3 is applied by hand in the agent's own settings and is not committed.

## 11. Dependencies

| Package | Spec | Installed by |
|---|---|---|
| langgraph | `==1.2.24` | E1-T1 `uv sync --frozen` |
| langgraph-checkpoint | `==4.3.2` | E1-T1 `uv sync --frozen` |
| pydantic | `==2.14.4` | E1-T1 `uv sync --frozen` |
| python-docx | `==1.2.0` | E1-T1 `uv sync --frozen` |
| httpx | `==0.29.0` | E1-T1 `uv sync --frozen` |
| pyyaml | `==6.0.4` | E1-T1 `uv sync --frozen` |
| pytest | `==9.2.0` | E1-T1 `uv sync --frozen` |
| uv | `==0.13.10` | section 10 prerequisite |
| windmill-cli (npm) | `1.892.0` | launch L8 only (optional) |

### Deliberately not used
openai, langchain-openai (pins.json says avoid unless needed), langgraph-checkpoint-sqlite (no win_arm64 wheel), python-dotenv.

All pins are verified true in pins.json as of 2026-11-30. Windmill GHCR 1.892.0 had no manifest; use 1.891.0. Python 3.11+ on James's machine is unverified until launch L7.

## 12. Deployment Strategy

The build ends with a local tag v0.1.0 (E5-T1). Publication is launch L4 to L6: private GitHub repo after Mike's approval, then `git clone` plus `bin/install.ps1 -Tag v0.1.0-pack` on James's machine (v0.1.0-pack, from launch L4b, is v0.1.0 plus the reviewed first pack). Rollback: install an earlier tag; run folders withdrawn by `run_withdrawn` rows.

## 13. Testing Strategy

pytest per module under `workflows/langgraph/tests/` (config in pyproject.toml, 19.6); fixtures in `workflows/langgraph/tests/fixtures/`. The LLM (JL_LLM_MODE=stub), gates (no host, DEFERRED) and MiroFish (MockTransport, unreachable URL) are stubbed in every build gate; GitHub is never called by the build. `bin/verify.sh` is the full gate (20.1). Live calls happen only in the Launch checklist.

## 14. Security & Secrets

Secrets only in `.env` (gitignored). Lint forbids compensation figures, address, birthday and `james-os` content. The agent never types James's LinkedIn password. No code path sends or submits.

## 15. Accessibility

NOT APPLICABLE (no UI): this is a command-line package; the only human-facing surfaces are Markdown files and Word documents.

## 16. Observability & Cost

Every gate writes a receipt file; `validate pack` fails on any missing receipt path. Ledgers are append-only, and the LLM call count per run is written into the run receipt. A run over 20 to 30 roles targets under 20 minutes excluding browser capture and panel.

## 17. Model Routing

One OpenAI-compatible endpoint, temperature 0, never a Flash model (CLI rejects). Hosted Jev and MiroFish run on Mike's Mac. The build itself uses JL_LLM_MODE=stub.

## 18. Skills to Use During Build

Never hard-depend on a skill; if one is missing, follow the blueprint text and note the fallback in one line.

| Skill | Build steps | Why | Provision check |
|---|---|---|---|
| the-architect (`/architect-next`) | any, to resume | finds the next unblocked task in tasks.json | `test -f /Users/rig128gb/.aside/u/0/skill-library/the-architect/SKILL.md` |
| s1gate (rig-s1gate CLI) | launch L3 done claim | hosted Jev verdict on the first pack | `test -x ~/.rig/bin/rig-s1gate` |
| e2e | optional, post-build only | CLI smoke after E5-T1; never a gate | `test -x ~/.rig/bin/rig-e2e` (optional; skip if absent) |

## 19. Agent Workspace

`workspace/` holds the agent files; the section 10 bootstrap copies only CLAUDE.md and only when it is absent; settings.json is applied by hand (19.3). No `.claude/` directory is emitted at the repo root and no `.claude/commands/` anywhere.

### 19.1 CLAUDE.md
`workspace/CLAUDE.md`, 30 lines, commands-first table (install, test, lint, validate, full gate), then stack, architecture, non-negotiables. Kept for Claude-based builders; the repo-root contract is AGENTS.md.

### 19.2 AGENTS.md
`workspace/AGENTS.md` is the short mirror; the repo-root AGENTS.md is the fuller file and E3-T7 verifies it carries the identity guard and the no-submission rule.

### 19.3 settings.json
`workspace/settings.json` holds the permissions allowlist the builder applies in its own agent settings (it is not committed under a root `.claude/`). It covers every section 9 verify, bootstrap and checkpoint command:

```json
{
  "permissions": {
    "allow": [
      "Bash(uv sync:*)",
      "Bash(uv lock:*)",
      "Bash(uv run pytest:*)",
      "Bash(uv run james-launch:*)",
      "Bash(uv run python workflows/windmill/validate.py)",
      "Bash(python3 bin/verify_inputs.py:*)",
      "Bash(python3 skills/slopmonster/tools/deslop.py:*)",
      "Bash(git:*)",
      "Bash(shasum:*)",
      "Bash(test:*)",
      "Bash(ls:*)",
      "Bash(grep:*)",
      "Bash(find:*)",
      "Bash(mkdir:*)",
      "Bash(cp:*)",
      "Bash(cmp:*)",
      "Bash(bash bin/verify.sh)",
      "Bash(bash bin/install.sh:*)",
      "Bash(mktemp:*)",
      "Bash(echo:*)",
      "Bash(wc:*)",
      "Bash(tr:*)",
      "Bash(cut:*)",
      "Bash(bin/james-launch:*)"
    ],
    "deny": [
      "Bash(git push:*)",
      "Bash(git fetch:*)",
      "Bash(git pull:*)",
      "Bash(git ls-remote:*)",
      "Bash(git clone:*)",
      "Bash(gh:*)",
      "Bash(curl:*)",
      "Bash(wget:*)",
      "Bash(ssh:*)",
      "Bash(npx:*)",
      "Bash(sc:*)",
      "Bash(wmill:*)"
    ]
  }
}
```
Every network command is denied on purpose and the build runs network-denied in the sandbox; L8 (Windmill import through npx or wmill) also runs outside the build; pushing and inviting are launch L5 and L6 and need Mike.

### 19.4 Skills
NOT APPLICABLE as workspace files: the product skills are build outputs under `skills/` (E3-T1, E3-T2, E3-T8), not builder skills.

### 19.5 Rules
NOT APPLICABLE: one language, one package; AGENTS.md carries every rule and no path needs a scoped rule.

### 19.6 Verify-critical config
pyproject.toml is written by E1-T1 with exactly this content (the builder may only add the pinned dependency lines from pins.json, which already appear below):

```toml
[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[project]
name = "james-job-launch"
version = "0.1.0"
requires-python = ">=3.11,<4.0"
dependencies = [
  "langgraph==1.2.24",
  "langgraph-checkpoint==4.3.2",
  "pydantic==2.14.4",
  "python-docx==1.2.0",
  "httpx==0.29.0",
  "pyyaml==6.0.4",
]

[project.scripts]
james-launch = "james_launch.cli:main"

[dependency-groups]
dev = ["pytest==9.2.0"]

[tool.setuptools.packages.find]
where = ["workflows/langgraph"]
include = ["james_launch*"]

[tool.pytest.ini_options]
testpaths = ["workflows/langgraph/tests"]
norecursedirs = ["packs", "skills", "bin", ".git", ".venv", "node_modules"]
addopts = "-q"
```

Bundle-path exclusion:

| Path excluded | Where | Excluded |
|---|---|---|
| `packs/blueprints/james-job-launch/` | `norecursedirs = [..., "packs", ...]` in pyproject.toml | yes |

`packs` is in `norecursedirs`, so the bundle is never collected; `testpaths` limits discovery to the tests folder.

Resolution convention matrix: `uv sync` installs the project in editable mode (setuptools, `[tool.setuptools.packages.find] where = ["workflows/langgraph"]`), so every context imports the package as `james_launch`.

| Context | Loads `james_launch` how | Config |
|---|---|---|
| CLI (`uv run james-launch`) | console script `james_launch.cli:main` | `[project.scripts]` |
| tests (`uv run pytest`) | `import james_launch` from the editable install | `[tool.setuptools.packages.find]`, `testpaths` |
| `bin/james-launch` | `exec uv run --project "$(dirname "$0")/.." james-launch "$@"` | same |
| `workflows/windmill/validate.py` | standalone, stdlib plus pyyaml, no project import | none |

Cross-artifact value reconciliation:

| Value | Stated in | Compared |
|---|---|---|
| entry point `james_launch.cli:main` | 19.6, E1-T1 verify | yes |
| exit codes 0 ok, 1 FAIL, 2 HOLD or DEFERRED, 3 usage, 4 blocked | section 5, E1-T1, E3-T9 | yes |
| `uv lock && uv sync --frozen` | E1-T1 | yes |
| test root `workflows/langgraph/tests` | 19.6, section 13, E1-T1 verify | yes |
| skills dir env `ASIDE_SKILLS_DIR` | .env.example, section 10, E3-T5 verify | yes |
| Windmill image `ghcr.io/windmill-labs/windmill:1.891.0` | pins.json, section 2, E3-T6 verify | yes |
| top-level dirs bin, packs, skills, workflows | section 3, E3-T7 verify, 20.1 | yes |

## 20. Acceptance Gate, Risks & Decision Log

### 20.1 Global acceptance gate (software build)
The build runs inside the builder's sandbox with network denied. `bin/verify.sh` (E3-T5) runs the first eight lines below with `set -e`; every scoring and run line sets JL_ROOT to a temp dir, so verify.sh never writes repo files. The global gate is those plus the evidence check and the idempotency checks:

```bash
cd /Users/rig128gb/Developer/james-job-launch
uv run pytest -q
uv run james-launch lint check --path skills --json
uv run james-launch doctor check --json
uv run python workflows/windmill/validate.py
python3 bin/verify_inputs.py four_folders
uv run james-launch validate research --in packs/jobs/research --json
if test -f packs/jobs/shortlist.jsonl; then uv run james-launch validate shortlist --json; fi   # created by E4-T2; skipped before it
D=$(mktemp -d); s=0; JL_LLM_MODE=stub JL_GATE_MODE=offline JL_ROOT="$D/root" MIROFISH_URL=http://127.0.0.1:9 uv run james-launch run start --stage all --json > "$D/env.json" || s=$?; { test $s -eq 0 || test $s -eq 2; }; python3 bin/verify_inputs.py envelope "$D/env.json" $s; R=$(python3 bin/verify_inputs.py run_id "$D/env.json"); s=0; uv run james-launch validate pack --dir "$D/root/packs/deliverables" --run "$R" --ledger "$D/root/packs/ledger" --json > "$D/vp.json" || s=$?; { test $s -eq 0 || test $s -eq 2; }
python3 bin/verify_inputs.py evidence EVIDENCE.md packs/blueprints/james-job-launch/tasks.json
D=$(mktemp -d); O="$D/root/packs/jobs"; JL_LLM_MODE=stub JL_GATE_MODE=offline JL_ROOT="$D/root" uv run james-launch score file --in packs/jobs/research --json >/dev/null || test $? -eq 2; A=$(shasum -a 256 "$O/shortlist.jsonl" "$O/selected.json" | cut -d' ' -f1); JL_LLM_MODE=stub JL_GATE_MODE=offline JL_ROOT="$D/root" uv run james-launch score file --in packs/jobs/research --json >/dev/null || test $? -eq 2; test "$A" = "$(shasum -a 256 "$O/shortlist.jsonl" "$O/selected.json" | cut -d' ' -f1)"
bash bin/verify.sh; test $? -eq 0; bash bin/verify.sh; test $? -eq 0; test -z "$(git status --porcelain)"
```
Idempotency: scoring twice into the same temp JL_ROOT yields byte-identical shortlist.jsonl and selected.json; two runs of bin/verify.sh both exit 0 and leave the tree clean (repo files are unchanged because this gate never runs scoring without JL_ROOT). The Launch checklist is reported separately and is never part of this gate.

### 20.2 Risk register
See the design's Risks and Mitigations table; it is carried unchanged.

### 20.3 Decision log

| # | Decision | Rejected alternative | Why | Would reverse if |
|---|---|---|---|---|
| 1 | Blueprint bundle lives under `packs/blueprints/james-job-launch/` | doctrine default `<repo>/blueprints/` | Mike's 2026-11-30 brief requires exactly four top-level folders | Mike wants the doctrine path |
| 2 | Aside routine is the only active scheduler; Windmill schedules ship `enabled: false` | Windmill as sole scheduler | browser capture must run in Aside; Docker on James's machine unverified | James enables Windmill after an import test |
| 3 | Skills are copied into the Aside skills folder, not symlinked | symlinks | Windows symlinks need Developer Mode | James enables Windows Developer Mode |
| 4 | First pack committed; later deliverables gitignored | commit everything, or nothing personal | James gets the first pack on clone; daily output stays local | Mike wants nothing personal in git |
| 5 | Exactly four top-level folders: bin, packs, skills, workflows; no top-level LICENSE | conventional layout | Mike's words | never (Mike's words) |
| 6 | httpx direct client, no openai or langchain-openai | openai 3.60.0 | fewer deps, pins.json recommendation | a provider needs SDK-only features |
| 7 | Runtime track python with uv | node | LangGraph and python-docx are Python | never for v1 |
| 8 | Build gates on 40 committed research rows and stubbed services; live work moves to the Launch checklist | gate on live postings, live LLM and the push | a build must be decidable on this machine without outside parties (validator B5) | never |
| 9 | Vendored skills verified against exact allowlists, not re-authored | split copies across many tasks | files already exist and are copied, not written (documented exception) | upstream changes need a refresh |

### 20.4 What to build next
1. Weekly rejection review feeding criterion weights (trigger: 4 weeks of ledger rows).
2. InMail drafts (trigger: Sales Navigator confirmed).
3. Windmill as clock (trigger: import test passes on James's machine).

*End of blueprint. Build order is §9. Stop when §20.1 is green.*
