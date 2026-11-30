# Epic 03: Skills, validators, installer, Windmill

> Skills, validate commands, installers, the full verifier and importable Windmill flows exist; bin/verify.sh is green.

| | |
|---|---|
| **Epic id** | `03-skills-installer-windmill` |
| **Tasks** | `E3-T1`, `E3-T2`, `E3-T8`, `E3-T3`, `E3-T4`, `E3-T9`, `E3-T10`, `E3-T6`, `E3-T11`, `E3-T5`, `E3-T7` |
| **Design phase** | Phase 3 |
| **Depends on** | E1, E2 |
| **Unlocks** | 04-first-pack |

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

### `E3-T1`: Write front-door skill and routine contract

**Depends on:** E2-T9 · **Priority:** p0 · **Step:** 18

Front door routes to the jl-* step skills. Routine never sends; it hands James held drafts and names a non-Flash model.

**Files**
- `skills/james-launch/SKILL.md`
- `skills/james-launch/ROUTINE.md`

**Acceptance**

1. **WHEN** ROUTINE.md is read **THE SYSTEM SHALL** state the identity guard for james-loehr-b40ab069 with exit 4 and LINKEDIN:BLOCKED on any mismatch, login, checkpoint, CAPTCHA or HTTP 999
2. **WHEN** ROUTINE.md is read **THE SYSTEM SHALL** state the daily caps 10 notes or DMs, 15 follows, 5 comments and 3 contacts per company per 24 hours


**Verify** (run from the repo root; each line exits 0 when the task is correct)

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

### `E3-T2`: Write jl step skills, part 1 of 2

**Depends on:** E3-T1 · **Priority:** p1 · **Step:** 19

Each skill calls one CLI noun-verb and names its output file. Five files only.

**Files**
- `skills/jl-discover/SKILL.md`
- `skills/jl-score40/SKILL.md`
- `skills/jl-jd-reverse/SKILL.md`
- `skills/jl-resume/SKILL.md`
- `skills/jl-contacts/SKILL.md`

**Acceptance**

1. **WHEN** the skills folder is listed **THE SYSTEM SHALL** contain SKILL.md for jl-discover, jl-score40, jl-jd-reverse, jl-resume and jl-contacts
2. **WHEN** any of these SKILL.md files names a CLI command **THE SYSTEM SHALL** name exactly one noun-verb pair and its output file
3. **WHEN** lint runs over these files **THE SYSTEM SHALL** report no FAIL


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
for s in discover score40 jd-reverse resume contacts; do test -f skills/jl-$s/SKILL.md || exit 1; done
uv run james-launch lint check --path skills --json
```

**Checkpoint**

```bash
git add -A && git commit -m "step 19: E3-T2 Write jl step skills, part 1 of 2"
git tag step-19-write-jl-step-skills-part-1-of-2
```

### `E3-T8`: Write jl step skills, part 2 of 2

**Depends on:** E3-T2 · **Priority:** p0 · **Step:** 20

Same pattern as E3-T2. jl-apply states James submits applications himself; no skill sends or submits.

**Files**
- `skills/jl-outreach/SKILL.md`
- `skills/jl-mirofish/SKILL.md`
- `skills/jl-apply/SKILL.md`
- `skills/jl-followup/SKILL.md`
- `skills/jl-kpi/SKILL.md`

**Acceptance**

1. **WHEN** the skills folder is listed **THE SYSTEM SHALL** contain SKILL.md for jl-outreach, jl-mirofish, jl-apply, jl-followup and jl-kpi
2. **WHEN** jl-apply/SKILL.md is read **THE SYSTEM SHALL** state that James submits applications himself
3. **WHEN** lint runs over these files **THE SYSTEM SHALL** report no FAIL


**Verify** (run from the repo root; each line exits 0 when the task is correct)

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

### `E3-T3`: Verify the vendored Lucy corpus (documented exception)

**Depends on:** E1-T0 · **Priority:** p1 · **Step:** 21

DOCUMENTED EXCEPTION to the five-file rule: these files were copied verbatim on 2026-11-30 from ~/.omp/agent/skills/lucy-skills/ (copied, not authored), plus NOTICE.md. This task authors nothing; it proves the copy is exactly the allowlist. Allowlist: NOTICE.md, SKILL.md, playbooks/interview-practice.md, playbooks/optimize-linkedin.md, scripts/linkedin_profile_audit.js, scripts/outreach_lint.mjs, scripts/packet_lint.mjs, scripts/profile_keyword_gap.py, scripts/selftest.mjs, scripts/tailor_resume.py, scripts/warm_network_scan.js, sub-skills/career-growth.md, sub-skills/interview.md, sub-skills/job-lane/apply-run.md, sub-skills/job-lane/apply-standard.md, sub-skills/job-lane/daily-rhythm.md, sub-skills/job-lane/interview-traject.md, sub-skills/job-lane/outreach.md, sub-skills/job-lane/warm-network.md, sub-skills/job-search.md, sub-skills/linkedin-activity.md, sub-skills/linkedin-profile/_principles-mistakes-contradictions.md, sub-skills/linkedin-profile/about.md, sub-skills/linkedin-profile/banner.md, sub-skills/linkedin-profile/contact-privacy.md, sub-skills/linkedin-profile/creator-other.md, sub-skills/linkedin-profile/custom-url.md, sub-skills/linkedin-profile/discoverability.md, sub-skills/linkedin-profile/education.md, sub-skills/linkedin-profile/experience.md, sub-skills/linkedin-profile/featured.md, sub-skills/linkedin-profile/headline.md, sub-skills/linkedin-profile/licenses-certs.md, sub-skills/linkedin-profile/location-preferences.md, sub-skills/linkedin-profile/open-to-work.md, sub-skills/linkedin-profile/photo.md, sub-skills/linkedin-profile/recommendations.md, sub-skills/linkedin-profile/recruiter-settings.md, sub-skills/linkedin-profile/skills.md, sub-skills/linkedin-profile/verification.md, sub-skills/positioning.md, sub-skills/resume.md, sub-skills/salary-negotiation.md. If a file is missing, recopy only that file from the source path. bin/verify_inputs.py lucy_allowlist and slop_allowlist compare the discovered file set with the exact expected set and print missing and unexpected paths; workflows/langgraph/tests/test_verify_inputs.py covers a tmp tree with a missing sub-skill and one with an unexpected file (both exit 1).

**Files**
- `skills/lucy-skills/** (vendored exception: exact 43-file allowlist in the Do text)`
- `workflows/langgraph/tests/test_verify_inputs.py`

**Acceptance**

1. **WHEN** skills/lucy-skills is listed **THE SYSTEM SHALL** contain exactly the 43 allowlisted files, no more and no fewer, and bin/verify_inputs.py lucy_allowlist SHALL print every missing and unexpected path and exit 1 on any difference
2. **WHEN** the folder is listed **THE SYSTEM SHALL** contain no state/ folder and no *.bak* file


**Verify** (run from the repo root; each line exits 0 when the task is correct)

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

### `E3-T4`: Verify vendored SlopMonster with its license (exception)

**Depends on:** E1-T0 · **Priority:** p0 · **Step:** 22

DOCUMENTED EXCEPTION: copied verbatim on 2026-11-30 from ~/Developer/SlopMonster (MIT); LICENSE stays inside this folder (sha256 c0f18cfb62c0745fc89316fd691678f594dcf06b9a018ee2c78a5f202e214ab0), never at repo top level. Allowlist: LICENSE, NOTICE.md, README.md, SKILL.md, references/principles.md, references/signs-of-ai-writing.md, references/sources.md, tools/cleanse.sh, tools/deslop.py.

**Files**
- `skills/slopmonster/** (vendored exception: exact 9-file allowlist in the Do text)`

**Acceptance**

1. **WHEN** skills/slopmonster is listed **THE SYSTEM SHALL** contain exactly the 9 allowlisted files including LICENSE, no more and no fewer, and exit 1 naming any missing or unexpected path
2. **WHEN** deslop.py runs on clean sample text **THE SYSTEM SHALL** exit 0


**Verify** (run from the repo root; each line exits 0 when the task is correct)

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

### `E3-T9`: Add validate research and validate shortlist commands

**Depends on:** E2-T9 · **Priority:** p0 · **Step:** 23

Adds the `validate` noun to cli.py. Tests cover: missing field, a malformed posted_date, a verified_at in each accepted Z form plus one malformed value, duplicate id, a row with 39 scores, 11 selected, a wrong shortfall. Each failure case asserts exit 1 and the envelope exit 1.

**Files**
- `workflows/langgraph/james_launch/validate.py`
- `workflows/langgraph/james_launch/cli.py`
- `workflows/langgraph/tests/test_validate_research.py`
- `workflows/langgraph/tests/fixtures/bad-research/slice-x.jsonl`
- `workflows/langgraph/tests/fixtures/bad-shortlist/shortlist.jsonl`

**Acceptance**

1. **WHEN** `validate research --in <dir>` reads rows **THE SYSTEM SHALL** check every role row against the design role schema (id, company, title, url, posted_date, verified_at as a UTC ISO 8601 datetime with the committed Z forms, must_haves, lane), reject duplicate ids, and exit 1 naming each bad row
2. **WHEN** `validate shortlist` reads packs/jobs/shortlist.jsonl and selected.json **THE SYSTEM SHALL** require 40 score entries per row, tiers A, B or C, at most 10 selected, and selected.shortfall equal to the integer max(0, 10 - count of selected tier A or B roles); tier C never fills by default and a flagged tier C fill does not reduce shortfall when that count is below 10, else exit 1
3. **WHEN** validation fails **THE SYSTEM SHALL** preserve the failing exit code in both the process status and the envelope exit field


**Verify** (run from the repo root; each line exits 0 when the task is correct)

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

### `E3-T10`: Add validate pack command with receipt checks

**Depends on:** E3-T9 · **Priority:** p0 · **Step:** 24

Failure fixtures: missing receipt file, wrong metric_type, stale PACK.md from an older run id. Each asserts exit 1.

**Files**
- `workflows/langgraph/james_launch/validate.py`
- `workflows/langgraph/tests/test_validate_pack.py`
- `workflows/langgraph/tests/fixtures/bad-pack/`

**Acceptance**

1. **WHEN** `validate pack --dir <deliverables> --run <run-id> --ledger <ledger-dir>` runs **THE SYSTEM SHALL** use --run (else the newest run id in <ledger-dir>/runs.jsonl), require PACK.md in that run folder and ignore older run folders; on failure the envelope names the error identifier (missing_receipt, wrong_metric_type, stale_pack) and the offending path
2. **WHEN** a role verdict.json is read **THE SYSTEM SHALL** require metric_type simulated_panel_composite, a status in PASS, HOLD, FAIL or DEFERRED_*, and every listed receipt path to exist, else exit 1 with error identifier missing_receipt naming the missing path
3. **WHEN** PACK.md belongs to an older run id than the current run **THE SYSTEM SHALL** exit 1 with error identifier stale_pack


**Verify** (run from the repo root; each line exits 0 when the task is correct)

```bash
uv run pytest workflows/langgraph/tests/test_validate_pack.py -q
D=$(mktemp); status=0; uv run james-launch validate pack --dir workflows/langgraph/tests/fixtures/bad-pack --run fixture-run-1 --ledger workflows/langgraph/tests/fixtures/bad-pack/ledger --json > "$D" || status=$?; test "$status" -eq 1 && python3 bin/verify_inputs.py envelope "$D" 1 missing_receipt
```

**Checkpoint**

```bash
git add -A && git commit -m "step 24: E3-T10 Add validate pack command with receipt checks"
git tag step-24-add-validate-pack-command-with-rec
```

### `E3-T6`: Create Windmill config, compose and validator

**Depends on:** E2-T9 · **Priority:** p1 · **Step:** 25

Layout and pins from pins.json windmill block. folder.meta.yaml is written by E3-T11 with the flows. validate.py passes on an empty f/ tree and fails on bad fixtures written to tmp_path in the test. Import (wmill sync push) is a launch checklist item, not a gate.

**Files**
- `workflows/windmill/wmill.yaml`
- `workflows/windmill/docker-compose.yml`
- `workflows/windmill/README.md`
- `workflows/windmill/validate.py`
- `workflows/langgraph/tests/test_windmill_validate.py`

**Acceptance**

1. **WHEN** validate.py runs **THE SYSTEM SHALL** confirm wmill.yaml has nonDottedPaths true, every flow lives under f/james_launch/<name>__flow/flow.yaml and every schedule has a 6-field cron and enabled false
2. **WHEN** validate.py runs on a fixture schedule with enabled true or a 5-field cron **THE SYSTEM SHALL** exit non-zero
3. **WHEN** docker-compose.yml is read **THE SYSTEM SHALL** pin image ghcr.io/windmill-labs/windmill:1.891.0


**Verify** (run from the repo root; each line exits 0 when the task is correct)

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

### `E3-T11`: Create Windmill flows and schedules, schedules off

**Depends on:** E3-T6 · **Priority:** p1 · **Step:** 26

Raw-sync layout per pins.json; 6-field cron starting with seconds; enabled: false on both schedules. Documented exception (like the vendoring tasks): this step writes 15 layout artifacts as vendored-layout files, not authored modules: 9 script artifacts (daily, weekly and artifact_gate, each as .sh plus its .script.yaml metadata sidecar and .script.lock sidecar, the raw-sync contract), 3 flow.yaml, 2 schedule.yaml and folder.meta.yaml. validate.py and bin/verify_inputs.py windmill_scripts check both sidecars exist for each named script.

**Files**
- `workflows/windmill/f/james_launch/folder.meta.yaml`
- `workflows/windmill/f/james_launch/{daily,weekly_review,artifact_gate}__flow/flow.yaml (3)`
- `workflows/windmill/f/james_launch/scripts/{daily,weekly,artifact_gate}.sh + .script.yaml + .script.lock (9, generated triples)`
- `workflows/windmill/f/james_launch/{weekday_morning,weekly}.schedule.yaml (2)`

**Acceptance**

1. **WHEN** validate.py runs **THE SYSTEM SHALL** find daily, weekly_review and artifact_gate flows and two schedules, all enabled false
2. **WHEN** the scripts folder is read **THE SYSTEM SHALL** contain the three named readable scripts (daily.sh, weekly.sh, artifact_gate.sh), each with its .script.yaml and .script.lock sidecars, each invoking bin/james-launch with only draft-safe verbs and none containing send, submit, publish or post (bin/verify_inputs.py windmill_scripts)


**Verify** (run from the repo root; each line exits 0 when the task is correct)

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

### `E3-T5`: Write bin launcher, installers and verifier

**Depends on:** E2-T9, E3-T1, E3-T6, E3-T9, E3-T10 · **Priority:** p0 · **Step:** 27

install.ps1 offers the pinned uv command from pins.json uv_windows_install_command. Skills are copied, never symlinked, into ASIDE_SKILLS_DIR (default: the Aside skills folder). bin/verify.sh is the section 20.1 gate body; its shortlist validation runs only when packs/jobs/shortlist.jsonl exists (E4-T2 creates it), so the step-28 gate passes before step 30. Files: bin/james-launch, bin/install.ps1, bin/install.sh, bin/verify.sh.

**Files**
- `bin/james-launch`
- `bin/install.ps1`
- `bin/install.sh`
- `bin/verify.sh`

**Acceptance**

1. **WHEN** bin/install.sh runs on macOS **THE SYSTEM SHALL** run uv sync --frozen, copy (not symlink) skills into the target Aside skills folder and run doctor
2. **WHEN** git, Python 3.11+ or uv is missing **THE SYSTEM SHALL** stop with a named message
3. **WHEN** bin/verify.sh runs **THE SYSTEM SHALL** run pytest, lint, doctor, the Windmill schema check, the four-folder and no-license check, and research and pack validation on stubs plus shortlist validation when packs/jobs/shortlist.jsonl exists (E4-T2 creates it), and exit 0 only if all pass


**Verify** (run from the repo root; each line exits 0 when the task is correct)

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

### `E3-T7`: Update top-level docs and run the full gate

**Depends on:** E3-T5, E3-T6, E3-T8, E3-T10, E3-T11 · **Priority:** p0 · **Step:** 28

README.md and AGENTS.md exist as bootstrap prerequisites; this step updates README.md (install and the command table) and verifies AGENTS.md at the root carries the lane rules without editing it (the root file is the fuller one and is not replaced by workspace/AGENTS.md, which is the shorter mirror). EVIDENCE.md is updated in E5-T2.

**Files**
- `README.md`

**Acceptance**

1. **WHEN** the repo root is enumerated with Python, excluding only .git and .venv, **THE SYSTEM SHALL** find exactly bin, packs, skills and workflows
2. **WHEN** the repo root is listed **THE SYSTEM SHALL** contain no top-level LICENSE file
3. **WHEN** bin/verify.sh runs **THE SYSTEM SHALL** exit 0


**Verify** (run from the repo root; each line exits 0 when the task is correct)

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

---

## Before moving on

- [ ] Every task above is `done` in `tasks.json` and every verify line passed.
- [ ] Every task has its checkpoint tag.
- [ ] No verify command was edited.
