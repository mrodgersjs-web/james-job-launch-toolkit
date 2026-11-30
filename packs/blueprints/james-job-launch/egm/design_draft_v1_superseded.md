# james-job-launch: James Loehr's interview-winning job launch package

*   **Author:** Mike Rodgers (brief), drafted by Jake (Aside agent)
*   **Status:** Draft (EGM draft, pre-review)
*   **Date:** 2026-11-30
*   **Brief:** [concepts_brief.md](./concepts_brief.md)

--------------------------------------------------------------------------------

## Overview

`james-job-launch` is a private GitHub repository that James Loehr installs on his own computer through Aside. It turns his resume into a repeatable daily routine that finds roles he is likely to win, scores them on a fixed 40-criterion questionnaire, reverse-engineers each chosen job description line by line, builds a tailored resume from confirmed facts, names at least three people per company to reach, drafts the outreach, and verifies each role with a simulated hiring panel (MiroFish) plus the hosted Jev gates. The target is two interviews per week.

The repository has four folders: `skills/` (the Aside skills James's agent loads, including the Lucy method corpus), `workflows/` (the LangGraph graph and the Windmill flows), `packs/` (the rubric, the fact base, the job shortlist, and the generated per-role deliverables), and `bin/` (the command-line tool, the installers, and the verifier). A `blueprints/` folder holds this design and the build plan.

The first pack is produced in this build: 20 scored roles, 10 to apply for, three or more contacts per company with draft messages, a tailored resume per role, and panel verdicts.

## The Problem

James applies to many roles and gets few interviews. The resume is one generic document, the applications go to roles chosen by title rather than by fit, and nobody at the target companies knows he applied. Mike's own search showed the fix: pick roles where the record already matches the ideal candidate, rewrite the resume in the job's own words with real figures, and reach the people around the role before or right after applying. That method exists for Mike as `/job-applier` and `/jobsearchos`. Nothing packages it for James to run himself.

Three constraints shape the solution. First, James is his own approver: his instruction is the authorization, so the package runs on his machine under his own LinkedIn identity, not on Mike's accounts. Second, no fact may be invented: the resume has unconfirmed items (NPS figures, certifications, graduation year) that stay bracketed until James confirms them. Third, the "95% likely to get the interview" figure is a simulated panel composite, never a real-world hiring probability, and it is only claimed with a receipt.

## Goals

*   Goal 1: Produce 20 live, verified, deduplicated roles James could win, each scored 0-10 on 40 fixed criteria with the evidence figure or fact behind every 9 or 10.
*   Goal 2: Select 10 roles and for each one deliver: a line-by-line job description map (every requirement to James's proof or a named gap), a tailored resume in two files (REVIEW-RED with bracketed ideal examples, CLEAN with confirmed facts only), at least three named contacts (hiring leader, peer, someone who would work for him, or the recruiter), and draft messages for each contact that pass SlopMonster 5/5 and the Jev outreach rubric.
*   Goal 3: Verify each of the 10 with a five-persona simulated hiring panel through MiroFish and a hosted Jev median-of-3 resume check; iterate the resume up to three times toward the 95% composite; report HOLD, never a pass, when a receipt is missing.
*   Goal 4: Package everything so a fresh clone on James's Windows machine installs in one command: skills linked into his Aside skills folder, dependencies installed, the daily routine prompt ready, the Windmill flows importable.
*   Goal 5: Give the routine a ledger that measures interviews per week against a target of two, plus touches, applications, and the 70/30 networking-to-applying minute split.
*   Goal 6: Enforce the James lane rules in code: banned phrases, no em dashes, no compensation figures, daily LinkedIn caps, dedupe against the applied ledger, never a Flash model, no submission by the agent.

## Non-Goals

*   Not an auto-apply bot. The agent never submits an application; James applies himself.
*   Not an autonomous LinkedIn writer. Messages, follows, comments and connection requests are drafts; James sends or performs them from his own profile. The ledger records what he reports back.
*   Not a resume-facts generator. Unconfirmed facts stay bracketed in REVIEW-RED and are listed as questions; CLEAN never carries an unconfirmed claim.
*   Not a hiring-probability predictor. The MiroFish number is a simulated panel composite, labeled as such everywhere it appears.
*   Not a hosted service. Nothing is deployed to the public internet; Windmill runs locally on James's machine or on the RIG fleet behind the LAN.
*   Not a MiroFish replacement. The package calls a MiroFish backend over HTTP when one is configured; the local panel fallback is labeled `LOCAL_PANEL` and never presented as MiroFish.

## Open Questions

*   **Question 1**: James's machine (cyclops, Windows) was unreachable from the build Mac on 2026-11-30 (SSH timeout), so the Python, uv, git and Windmill versions there are unverified. The installer detects each and stops with a named message if one is missing. The blueprint records these pins as "verify before install".
*   **Question 2**: James's LinkedIn tier (Premium or free) is unknown, which changes the personalized-note allowance. Messages are written to the 200-character limit until he confirms.
*   **Question 3**: Which adjacent lanes James accepts (contract catering, parking, government services, municipal airport authority) is open in questions 23-31 of his question file. The shortlist ranks the core lane first and labels adjacent-lane roles so he can drop them in one pass.
*   **Question 4**: Whether a Windmill instance is available on the fleet for an import test. The build Mac has no Docker, so the Windmill flows are validated against the documented raw format and a schema check, and the first import test is a named post-install step.

## Critical User Journeys (CUJs)

### CUJ 1: James installs the package

*   **Given**: James's Windows machine with git, Python 3.11+ and uv installed, his GitHub account (`jloehr2131`) invited as a read-only collaborator on the private repository, and his Aside account u1 present.
*   **When**: James asks his Aside agent to install `james-job-launch`, and the agent runs `bin/install.ps1`.
*   **Then**: The repository is cloned to `%USERPROFILE%\Developer\james-job-launch`, `uv sync` creates the environment, the skills under `skills/` are copied into `%USERPROFILE%\.aside\u\1\skills\`, `bin/james-launch doctor --json` exits 0 with every check green, and the routine prompt in `skills/james-launch/ROUTINE.md` is printed with paste instructions. Nothing is sent, posted or submitted.

### CUJ 2: James runs the daily routine

*   **Given**: The package installed, `packs/facts/james-facts.json` present, the ledger present, James signed in to LinkedIn as `james-loehr-b40ab069` in his Aside browser.
*   **When**: The Aside routine fires (weekday morning) or James types "run my job launch".
*   **Then**: The agent verifies its LinkedIn identity, captures new leads from employer boards, runs `bin/james-launch run --stage all --json`, reviews the pack (new roles, contacts, drafts, KPI line), and hands James a dated brief. Every outward item is a held draft. The ledger records touches James confirms.

### CUJ 3: A role is chosen and verified

*   **Given**: 20 scored roles in `packs/jobs/shortlist.jsonl`.
*   **When**: The graph runs `rank_select` then `jd_reverse_engineer`, `tailor_resume`, `contacts`, `draft_outreach`, `mirofish_verify`.
*   **Then**: Each of the top 10 has `packs/deliverables/<date>/<role-slug>/` containing `jd-map.md`, `REVIEW-RED.docx`, `CLEAN.docx`, `contacts.json` (>=3), `messages.md` (SlopMonster 5/5 receipt per message), `verdict.json` (panel composite, Jev medians, or `HOLD` with the exact missing receipt), and `packet.md` (the one-page brief James reads).

### CUJ 4: Weekly KPI review

*   **Given**: Two weeks of ledger rows.
*   **When**: James runs `bin/james-launch kpi --week current --json`.
*   **Then**: The output shows interviews this week against the target of 2, touches, applications, response rate, the 70/30 minute split, and the one change to make next week, computed only from ledger rows (no number invented).

## Technical Plan (Architecture)

Three layers, one direction of flow. The Aside skill is the hands (browser, LinkedIn, employer boards, James's review). The LangGraph graph is the spine (every step is a node with a typed state, a verify command and a receipt). Windmill is the clock (scheduled runs that call the command-line tool). The command-line tool in `bin/` is the only entry point either layer uses, so the same code runs from the Aside chat, from a Windmill schedule, or from a terminal.

```text
James (Aside chat or routine)
  |
  v
skills/james-launch  (front door + step skills + Lucy corpus)   <-- browser hands, identity guard, caps
  |
  v
bin/james-launch  <noun> <verb> --json     (BAMA-style CLI, exit 0/1/2/3/4)
  |
  v
workflows/langgraph/james_launch/graph.py   (StateGraph)
   discover -> knockouts -> score40 -> rank_select -> jd_reverse_engineer
   -> tailor_resume -> contacts -> draft_outreach -> mirofish_verify -> pack -> kpi -> followup
  |                 |                    |                 |
  v                 v                    v                 v
packs/jobs      packs/deliverables   packs/ledger      MiroFish HTTP (MIROFISH_URL)
                 <date>/<role>/      (jsonl)           + hosted Jev (rig-s1gate)
                                                      + SlopMonster (vendored deslop.py)
  ^
  |
workflows/windmill  (daily, weekly, artifact-gate flows; call the CLI via uv run)
```

### Data

*   `packs/facts/james-facts.json`: every confirmed fact with an id, the figure, the source line in the v21 resume or project file, and `confirmed: true`. Unconfirmed items live in `james-facts.json` under `open_questions` with `confirmed: false` and never enter CLEAN text.
*   `packs/rubric/criteria-40.json`: the 40 criteria, each with `id`, `question`, `weight`, `evidence_required` (what a 9 or 10 must cite), `anchors` (what 0, 5 and 10 look like).
*   `packs/jobs/research/*.jsonl`: raw verified roles from research. `packs/jobs/shortlist.jsonl`: 20 scored roles. `packs/jobs/selected.json`: the 10.
*   `packs/ledger/applied.jsonl`, `contacts.jsonl`, `touches.jsonl`, `interviews.jsonl`: append-only, one JSON object per row.
*   `packs/deliverables/<date>/<role-slug>/`: the per-role folder described in CUJ 3.

### The 40-criterion questionnaire

Eight groups of five criteria, each scored 0-10, each with a weight: role match (title, scope, P&L size, headcount, fleet or multi-unit), industry match (airport, rental, hospitality, travel, adjacent), requirements match (must-have years, education, systems named, certifications), leadership shape (team size, union exposure, direct reports, matrix), outcomes demanded (growth, turnaround, cost, customer), location and logistics (relocation, remote, travel, on-site), market demand (posting recency, number of similar live postings, employer hiring velocity), and win probability (competition signals, referral path available, ideal-candidate overlap, recency of his matching experience). A 9 or 10 is only valid when the scorer cites a fact id from `james-facts.json` or a figure from the posting; otherwise the score is capped at 8. The composite is the weighted mean. Selection requires composite >= 8.0, no criterion below 6, posting live and 21 days old or less, and no prior application in the ledger.

### LangGraph state and nodes

State (`JLState`, a TypedDict): `run_id`, `date`, `paths`, `facts`, `rubric`, `candidates`, `scored`, `selected`, `role_packs` (one dict per selected role: `jd_map`, `resume_red_text`, `resume_clean_text`, `contacts`, `messages`, `verdict`), `kpis`, `holds`, `receipts`. Every node appends to `receipts` with `step`, `status` (PASS | FAIL | HOLD | DEFERRED) and `evidence`.

Nodes: `discover` (reads `packs/jobs/research/*.jsonl`, dedupes against the ledger on company plus requisition), `knockouts` (hard floors), `score40` (deterministic rules first, then an LLM judge for the criteria that need reading, with evidence ids required), `rank_select`, `jd_reverse_engineer` (job description to a line map: requirement, type, James proof or gap, ideal-candidate evidence), `tailor_resume` (headline in the job's title words, bullets mirrored to the job's must-have phrases, two output texts), `contacts` (three roles per company from `packs/jobs/research/people.jsonl` captured by the skill; the graph validates coverage and dedupes against `contacts.jsonl`), `draft_outreach` (note, DM, recommendation ask per contact; SlopMonster and Jev run here), `mirofish_verify` (HTTP mode or `LOCAL_PANEL`, plus Jev median-of-3; up to three resume iterations), `pack` (writes the per-role folder and the pack card SVG), `kpi`, `followup` (day-6 bump drafts). Conditional edges: a HOLD in any gate stops that role's downstream nodes and records the role as `HELD` without blocking the others.

### Windmill

`workflows/windmill/` is a Windmill raw-sync folder: `james_launch/daily.flow.yaml`, `james_launch/weekly_review.flow.yaml`, `james_launch/artifact_gate.flow.yaml`, and the bash scripts they call under `james_launch/scripts/`. Each flow runs `uv run --project <repo> james-launch <verb>` on a worker that has the repository mounted, with `MIROFISH_URL` and the Jev settings from the Windmill worker env. `workflows/windmill/docker-compose.yml` pins the Windmill image and mounts the repository. The schedule mirrors the Aside routine (weekday 07:30 local) and the two never both run the LinkedIn step; Windmill runs everything except browser capture, which the Aside skill does.

### Verification chain

Every outward text (notes, DMs, recommendation asks, resume CLEAN text, pack brief): SlopMonster `deslop.py` 5/5, then `rig-s1gate check <rubric>` with a non-empty subject (`<artifact-id>:<sha12>`). Resumes: `resume.screen` and `resume.recruiter` median-of-3. Outreach: `outreach.intro` for first contact, `outreach.first` for connection notes, `followup.note` for bumps, `contact.pick` for each contact. Done claim: `done.claim`. Visual: the pack card and each rendered resume page are judged by hosted Jev Image with a verifiable question and a rubric, and the receipt (label, probabilities, confidence) is written to disk because `jev-image` persists nothing. Any missing or failed receipt leaves the item `HOLD` or `DEFERRED`; the graph never writes PASS on its own.

### The Aside routine

`skills/james-launch/ROUTINE.md` is the routine prompt. It carries the execution contract from the 2026-11-12 LIV pack (inputs, task, done test, stop, learn), the identity guard, the caps, the language rules, and the instruction to run the CLI and present the dated brief. The installer registers it only in James's Aside account, and only after James confirms the schedule in chat.

## Alternatives Considered

### Alternative A: Extend Mike's `/jobsearchos` repo with a James profile

*   **Pros**: One codebase; Mike's pipeline, gates and bots already exist.
*   **Cons**: That repo carries Mike's floors (apply from `mrodgersjs@gmail.com`, $200K base floor, No-Oracle, Mike's exact-text approval per role) in code and in its 27 bots; a profile switch would leave Mike's identity rules in James's path. It is not installable on James's Windows machine and it is not private to James.
*   **Reason for Rejection**: Rejected by author: Mike asked for a separate private repository James installs himself.

### Alternative B: A single LangGraph app with no Windmill layer

*   **Pros**: Fewer moving parts; one scheduler.
*   **Cons**: Mike named Windmill explicitly, and the RIG workflow doctrine (`rig-workflow-score40`) keys on Windmill artifacts and `rig-workflow-artifact from-windmill` for the Jev Image artifact gate.
*   **Reason for Rejection**: Rejected by author: Windmill was a stated requirement.

### Alternative C: Browser automation of LinkedIn inside the LangGraph nodes

*   **Pros**: Fully hands-off contact research and outreach.
*   **Cons**: The identity guard, the daily caps and the drafts-only rule all require a human-paced browser session under James's identity with read-back; the lane's 2026-10-20 decision made LinkedIn writes manual. A graph node driving LinkedIn also breaks on throttle and checkpoint pages.
*   **Reason for Rejection**: Rejected by the lane's standing rules; the skill captures people into `people.jsonl` and the graph consumes it.

### Alternative D: Local LLM panel only, no MiroFish dependency

*   **Pros**: Works offline on James's machine with no Zep key.
*   **Cons**: Mike named MiroFish, and the standing 2026-11-25 definition of the 95% target is the MiroFish simulated panel composite plus Jev.
*   **Reason for Rejection**: Kept as the labeled fallback (`LOCAL_PANEL`), never as the primary.

--------------------------------------------------------------------------------

## Non-Functional Requirements

*   **Security & Privacy**: The repository is private; the only secrets are a MiroFish URL and Jev settings, which live in `.env` (gitignored) and are read by the CLI. No compensation figure, street address or birthday appears in any file; the lint enforces it. James's LinkedIn password is never requested, stored or typed by the agent.
*   **Performance & Latency**: A full run over 20 roles is bounded: panel simulation max 4 rounds per role, resume iterations max 3, Jev median-of-3 per resume version. The daily run targets under 20 minutes excluding browser capture.
*   **Rollout & Rollback**: Append-only ledgers; each run writes `packs/deliverables/<date>/` and never edits an older pack; a bad run is deleted by folder. Version tags on the repository; the installer pins a tag.
*   **Portability**: Python 3.11+, uv, git. Windows-first (PowerShell installer) with a bash installer for macOS and Linux. Paths are built with `pathlib`.

--------------------------------------------------------------------------------

### Additional Resources

*   Brief and rules: [concepts_brief.md](./concepts_brief.md)
*   Lane doctrine: `~/.aside/u/0/doctrine/james-lane.md`, `~/.aside/u/0/projects/james-job/MEMORY.md`
*   Existing harness reused for the panel shape: `~/Developer/job-search-os/harness/mirofish_resume_loop.py`
*   Gates: `~/.rig/bin/rig-s1gate`, `~/.rig/bin/jev-image`, `~/Developer/SlopMonster/tools/deslop.py`
*   Lucy corpus: `~/.omp/agent/skills/lucy-skills/`

### Future Improvements

*   **The idea**: A LinkedIn people capture step inside the skill that writes `people.jsonl` directly from a signed-in James session, replacing the hand-built contact file.
*   **The idea**: A weekly rejection review that joins rejections to role lane and channel and feeds the criterion weights.

--------------------------------------------------------------------------------

## Detailed Implementation Plan

Repository root: `~/Developer/james-job-launch` (build machine), `%USERPROFILE%\Developer\james-job-launch` (James). Exactly four top-level folders plus `blueprints/`.

### Target Files to Create/Modify

#### Root files

##### 1. `README.md` (Create)
*   **Type / Scope**: Documentation.
*   **Rationale**: What the package does, the install command, the daily command, the rules it enforces, and its limits (no submission, drafts only, simulated panel). James reads this first.

##### 2. `AGENTS.md` (Create)
*   **Type / Scope**: Agent instructions for any agent working in the repository.
*   **Rationale**: Carries the James lane rules (language rules, caps, identity guard, facts-only, never Flash, no submission) so a fresh agent instance in James's Aside obeys them without re-reading the estate doctrine.

##### 3. `EVIDENCE.md` (Create)
*   **Type / Scope**: Build evidence log.
*   **Rationale**: One row per blueprint task: verify command, exit code, output excerpt. The build is done when every task has a row.

##### 4. `pyproject.toml` (Create)
*   **Type / Scope**: Python project definition.
*   **Rationale**: Pins `langgraph`, `langchain-core`, `pydantic`, `python-docx`, `httpx`, `pyyaml` and `pytest` at versions verified against the live registry in this session; defines the `james-launch` console script.

##### 5. `.gitignore` (Create)
*   **Type / Scope**: Git.
*   **Rationale**: Excludes `.env`, `.venv/`, `__pycache__/`, `.pytest_cache/`, `packs/deliverables/**/rendered/`.

##### 6. `.env.example` (Create)
*   **Type / Scope**: Configuration template.
*   **Rationale**: Documents `MIROFISH_URL`, `JL_LLM_BASE_URL`, `JL_LLM_MODEL` (must not be a Flash model; the CLI rejects ids containing `flash`), `JEV_S1GATE_BIN`, `JEV_IMAGE_BIN`, `DESLOP_BIN` with no values.

##### 7. `LICENSE` (Create)
*   **Type / Scope**: MIT license.
*   **Rationale**: Private repository; a license keeps vendored Lucy corpus and SlopMonster notices clean.

#### `bin/`

##### 8. `bin/james-launch` (Create)
*   **Type / Scope**: Python console script wrapper (`<noun> <verb> --json`, exit 0 ok, 1 fail, 2 escalate/hold, 3 usage, 4 blocked).
*   **Rationale**: The single entry point for the Aside skill and Windmill. Nouns: `run` (stages), `score`, `resume`, `contacts`, `outreach`, `verify`, `kpi`, `lint`, `doctor`, `ledger`.

##### 9. `bin/install.ps1` (Create)
*   **Type / Scope**: Windows installer (PowerShell).
*   **Rationale**: Clones or pulls the repository, runs `uv sync`, copies `skills/*` into `%USERPROFILE%\.aside\u\1\skills\`, runs `james-launch doctor`, prints the routine prompt. Fails with named messages when git, Python 3.11+, uv or the Aside folder is missing.

##### 10. `bin/install.sh` (Create)
*   **Type / Scope**: macOS and Linux installer.
*   **Rationale**: Same steps for a non-Windows machine, with the Aside skills path detected from `~/.aside/u/*/skills`.

##### 11. `bin/verify.sh` (Create)
*   **Type / Scope**: Build verifier.
*   **Rationale**: Runs `uv run pytest`, the CLI doctor, the lint over `packs/`, and the Windmill YAML schema check; exit 0 is the done-test for the build.

#### `workflows/langgraph/`

##### 12. `workflows/langgraph/james_launch/__init__.py` (Create)
*   **Type / Scope**: Package marker exporting `build_graph()` and `JLState`.

##### 13. `workflows/langgraph/james_launch/state.py` (Create)
*   **Type / Scope**: Typed state and per-role pack models (pydantic).
*   **Rationale**: One place for the shapes every node reads and writes.

##### 14. `workflows/langgraph/james_launch/nodes.py` (Create)
*   **Type / Scope**: The twelve node functions and the gates they call.
*   **Rationale**: Each node returns a partial state update and a receipt; no node sends anything outward.

##### 15. `workflows/langgraph/james_launch/graph.py` (Create)
*   **Type / Scope**: `build_graph()` assembling the StateGraph with conditional edges after every gated node.
*   **Rationale**: The spine Windmill and the CLI invoke.

##### 16. `workflows/langgraph/james_launch/llm.py` (Create)
*   **Type / Scope**: OpenAI-compatible client with structured output helpers; rejects Flash model ids.
*   **Rationale**: Keeps model access in one file and enforces the no-Flash rule.

##### 17. `workflows/langgraph/james_launch/gates.py` (Create)
*   **Type / Scope**: Wrappers for `deslop.py`, `rig-s1gate check`, `jev-image check` and the MiroFish HTTP calls; each returns a receipt dict and writes it to `receipts/`.
*   **Rationale**: Receipts on disk; a missing binary or failed call returns DEFERRED, never PASS.

##### 18. `workflows/langgraph/james_launch/scoring.py` (Create)
*   **Type / Scope**: The 40-criterion scorer (deterministic rules plus the LLM judge) with the 9-and-10 evidence rule.
*   **Rationale**: The questionnaire is code, not prose, so the same role scores the same way twice.

##### 19. `workflows/langgraph/james_launch/resume.py` (Create)
*   **Type / Scope**: Resume tailoring: job-description line map, headline mirroring, bullet selection from `james-facts.json`, REVIEW-RED and CLEAN text builders, DOCX writer from the v21 template.
*   **Rationale**: Two files per role, facts only in CLEAN, red bracketed examples in REVIEW-RED.

##### 20. `workflows/langgraph/james_launch/panel.py` (Create)
*   **Type / Scope**: Hiring panel: MiroFish HTTP mode (seed shaped like the existing harness) and the labeled `LOCAL_PANEL` fallback; composite math.
*   **Rationale**: The 95% gate with a receipt or a HOLD.

##### 21. `workflows/langgraph/tests/test_scoring.py`, `test_resume.py`, `test_gates.py`, `test_graph.py`, `test_lint.py` (Create)
*   **Type / Scope**: Pytest suites.
*   **Rationale**: Each node has a test with a fixed input and an asserted output; the lint test feeds every banned phrase and asserts rejection; the graph test runs end to end with the LLM and gates stubbed.

#### `workflows/windmill/`

##### 22. `workflows/windmill/james_launch/daily.flow.yaml`, `weekly_review.flow.yaml`, `artifact_gate.flow.yaml` (Create)
*   **Type / Scope**: Windmill flows in the raw-sync format.
*   **Rationale**: The clock. Verified against the Windmill docs for the file format and the step schema.

##### 23. `workflows/windmill/james_launch/scripts/*.sh` (Create)
*   **Type / Scope**: Bash steps the flows call.
*   **Rationale**: `uv run --project` invocations of the CLI with the stage named.

##### 24. `workflows/windmill/docker-compose.yml` and `workflows/windmill/README.md` (Create)
*   **Type / Scope**: Local Windmill runner and its instructions.
*   **Rationale**: One command to start Windmill with the repository mounted; the README names the first import test.

#### `skills/`

##### 25. `skills/james-launch/SKILL.md` (Create)
*   **Type / Scope**: Aside front-door skill.
*   **Rationale**: Router: detects the step (install, daily run, pick a role, review drafts, weekly review) and loads one step skill.

##### 26. `skills/james-launch/ROUTINE.md` (Create)
*   **Type / Scope**: The Aside routine prompt.
*   **Rationale**: The daily contract James pastes or registers in his own Aside.

##### 27. `skills/jl-discover/SKILL.md`, `jl-score40/SKILL.md`, `jl-jd-reverse/SKILL.md`, `jl-resume/SKILL.md`, `jl-contacts/SKILL.md`, `jl-outreach/SKILL.md`, `jl-mirofish/SKILL.md`, `jl-apply/SKILL.md`, `jl-followup/SKILL.md`, `jl-kpi/SKILL.md` (Create)
*   **Type / Scope**: Ten step skills.
*   **Rationale**: One skill per node so James's agent loads only what the step needs; each names its CLI command, its done-test and its holds.

##### 28. `skills/lucy-skills/` (Create, copied from `~/.omp/agent/skills/lucy-skills/`)
*   **Type / Scope**: The Lucy method corpus (SKILL.md, `sub-skills/`, `playbooks/`, `scripts/`), excluding `state/` and backup files.
*   **Rationale**: Mike asked for the Lucy skills and corpus in the repository; `state/` holds personal lane state and stays out.

##### 29. `skills/slopmonster/` (Create, vendored from `~/Developer/SlopMonster`)
*   **Type / Scope**: `SKILL.md`, `LICENSE`, `tools/deslop.py`, `tools/cleanse.sh` and the data files `deslop.py` reads.
*   **Rationale**: James's machine has no SlopMonster checkout; the lint must run locally before Jev.

#### `packs/`

##### 30. `packs/rubric/criteria-40.json` and `packs/rubric/README.md` (Create)
*   **Type / Scope**: The 40-criterion questionnaire with weights, anchors and evidence requirements.
*   **Rationale**: Goal 1's instrument; the README explains scoring and the 9-and-10 rule.

##### 31. `packs/facts/james-facts.json` and `packs/facts/README.md` (Create)
*   **Type / Scope**: The fact base with ids and sources; `open_questions` for the unconfirmed items.
*   **Rationale**: The only source resume bullets may cite.

##### 32. `packs/jobs/research/slice-1.jsonl`, `slice-2.jsonl`, `slice-3.jsonl` (Create)
*   **Type / Scope**: Verified live roles from research, one JSON object per role.
*   **Rationale**: Input to `discover`.

##### 33. `packs/jobs/shortlist.jsonl` and `packs/jobs/selected.json` (Create by the CLI)
*   **Type / Scope**: 20 scored roles; the 10 selected.
*   **Rationale**: Goal 1 and Goal 2's selection record.

##### 34. `packs/jobs/research/people.jsonl` (Create by research, then by the skill on James's machine)
*   **Type / Scope**: Named people per company with role, source URL, evidence confidence and `linkedin_verified: false` until James verifies.
*   **Rationale**: Input to `contacts`.

##### 35. `packs/deliverables/2026-11-30/<role-slug>/` (Create by the CLI, 10 folders)
*   **Type / Scope**: `jd-map.md`, `REVIEW-RED.docx`, `CLEAN.docx`, `contacts.json`, `messages.md`, `slopmonster.json`, `verdict.json`, `packet.md`, `card.svg`.
*   **Rationale**: The first pack James acts on.

##### 36. `packs/deliverables/2026-11-30/PACK.md` (Create by the CLI)
*   **Type / Scope**: The one-page pack: the 10 roles ranked, KPI line, holds, what James does today.
*   **Rationale**: The thing James reads first.

##### 37. `packs/templates/James-Loehr-Resume-v21-MASTER.docx` and `.pdf` (Created in this build)
*   **Type / Scope**: Immutable resume template.
*   **Rationale**: Hash recorded in `packs/facts/README.md`; never edited in place.

#### `blueprints/james-job-launch/`

##### 38. `blueprint.md`, `tasks.json`, `egm/design_draft.md`, `egm/concepts_brief.md`, `egm/reviews/*.md` (Create)
*   **Type / Scope**: The the-architect blueprint, the task list with verify commands, this design and the goldfish review reports.
*   **Rationale**: Doctrine requires the blueprint and tasks to be committed; the verify command in each task is the done-test.
