# james-job-launch: James Loehr's interview-winning job launch package

*   **Author:** Mike Rodgers (brief), drafted by Jake (Aside agent)
*   **Status:** Draft v2 (EGM resolve pass after four goldfish reviews; see `reviews/`. v1 is kept as `design_draft_v1_superseded.md`.)
*   **Date:** 2026-11-30
*   **Brief:** [concepts_brief.md](./concepts_brief.md)
*   **Pins:** `../pins.json` and `../stack-research.md` (live registry checks on 2026-11-30)

--------------------------------------------------------------------------------

## Overview

`james-job-launch` is a private GitHub repository that James Loehr installs on his own Windows computer through Aside. It turns his resume (v22, reconciled with his LinkedIn profile on 2026-11-30) into a repeatable daily routine: find live roles, score each on a fixed 40-criterion questionnaire, select the ones he is most likely to win, map every job-description line to his evidence or a named gap, build a tailored resume from confirmed facts, name at least three people per company to reach, draft the outreach, and verify each role with a simulated five-seat hiring panel plus hosted Jev checks. The measured outcome is two interviews per week.

The repository has exactly four top-level folders. `skills/` holds the Aside skills James's agent loads, including the Lucy method corpus and the vendored SlopMonster checker. `workflows/` holds the LangGraph graph and the Windmill flow files. `packs/` holds the rubric, the fact base, the research, the ledgers, the generated per-role deliverables and this design. `bin/` holds the command-line tool, the installers and the verifier.

The first pack is produced in this build: at least 20 scored live roles, up to 10 selected, three or more named people per selected company with draft messages, a tailored resume per role, and panel verdicts with receipts.

## The Problem

James applies to many roles and gets few interviews. The resume he sends is one generic document, the roles are chosen by title rather than fit, and nobody at the target companies knows he applied. Mike's own search showed the fix: pick roles where the record already matches the ideal candidate, write the resume in the job's own words with real figures, and reach the people around the role before or right after applying. That method exists for Mike as `/job-applier` and `/jobsearchos`; nothing packages it for James to run himself.

Four constraints shape the solution. James is his own approver, so the package runs on his machine under his own LinkedIn identity, never on Mike's accounts. No fact may be invented; the fact base carries only confirmed items and a mechanical audit rejects anything else in a clean resume. The "95% likely to get the interview" figure cannot be measured; what can be measured is a simulated panel composite, labeled as such everywhere, and the interviews-per-week ledger. The checking tools (hosted Jev, MiroFish) run on Mike's Mac, so James's machine reaches them over the SSH path his Aside already uses, and when that path is down the pack says so instead of passing.

## Goals (measurable; each has a verify command)

*   Goal 1: At least 20 live, verified, deduplicated roles scored 0-10 on the 40 criteria, each 9 or 10 citing a fact id, a posting quote or a research record, and each lower score naming the figure or fact that would raise it to 9. Verify: `uv run james-launch score file --in packs/jobs/research --json` returns `data.count >= 20` and every row has 40 score entries with an evidence string.
*   Goal 2: Up to 10 selected roles, each with a line-by-line job-description map, `REVIEW-RED.docx` and `CLEAN.docx`, at least three named contacts (hiring leader, peer, someone who would work for him, or the recruiter), and draft messages per contact. Verify: `uv run pytest` (test_resume asserts the fact audit rejects an invented number; test_graph asserts every selected role has a packet) and `uv run james-launch lint check --path packs/deliverables --json` exits 0.
*   Goal 3: Every selected role carries a verdict from the five-seat panel plus hosted Jev median-of-3 resume checks; resume iterations stop at three; below 95 after three iterations the role is `HOLD`. Verify: each `verdict.json` has `metric_type: "simulated_panel_composite"`, `mode` in (`mirofish`, `local_panel`, `none`) and a receipt path that exists.
*   Goal 4: On a Windows 11 machine with git, Python 3.11+ and uv, `bin/install.ps1 -Tag v0.1.0` exits 0 in under 10 minutes and `james-launch doctor check --json` reports `install: PASS`; gate transports report `local`, `ssh` or `none` honestly. Verify: installer run on James's machine, recorded in `EVIDENCE.md`; until then the claim is `UNVERIFIED_ON_WINDOWS`.
*   Goal 5: `james-launch kpi show --week current --json` reports interviews this week against a target of 2, touches, applications, response rate and the networking-to-applying minute split, computed only from ledger rows. Verify: `uv run pytest -k kpi` feeds a fixed ledger and asserts the numbers.
*   Goal 6: The lint rejects every banned phrase in the table below, every em dash, every compensation figure in an outward artifact, every Flash model id in `JL_LLM_MODEL`, and every "95% likely" without the exact disclaimer; the CLI and the graph have no send or submit capability. Verify: `uv run pytest -k "lint or cli"` passes.

## Non-Goals

*   Not an auto-apply bot. The CLI and the graph cannot submit an application; James applies himself.
*   Not an autonomous LinkedIn writer under Mike's identity. In this build the browser is Mike's session, so no LinkedIn read for the James lane happened beyond one read-only capture of James's own profile at Mike's instruction; contacts came from public sources and are marked `linkedin_verified: false`.
*   Not an autonomous LinkedIn writer on James's machine either, by default: messages, follows, comments and connection requests are drafts the routine hands James. If James tells his own Aside agent in chat to send a specific draft, that happens in the Aside skill under his instruction, with the identity guard and the caps enforced by the skill, never inside the CLI.
*   Scraping incumbents' LinkedIn profiles to model the ideal candidate is a skill step on James's machine (`jl-contacts`), blocked in this build by the identity guard. The substitute here is public sources: the posting, the employer leadership page, trade press, and the structure of the job description itself.
*   "Send in sales" (Sales Navigator InMail) is drafted only when `packs/facts/james-preferences.json` says James has Sales Navigator; his tier is unknown today, so the first pack drafts a connection note, a DM and a recommendation ask per contact and names the InMail variant as pending.
*   Not a resume-facts generator. Unconfirmed items stay bracketed in REVIEW-RED and listed as questions; CLEAN never carries one; the fact audit enforces it mechanically.
*   Not a hiring-probability predictor. The panel number is a simulated composite and the lint rejects any wording that presents it as a real-world likelihood.
*   Not a hosted service. Nothing is deployed publicly. Windmill runs locally if James chooses to; the Aside routine is the only active scheduler by default.

## Open Questions (each has a default and a reversal trigger)

*   James's machine was unreachable from the build Mac on 2026-11-30 (SSH timeout), so its Python, uv, git and Windmill versions are unverified. Default: installer detects each and stops with a named message; pins live in `../pins.json`. Reverse if: the installer run on his machine shows a different minimum.
*   LinkedIn tier (Premium or free) is unknown. Default: notes are written to 200 characters. Reverse if: James confirms Premium.
*   Which adjacent lanes James accepts (contract catering, parking, government services, municipal airport authority) is open in his questions 23 to 31. Default: core-lane roles rank first; adjacent roles are labeled `lane: adjacent` and the pack shows the label so he drops them in one pass. Reverse if: he answers the questions.
*   A Windmill instance for an import test is not available on the build Mac (no Docker). Default: flows are validated against the documented raw-sync layout and a schema check; the first `wmill sync push` is a named post-install step. Reverse if: an instance is reachable.
*   Fort Myers start date (Mar 2022 on the resume, Dec 2021 on LinkedIn). Default: v22 keeps the resume date. Reverse if: James says LinkedIn is right.

## Decision log (reversible choices with their reversal triggers)

*   D1 Lucy corpus vendored without `state/`, SlopMonster vendored with its MIT license. Would reverse if Mike wants the personal state in the repo.
*   D2 Gate transports local, ssh, none; SSH tunnel for MiroFish. Would reverse if James's machine cannot reach the Mac over SSH, in which case Mike runs the gates and the pack stays UNVERIFIED on James's side.
*   D3 Windmill schedule off by default; the Aside routine is the active scheduler. Would reverse if James enables Windmill after a successful `wmill sync push`.
*   D4 Append-only ledgers with the KPI decision table. Would reverse if James prefers a spreadsheet; the CLI can import CSV rows.
*   D5 Skills copied, not symlinked; the installer detects the Aside account. Would reverse if James enables Windows Developer Mode and wants symlinks.
*   D6 First pack committed, later deliverables gitignored; no top-level license. Would reverse if Mike wants nothing personal in git.
*   D7 Blueprints under `packs/blueprints/`. Would reverse if Mike wants the doctrine path `<repo>/blueprints/`.
*   D8 Lint enforces the lane rules mechanically. Would never reverse; it is the floor.

## Lane rules (enforced in code and in the routine contract)

| Rule | Value | Enforced by |
|---|---|---|
| Identity guard | The skill opens `linkedin.com/in/me/` before any LinkedIn step. If the resolved profile is not `james-loehr-b40ab069`, or the page redirects to login or a checkpoint, or shows a CAPTCHA, "unusual activity" or HTTP 999: HALT every LinkedIn step for the day, exit code 4, write `LINKEDIN:BLOCKED <reason>` to the run receipt. Never pick an account, never sign in, never cycle passwords. | `skills/james-launch/ROUTINE.md`; `doctor` reports `linkedin_identity: unknown` (the CLI never touches LinkedIn) |
| Daily caps | At most 10 notes or DMs per day spaced 3 to 10 minutes apart, at most 15 follows per day, at most 5 comments per day (each different and specific), at most 3 contacts per company per 24 hours. | `packs/ledger/touches.jsonl` counts; `kpi show` reports `caps_exceeded`; the routine stops drafting at the cap |
| Banned phrases (outward text) | "pushed out", "aligned", "20+ years", "25+ years", "currently at Avis", "currently employed by Avis", any criticism of Avis or its CEO, any em dash (U+2014) | `lint.py` regex list |
| Exit frame | "CEO transition + rebuilt senior team". Never deny being let go if asked directly. | Routine contract; `james-facts.json` `exit_frame` |
| Never in outward text | Compensation figures (James's), street address, birthday, `james-os` data (never open that folder) | Lint: dollar-figure regex on outward artifacts; `james-os` string rejected anywhere |
| Facts | Only `packs/facts/james-facts.json` items with `confirmed: true` may enter CLEAN. Unknown = `[bracket]` plus a question in `packs/facts/open-questions.md`. | `resume.py` fact audit |
| Models | Never a Flash model: the CLI rejects `JL_LLM_MODEL` ids containing `flash`; the routine contract tells the Aside agent to use a non-Flash model | `llm.py`; lint on `.env` |
| Effort split | 70% networking, 30% applying, measured in minutes James reports | `touches.jsonl` `minutes` and `lane`; `kpi show` |
| Application HOLD | Binds agent submissions. James applies himself. The HOLD's release conditions (AINA median 92, LinkedIn Experience batch 3 live) are reported by `doctor` as `linkedin_batch3: unknown` and never block James. | `doctor` |
| Recommendations | Peers, people who worked for him and people he worked with are asked for LinkedIn Recommendations; 5 are already received (Sep 24 to Oct 23, 2026) and listed in the fact base. | `draft_outreach` produces a recommendation ask for former colleagues |

## Targeting boundaries

Core lane: airport, car rental, mobility and fleet operations leadership. Adjacent lane one: hospitality, venue, stadium, convention and hotel multi-unit operations. Adjacent lane two: parking, facilities services, storage and equipment rental, travel centers, EV charging, shuttle and transit contractors. Titles: Managing Director, VP Operations, Regional VP Operations, Regional Director of Operations, Director of Operations (multi-unit), General Manager (multi-site). Seniority floor: Director; ceiling: Senior VP. Geography: US-wide, relocation accepted, remote accepted. Hard exclusions (knockouts): posting not live or older than 30 days (override only by a human flag on the research row); already in `applied.jsonl` (same company and requisition); a required license James does not hold (CDL, PE, FAA Part 139 certificate); a municipal role requiring public financial disclosure; a single-site role below multi-site scope. Unresolved preferences (his questions 23 to 31) do not exclude a role; they attach a `preference_question` field the pack shows.

## Critical User Journeys (CUJs)

### CUJ 1: James installs the package

*   **Given**: Windows 11 with git, Python 3.11+ and uv on PATH; James's GitHub account invited as a read-only collaborator; an Aside account present under `%USERPROFILE%\.aside\u\`.
*   **When**: James's agent runs `git clone <repo-url> %USERPROFILE%\Developer\james-job-launch`, checks out tag `v0.1.0`, then runs `powershell -ExecutionPolicy Bypass -File bin\install.ps1 -Tag v0.1.0`.
*   **Then**: `uv sync --frozen` exits 0; the skills under `skills/` are copied into `%USERPROFILE%\.aside\u\<account>\skills\` (account chosen by matching `jloehr2131@gmail.com` in each account's settings, else James is asked to pick); `james-launch doctor check --json` exits 0 with `install: PASS`, `llm: PASS|FAIL`, `gates.transport` per gate, `windmill: not_configured` (optional); `skills/james-launch/ROUTINE.md` is printed with paste instructions. Nothing is sent, posted or submitted.

### CUJ 2: James runs the daily routine

*   **Given**: Installed; `.env` present; `james-facts.json` and the ledgers present; James signed in to LinkedIn as himself in his Aside browser.
*   **When**: The Aside routine fires on a weekday morning or James types "run my job launch".
*   **Then**: The agent verifies its LinkedIn identity (rule above), runs `jl-discover` which appends `packs/jobs/research/daily-<date>.jsonl`, runs `jl-contacts` which appends `packs/jobs/research/people-<date>.jsonl`, then `uv run james-launch run start --stage all --date <date> --json`. The CLI exits 0 (all PASS), 2 (one or more HOLD or DEFERRED) or 4 (nothing selectable). `packs/deliverables/<date>-<hhmm>/PACK.md` exists, lists selected roles ranked, each role's status (READY | HOLD | DEFERRED), the KPI line, and "what James does today". The agent reads PACK.md to James. Every outward item is a held draft.

### CUJ 3: A role is chosen and verified

*   **Given**: Scored roles in `packs/jobs/shortlist.jsonl`.
*   **When**: The graph runs `rank_select`, then per role `jd_reverse_engineer`, `tailor_resume`, `contacts`, `draft_outreach`, `mirofish_verify`, and finally `pack` for every selected role whatever its status.
*   **Then**: `packs/deliverables/<run-id>/<role-slug>/` contains `jd-map.md`, `REVIEW-RED.docx`, `CLEAN.docx` (absent when the fact audit holds), `contacts.json`, `messages.md`, `slopmonster.json`, `verdict.json`, `packet.md` and `receipts/<nn>-<gate>.json`. `verdict.json` has `status` in (PASS | FAIL | HOLD | DEFERRED) with the exact missing receipt named on HOLD and DEFERRED. `pack` runs even for held roles, so the hold is visible.

### CUJ 4: Weekly KPI review

*   **Given**: Ledger rows James appended with `james-launch ledger append --name <name> --data '<json>'`.
*   **When**: James runs `uv run james-launch kpi show --week current --json`.
*   **Then**: The output shows interviews this week (target 2), touches by type, applications, response rate (replies divided by touches older than 7 days), networking minutes share (target 70%), and `next_change` chosen by the decision table in the Ledger section. No number appears that is not a sum or ratio of ledger rows.

## Technical Plan (Architecture)

Three layers, one direction of flow. The Aside skill is the hands (browser capture under James's identity, read-only on employer boards and LinkedIn). The LangGraph graph is the spine (every step is a node with a typed state, a verify command and a receipt). Windmill is an optional clock (flow files that call the CLI; schedule off by default). The CLI in `bin/` is the only entry point either layer uses.

```text
James (Aside chat or routine)
  |
  v
skills/james-launch (front door + step skills + Lucy corpus + SlopMonster)   browser hands, identity guard, caps
  |  writes packs/jobs/research/daily-<date>.jsonl, people-<date>.jsonl
  v
bin/james-launch <noun> <verb> [--json]      exit 0 ok | 1 FAIL | 2 HOLD/DEFERRED | 3 usage | 4 blocked
  |
  v
workflows/langgraph/james_launch/graph.py
   discover -> knockouts -> score40 -> rank_select -> [per role: jd_reverse_engineer -> tailor_resume
   -> contacts -> draft_outreach -> mirofish_verify] -> pack -> kpi -> followup
  |                      |                        |                 |
  v                      v                        v                 v
packs/jobs          packs/deliverables        packs/ledger      gates: deslop (vendored), rig-s1gate, jev-image,
                    <run-id>/<role>/          (jsonl + lock)    MiroFish HTTP; transport local | ssh | none
  ^
  |
workflows/windmill (importable flows under f/james_launch/; schedule off by default)
```

### Gate transports (answers the reachability blocker)

Every external check runs through one function `gate_run(command, artifact) -> receipt` in `gates.py` that picks a transport in this order and records it in the receipt:

1. `local`: the binary exists on this machine (`deslop.py` is vendored under `skills/slopmonster/tools/`, so it is always local; `rig-s1gate` and `jev-image` are local only on Mike's Mac).
2. `ssh`: `JL_GATE_HOST` is set (James's machine: `rig128gb@192.168.68.88`, the same SSH path his Aside MCP bridge already uses). The function sends the artifact over stdin (`ssh <host> '<command-with-stdin>'`) and reads the JSON verdict from stdout. No file leaves the machine except the artifact being judged.
3. `none`: neither is available. The receipt is `DEFERRED` with `transport: none`, the item is DEFERRED, and the pack banner reads `UNVERIFIED: run from a machine with gate access or set JL_GATE_HOST`.

MiroFish: `MIROFISH_URL` (default `http://127.0.0.1:5001`). On James's machine `james-launch tunnel start` opens `ssh -N -L 5001:127.0.0.1:5001 rig128gb@192.168.68.88` in the background so the same URL works. Without a reachable MiroFish the panel runs in `local_panel` mode and the verdict is `DEFERRED_MIROFISH` (advisory only; never satisfies the 95% gate). Hosted Jev is reached through `rig-s1gate` and `jev-image` on the Mac over the `ssh` transport; James needs no Jev key on his machine.

### Data contracts

Role record (`packs/jobs/research/*.jsonl`, one object per line; written by the research workers and by `jl-discover`):

```json
{"id":"<company-slug>-<req>","company":"","title":"","req_id":"","url":"","ats":"","location":"",
 "remote_ok":false,"relocation_required":"","posted_date":"YYYY-MM-DD","posted_date_source":"",
 "salary_published":"","summary":"","must_haves":[],"nice_to_haves":[],"responsibilities":[],
 "why_james_fits":"","risks":[],"lane":"core|hospitality|adjacent","verified_at":"","verified_via":"",
 "dedupe_status":"NEW|SEEN_COMPANY_NEW_REQ","source_notes":""}
```

Person record (`packs/jobs/research/people*.jsonl`):

```json
{"company":"","name":"","title":"","source_url":"","evidence":"leadership-page|press-release|trade-press|linkedin",
 "confidence":"high|medium|low","relationship":"hiring-leader|peer|would-report-to-james|recruiter",
 "linkedin_verified":false,"note":""}
```

Shortlist row = role record plus `scores: {"<criterion_id>": {"score": 0-10, "evidence": "", "na": false}}` (40 entries), `composite_fit`, `composite_actionability`, `tier` (A | B | C), `gap_to_9: {"<criterion_id>": "figure or fact needed"}`, `knockout: null | "<reason>"`, `scored_count`, `preference_question: null | "Q23"`.

Selected (`packs/jobs/selected.json`): `{"run_id":"", "selected": ["<role_id>", ...], "shortfall": 0}`.

Per-role folder (`packs/deliverables/<run-id>/<role-slug>/`): `jd-map.md`, `REVIEW-RED.docx`, `CLEAN.docx`, `contacts.json` (`{"role_id":"", "people":[person record + "messages": {"note": "", "dm": "", "recommendation_ask": "", "inmail": null}}], "coverage": {"hiring-leader": n, "peer": n, "would-report-to-james": n, "recruiter": n}}`), `messages.md`, `slopmonster.json`, `verdict.json`, `packet.md`, `receipts/`.

Receipt (every file in `receipts/`, copied to `packs/ledger/receipts/<run-id>/`):

```json
{"receipt_id":"<run-id>-<role-slug>-<nn>-<gate>","step":"","gate":"deslop|s1gate|jev_image|jev_median3|mirofish|fact_audit|lint",
 "subject":"<artifact-id>:<sha12>","artifact":"","artifact_sha256":"","status":"PASS|FAIL|HOLD|DEFERRED",
 "label":"","probabilities":{},"confidence":null,"decision_id":"","command":"","exit_code":null,
 "transport":"local|ssh|none|http","stdout_excerpt":"","at":"ISO-8601"}
```

`verdict.json`: `{"role_id":"", "metric_type":"simulated_panel_composite", "disclaimer":"Simulated hiring-panel composite; not a real-world hiring probability.", "mode":"mirofish|local_panel|none", "iterations":[{"resume_sha12":"","composite":null,"advance_rate_pct":null,"jev_median":null}], "final": {"composite":null,"advance_rate_pct":null,"jev_median":null}, "status":"PASS|FAIL|HOLD|DEFERRED", "missing_receipts":[], "receipts":["receipts/01-...json"]}`.

Run state (`JLState`, TypedDict): `run_id`, `date`, `paths`, `facts`, `rubric`, `candidates`, `scored`, `selected`, `role_packs`, `kpis`, `holds`, `receipts`, `status_counts`. Each node returns a partial update; every node appends receipts.

### Node contracts

| Node | Input | Output | Transformation | Failure handling |
|---|---|---|---|---|
| discover | `packs/jobs/research/*.jsonl` | `candidates` | Parse; drop rows failing the schema (logged as a `lint` receipt FAIL); dedupe on company + req_id against `packs/ledger/applied.jsonl` | Zero valid rows: `status_counts.blocked += 1`; graph continues to `kpi` |
| knockouts | `candidates` | `candidates[*].knockout` | Rules in Targeting boundaries; recency 14 days or less PASS, 15 to 30 PASS with `recency: soft`, over 30 KNOCKOUT unless `recency_override: true` on the row | none; a knockout is a label |
| score40 | `candidates` | `scored` | Deterministic rules for G1, H1, H5, C1, C2; LLM judge (temperature 0) for the rest with an evidence quote required; 9 and 10 need a fact id, a posting quote or a research record, else capped at 8; N/A when the source cannot answer | LLM error: criteria N/A; `scored_count < 30` makes the row tier C with `gap_to_9.reason: undersourced` |
| rank_select | `scored` | `selected` | Sort by `composite_fit` desc, then `composite_actionability` desc, then `posted_date` desc; take up to 10 from tiers A then B; tier C only to fill, flagged | Fewer than 10: `selected.shortfall` states the count |
| jd_reverse_engineer | role record + fetched JD text | `jd_map` | Split into requirement lines; classify must-have, nice-to-have, responsibility, outcome, metric; per line: James proof (fact ids) or named gap; ideal-candidate profile from the posting | JD text missing: role `HOLD:JD_TEXT`; continues to pack |
| tailor_resume | `jd_map`, `facts`, v22 template | `resume_red_text`, `resume_clean_text`, DOCX files | Rules in the Resume section; fact audit before writing CLEAN | Audit failure: role `HOLD:FACT_AUDIT`; CLEAN not written; REVIEW-RED still written |
| contacts | role record, `people*.jsonl`, `contacts.jsonl` | `contacts` | Filter by company (normalized name match); require 3 people covering at least 2 relationship categories; dedupe rows (a person already in `contacts.jsonl` is kept with `prior_contact: true`) | Fewer than 3: role `HOLD:CONTACTS` with the missing categories named |
| draft_outreach | `contacts`, `jd_map`, `facts` | `messages` per person | Note (200 characters or fewer), DM (120 words or fewer), recommendation ask (peers and would-report-to), InMail only if Sales Navigator is confirmed; SlopMonster then Jev per message | A message failing SlopMonster after 2 rewrites is FAIL; all messages failing: role `HOLD:OUTREACH` |
| mirofish_verify | CLEAN text, JD text | `verdict` | Panel section below | Transport none: `local_panel` or `none`; verdict DEFERRED |
| pack | everything | deliverable folder, PACK.md | Writes every selected role's folder whatever its status; role status = worst item status (FAIL > HOLD > DEFERRED > PASS); run status from counts | Always runs |
| kpi | ledgers | `kpis` | Ledger section | Empty ledger: zeros with `empty_ledger: true` |
| followup | `touches.jsonl`, `replies.jsonl` | bump drafts for touches 6 business days old with no reply | SlopMonster + Jev `followup.note` | none |

Conditional edges: after each gated node, a role with a FAIL or HOLD skips only the nodes that depend on the failed artifact (a failed fact audit skips `mirofish_verify` for that role) and still reaches `pack`. No hold blocks another role.

### The 40-criterion questionnaire

Eight groups of five. Weights are per criterion and normalized at scoring time. The fit composite uses A, B, C, D, E, H1, H3, H5. The actionability composite uses F, G, H2 and never vetoes a role. Anchors: 0 = absent or disqualifying, 5 = present but weaker than the posting asks, 10 = the requirement is met by a confirmed fact with a figure. Source: P = posting text, F = fact base, R = research record, N = people file.

| Id | Criterion | W | Source | Evidence a 9 or 10 needs | If lower, the fact or figure that reaches 9 |
|---|---|---|---|---|---|
| A1 | Title level matches Managing Director or VP scope | 3 | P | Title in the target list | One level off; show scope equivalence from the posting |
| A2 | Multi-site scope (sites, units, venues) | 3 | P | 20 or more sites or a stated region | Fewer sites named; cite F-DEN-01 |
| A3 | P&L ownership and revenue scale | 3 | P | $50M or more P&L named | No revenue named; use F-DEN-01 |
| A4 | Headcount leadership scale | 3 | P | 300 or more employees or 20 or more managers | None named; use F-DEN-02 |
| A5 | Fleet, asset or inventory management responsibility | 3 | P | Fleet or asset P&L named | No fleet; cite F-FM-01 |
| B1 | Airport or travel-hub operating environment | 2.5 | P | Airport operations named | Off-airport; cite F-DEN-03 |
| B2 | Rental, mobility or fleet services industry | 2.5 | P | Industry match | Other industry; cite F-DEN-01 |
| B3 | Hospitality, venue or concessions industry | 2.5 | P | Sector match | Not hospitality; cite F-CP-01 |
| B4 | High-volume customer flow with CX metrics named | 2.5 | P | NPS or CSAT named | No metric named; cite F-DEN-04 |
| B5 | Adjacent-lane transfer distance | 2.5 | P | Core 10, adjacent one 7, adjacent two 5 | n/a |
| C1 | Years of multi-site leadership required | 3 | P | 15 or fewer years asked | More, or a sector-specific year count |
| C2 | Education requirement met | 3 | P | Bachelor's or none | Graduate degree asked (question for James) |
| C3 | Named systems he has used | 3 | P | UKG, Blue Yonder, Medallia or Microsoft named | Other systems named (list them) |
| C4 | Required certifications or licenses he lacks | 3 | P | None required | Each named credential he does not hold |
| C5 | Required functional experience he has | 3 | P | 3 or more of P&L, revenue management, pricing, labor standards | Each required function missing from F |
| D1 | Union labor relations in scope | 2 | P | Named as required | Non-union environment (5, not a gap) |
| D2 | Manager development or bench building in scope | 2 | P | Named | Not mentioned; cite F-DEN-05 |
| D3 | Direct reports at manager or director level | 2 | P | 5 or more | Fewer or unnamed |
| D4 | Governance complexity (franchise, concession, matrix) | 2 | P | Named | n/a |
| D5 | Turnaround, peak-season or crisis leadership demanded | 2 | P | Named | Not demanded; cite F-FM-02 |
| E1 | Growth or market-share outcome demanded | 2.5 | P | Named | Not demanded; cite F-DEN-06 |
| E2 | Margin or cost outcome demanded | 2.5 | P | Named | Not demanded; cite F-DEN-07 |
| E3 | Customer experience outcome demanded | 2.5 | P | Named with a metric | No metric |
| E4 | Operational metric outcome demanded | 2.5 | P | Named with a metric | No metric; cite F-FM-01 or F-DEN-04 |
| E5 | Team or retention outcome demanded | 2.5 | P | Named | Not named; cite F-DEN-05 |
| F1 | Location he accepts | 2 | P | Denver or remote | State not on his list (Q24) |
| F2 | Remote or hybrid allowed | 2 | P | Remote 10, hybrid 7, on-site 5 | n/a |
| F3 | Travel requirement | 2 | P | 25% or less | Travel above 50% |
| F4 | On-site start compatible with relocation | 2 | P | Relocation accepted or remote | Immediate local residency required |
| F5 | Region matches where he has led | 2 | P | Same region | New region |
| G1 | Posting recency | 1.5 | P | 7 days or less 10, 14 or less 9, 21 or less 7, 30 or less 5 | n/a |
| G2 | Employer hiring velocity | 1.5 | R | 3 or more live ops roles found | Fewer found |
| G3 | Similar live postings in the corpus | 1.5 | R | 5 or more | Fewer in this run |
| G4 | Backfill or growth signal | 1.5 | P | "Due to growth" or similar | Not stated |
| G5 | Employer size and stability | 1.5 | R | Public or 1,000 or more employees | Small or unknown |
| H1 | Must-haves matched by confirmed facts | 3 | P + F | 90% or more matched (deterministic count) | Each unmatched must-have |
| H2 | Referral path available | 3 | N | A named hiring leader or peer with high confidence | No person found (capture pending) |
| H3 | Recency of matching experience | 3 | F | Most recent role matches 80% or more of must-haves | An older role carries the match |
| H4 | Differentiators the posting values | 3 | P + F | 2 or more of #1 market share, 18-25% margin, 18 promotions, record utilization | Posting values none |
| H5 | Gap severity | 3 | P + F | 0 unmet hard must-haves 10, 1 gives 7, 2 gives 4, 3 or more gives 1 | Each unmet must-have |

N/A rule: a criterion whose source cannot answer it is `na: true` and dropped from the weighted mean. A row needs 30 or more scored criteria; fewer is tier C. Tiers: A = fit composite 9.0 or more, no fit criterion below 7, at least 12 criteria at 9 or 10; B = fit composite 8.0 or more, no fit criterion below 6; C = anything else (eligible only to fill a shortfall, flagged). Repeatability: scores are computed once per role per run and stored with a hash of the role record; the stored scores are reused until the record changes. A new run on identical input may move a criterion by one point; the test asserts that bound.

### Resume generation rules

*   Template: `packs/templates/James-Loehr-Resume-v22.docx` (immutable; sha256 in `packs/facts/README.md`). Paragraphs are replaced in place; styles, margins and numbering are preserved; metadata is James's.
*   Headline: the posting's title words, then "Multi-Unit & Airport Operations | P&L, Fleet & Revenue Management". Summary: 40 to 65 words leading with the posting's top outcome, two or three facts with figures.
*   Bullets: Denver role 3 to 5 chosen by phrase match to the posting's must-haves (each tagged with fact ids); Austin-San Antonio 1 to 2; Fort Myers 1 to 2; District Manager DEN 1 to 2; Chicago 1; Midway 1; Loehr Impact Ventures 1; Centerplate 1 to 2 only for hospitality and venue roles; earlier roles one line.
*   Page-1 term mirror: at least 60% of the posting's must-have phrases appear verbatim where facts support them; the coverage number is written to `jd-map.md`.
*   REVIEW-RED adds up to three ideal-example lines in red (CC0000) with `[bracketed]` figures drawn only from `open_questions`, each marked with the open question it depends on. CLEAN contains none of them.
*   Fact audit (deterministic, before CLEAN is written): every numeral, date, employer, title, system and certification in CLEAN must appear in a confirmed fact value; any `[bracket]` fails; any numeral outside the fact set fails; any banned phrase fails. A failure writes `HOLD:FACT_AUDIT` with the offending spans.
*   Rendering: Windows exports PDF through Word (`docx2pdf`); macOS and Linux export through textutil HTML and a headless browser, or LibreOffice when present. The render path is recorded in the receipt.
*   Length: 2 pages; 3 only for hospitality roles that include the Centerplate bullets, and the packet says so.

### Hiring panel and MiroFish protocol

Five seats, fixed for every role (fictional personas, labeled as such in the seed): ATS and recruiter operations; executive recruiter for operations roles (six-second pass, narrative, timeline); hiring executive (VP or COO of operations: P&L scope, multi-unit leadership, fleet and revenue management, labor relations, team development, results); skeptical COO (the short Austin tenure, the exit, metric credibility, industry transfer); candidate advocate (strongest truthful reading, rejects unsupported claims).

Each seat returns JSON `{"verdict":"ADVANCE|REJECT","score_0_100":n,"top_strength":"","top_blocker":"","truthful_fix":""}`. Composite = mean of seat scores. Advance rate (percent) = 100 x seats with ADVANCE divided by 5; the pass rule reads advance_rate_pct >= 95, so four of five seats (80) cannot pass. Jev median-of-3 runs `resume.screen` and `resume.recruiter` on the CLEAN text and takes the median table grade per rubric.

Pass rule: `composite >= 95 AND advance_rate_pct >= 95 AND both Jev medians >= 0.90` (five of five seats). Iterations: up to three resume versions; each re-runs the panel and Jev. After the third, if the rule is unmet, status is `HOLD` with the blockers listed; never `PASS`. `local_panel` never satisfies the rule: the verdict is `DEFERRED_MIROFISH` with the local numbers shown as advisory.

MiroFish HTTP (no auth; LAN or tunnel): `POST /api/graph/ontology/generate` multipart (`project_name`, `simulation_requirement`, `additional_context`, `files=@seed.md`) then `POST /api/graph/build` `{project_id, graph_name, chunk_size: 700, chunk_overlap: 70}` polled at `GET /api/graph/task/<task_id>` every 5 s up to 360 s; `GET /api/simulation/entities/<graph_id>` to pick panel entity types; `POST /api/simulation/create` `{project_id, graph_id, enable_twitter: false, enable_reddit: true}`; `POST /api/simulation/prepare` `{simulation_id, entity_types, use_llm_for_profiles: true, parallel_profile_count: 5}` polled at `POST /api/simulation/prepare/status` every 5 s up to 420 s; `GET /api/simulation/<id>/profiles?platform=reddit`; `POST /api/simulation/start` `{simulation_id, platform: "reddit", max_rounds: 4, enable_graph_memory_update: true}` polled at `GET /api/simulation/<id>/run-status` every 5 s up to 360 s; `POST /api/simulation/interview` `{simulation_id, agent_id, prompt, platform: "reddit", timeout: 110}` per seat; `POST /api/simulation/stop` `{simulation_id}`. Retries: 2 on connection errors, none on 4xx. Timeout or exhausted retries falls to `local_panel`.

### Gate matrix

| Artifact | Checker | Pass means | On miss | Receipt gate |
|---|---|---|---|---|
| Every outward text | SlopMonster `deslop.py` | 5 of 5 categories, exit 0 | FAIL; rewrite twice, then FAIL stays | deslop |
| Connection note | `rig-s1gate check outreach.first --subject <id:sha12>` | exit 0 | exit 1 FAIL, exit 2 HOLD | s1gate |
| First message or DM | `rig-s1gate check outreach.intro` | exit 0 | same | s1gate |
| Recommendation ask | `rig-s1gate check outreach.grounded` | exit 0 | same | s1gate |
| Bump | `rig-s1gate check followup.note` | exit 0 | same | s1gate |
| Each contact | `rig-s1gate check contact.pick` | exit 0 | exit 2 HOLD:CONTACT_UNVERIFIED | s1gate |
| CLEAN resume text | `resume.screen` and `resume.recruiter`, 3 runs each, median | both medians 0.90 or more | below: iterate; after 3, HOLD | jev_median3 |
| CLEAN resume facts | fact audit | 0 violations | HOLD:FACT_AUDIT | fact_audit |
| All deliverables | lint | 0 banned, 0 em dashes, 0 unlabeled 95%, 0 dollars | FAIL | lint |
| Resume page renders, PACK render | `jev-image check` with a verifiable question and a 3-option rubric | expected label, probability 0.70 or more | 0.50 to 0.70 HOLD:VISUAL, below 0.50 FAIL | jev_image |
| Role verdict | panel + Jev rule above | PASS rule met | HOLD or DEFERRED_MIROFISH | mirofish, jev_median3 |
| Done claim for the build | `rig-s1gate check done.claim --subject <run-id>:<PACK sha12>` | exit 0 | ESCALATE to Mike | s1gate |

### External services

The CLI and ledger are cross-platform (fcntl on POSIX, msvcrt or a lockfile fallback on Windows) and tunnel stop uses taskkill on Windows.

| Service | Required for | Runs on | Supplied by | Without it |
|---|---|---|---|---|
| LLM (OpenAI-compatible, non-Flash) | scoring judge, JD map, resume text, messages, local panel | any endpoint in `JL_LLM_BASE_URL` | James (an API key) or the RIG gateway over the tunnel | run stops at `score40` with `BLOCKED:LLM` |
| SlopMonster deslop | every outward text | vendored, local | this repo | n/a |
| Hosted Jev (`rig-s1gate`, `jev-image`) | all gates | Mike's Mac | Mike | `transport: none`, DEFERRED, UNVERIFIED banner |
| MiroFish backend | the 95% gate | Mike's Mac, port 5001 | Mike (Zep key and gateway on his side) | `local_panel` advisory, DEFERRED_MIROFISH |
| SSH to the Mac | transports and the tunnel | James's machine already has the key (his Aside MCP bridge uses it) | existing | same as above |
| Windmill | optional scheduling | James's machine, Docker | James | Aside routine only |

### Research producers

Initial research (this build): three slices written by model-pinned workers into `packs/jobs/research/slice-1..3.jsonl` and `people-slice-*.jsonl`, each row fetched from the employer's source on 2026-11-30. Daily research (James's machine): `jl-discover` runs web search plus the ATS public APIs listed in its SKILL.md and appends `daily-<date>.jsonl` with the role schema; `jl-contacts` runs under James's identity, reads LinkedIn people search and incumbent profiles, and appends `people-<date>.jsonl` with `linkedin_verified: true`. "Verified live" means the posting was fetched today from the employer's career page or ATS API and shows an apply path; `verified_via` names the path.

### Ledger and KPI definitions

Append-only files under `packs/ledger/`, each row `{"at":"ISO-8601","run_id":"","role_id":"","company":"","type":"","value":{},"note":""}`. `touches.jsonl` types: `connect_sent`, `dm_sent`, `inmail_sent`, `follow`, `comment`, `note`, each with `person`, `minutes`, `lane` (networking or applying), `sent_at`. `applied.jsonl`: `applied` with `applied_at`, `channel`. `replies.jsonl`: `reply` with `from`, `answers_touch_at`. `interviews.jsonl`: `interview` with `stage`, `scheduled_at`. `runs.jsonl`: `run_started`, `run_withdrawn`. KPI: interviews this week = `interview` rows in the ISO week (target 2); response rate = `reply` rows divided by touches with `sent_at` older than 7 days; networking share = networking minutes over all minutes; follow-up timing starts at the touch's `sent_at` (6 business days). Decision table for `next_change`: networking share below 60% raises networking blocks; touches at cap and response rate below 10% rewrites the hook line; response rate 20% or more and applications below 5 raises applications; otherwise "keep the rhythm".

### Scheduler arrangement

The Aside routine is the only active scheduler by default. Windmill flows ship under `workflows/windmill/f/james_launch/` in the raw-sync layout (`<name>__flow/flow.yaml`, `<name>.schedule.yaml` with a 6-field cron that starts with seconds, `wmill.yaml` with `nonDottedPaths: true`); the schedule files are included with `enabled: false`. If James enables Windmill (`wmill sync push --include-schedules`), he disables the Aside routine's CLI step and keeps its browser capture step. Both paths take `packs/ledger/.lock` before writing; a run id is `<date>-<hhmm>`; a second run in the same minute appends `-b`. James registers the Aside routine himself after the installer prints it.

### CLI grammar

`james-launch <noun> <verb> [flags] --json`. `run start --stage <name|all> [--date] [--roles]`; `score file --in <path>`; `resume build --role <id>`; `resume render --role <id>`; `contacts build --role <id>`; `outreach draft --role <id>`; `verify panel --role <id> [--mode auto|mirofish|local_panel|none]`; `kpi show --week <current|YYYY-Www>`; `ledger append --name <applied|touches|replies|interviews|runs> --data <json>`; `ledger list --name <name>`; `lint check --path <path>`; `doctor check`; `tunnel start|stop`; `update skills`. Envelope: `{"ok":bool,"noun":"","verb":"","exit":0,"data":{},"receipts":[],"holds":[],"generated_at":""}`. Exit codes: 0 ok, 1 FAIL present, 2 HOLD or DEFERRED present, 3 usage, 4 blocked.

### Installation and versioning

Bootstrap: `git clone` then `bin/install.ps1 -Tag <tag>`. The installer checks git, Python 3.11+ and uv (offers the pinned uv install command from `stack-research.md`); runs `uv sync --frozen`; copies `skills/*` into the detected Aside account's `skills/` folder (copy, not symlink: Windows symlinks need Developer Mode); `james-launch update skills` re-copies after a `git pull`; writes `.env` from `.env.example` if absent; runs `doctor`; prints the routine. Versions: the repo is pinned by a git tag; Python package pins come from `../pins.json`. Windmill is a separate optional step documented in `workflows/windmill/README.md`.

### Privacy scope

Outward artifacts (CLEAN.docx, messages, notes, asks, packet.md, PACK.md): lint enforces no banned phrase, no em dash, no dollar figure, no unlabeled 95%, no bracket. Repository-wide: no street address, no birthday, no `james-os` content anywhere. Exceptions the lint allows outside outward artifacts: test fixtures under `tests/fixtures/` that contain banned phrases on purpose, research rows' `salary_published` (from the posting, never James's figures), and design documents that quote a rule in order to ban it. Contacts (names, titles, public URLs) and the first pack are committed so James receives them on clone; later daily deliverables are gitignored.

### Pack identity and rollback

Run id `<date>-<hhmm>[-b]`; each run writes only its own folder. A withdrawn run deletes its folder and appends a `run_withdrawn` row to `runs.jsonl`; ledger rows written by that run stay (append-only) and carry its run id so the KPI can exclude them.

### Definition of done

Three separate claims. Software build done: `bin/verify.sh` exits 0 (tests, lint, doctor, Windmill schema check) and every blueprint task has an EVIDENCE.md row. First pack accepted: each selected role's verdict is PASS, or its HOLD names the exact missing receipt; PACK.md exists; Jev `done.claim` on the pack exits 0 or ESCALATE (reported, never self-certified). Post-install validation: the installer run on James's machine recorded in EVIDENCE.md; until then the install claim is `UNVERIFIED_ON_WINDOWS`.

## Feature sources (every feature traced to the brief or to a logged decision)

Brief asks are numbered as in `concepts_brief.md`. "Decision" means a reversible design choice recorded below with its reversal trigger.

| Feature | Source | Status |
|---|---|---|
| 20 scored live roles, 10 selected | Ask 1, Ask 10 | brief |
| 40-criterion questionnaire, 0 to 10, evidence for 9 and 10, gap-to-9 per criterion | Ask 7 | brief |
| Line-by-line JD reverse engineering, ideal-candidate profile, "we must interview James" resume | Ask 6 | brief |
| Tailored resumes with facts and figures (REVIEW-RED and CLEAN, fact audit) | Ask 6, Ask 10 | brief |
| Three or more contacts per company (hiring leader, peer, would-report-to, recruiter) | Ask 4 | brief |
| Draft messaging per contact with SlopMonster (anti-slop monster) | Ask 4, Ask 10 | brief |
| DM, follow, Sales Navigator InMail (pending tier), recommendation asks | Ask 4 | brief; InMail pending question 7 |
| MiroFish five-seat panel, 95% composite, Jev median-of-3 | Ask 2, Ask 10, Ask 11 | brief |
| Two interviews per week KPI | Ask 5 | brief |
| LangGraph workflow | Ask 3 | brief |
| Windmill workflows, packaged and importable | Ask 3 | brief |
| Aside routine James runs after the first pack | Ask 3 | brief |
| Private GitHub repo, 4 folders, skills, Lucy corpus, James clones it | Ask 8, Ask 9 | brief |
| Jev and Jev Image on the result | Ask 11 | brief |
| EGM design review and Swarm build | Ask 11 | brief |
| Resume v22 reconciled with LinkedIn | Mike, 2026-11-30 (third message) | brief |
| Lucy corpus vendored without `state/`; SlopMonster vendored with its MIT license | Decision D1 | reversible |
| Gate transports local, ssh, none; SSH tunnel for MiroFish | Decision D2 (the goldfish reachability blocker) | reversible |
| Windmill schedule off by default; Aside routine is the active scheduler | Decision D3 | reversible |
| Append-only ledgers and the KPI decision table | Decision D4 (needed to measure ask 5) | reversible |
| Skills copied, not symlinked; installer detects the Aside account | Decision D5 (Windows symlinks need Developer Mode) | reversible |
| First pack committed, later deliverables gitignored; no top-level license | Decision D6 | reversible |
| Blueprints under `packs/blueprints/` | Decision D7 (Mike's four-folder rule) | reversible |
| Lint that enforces the lane rules mechanically | Decision D8 (lane doctrine) | reversible |

## What done looks like (the surfaces)

Entry points (the "routes" of this package) and the surface each one produces:

| Entry point | Surface produced |
|---|---|
| `james-launch run start --stage all --json` (Aside routine, Windmill flow, or terminal) | `packs/deliverables/<run-id>/PACK.md` plus one `<role-slug>/` folder per selected role |
| `james-launch doctor check --json` | the install report (install, llm, gate transports, windmill, linkedin_identity, linkedin_batch3) |
| `james-launch kpi show --week current --json` | the weekly KPI card (interviews, touches, applications, response rate, networking share, next_change, caps_exceeded) |
| The Aside chat brief the routine reads to James | the PACK.md banner and the "what James does today" list |

`PACK.md` layout (the main screen):

```text
# Job launch pack <run-id>
READY 6 | HOLD 3 | DEFERRED 1        (or: UNVERIFIED: no gate transport available)

## Roles ranked
| # | Company | Title | Location | Fit | Tier | Status | Apply with |
| 1 | ... | ... | ... | 9.2 | A | READY | CLEAN.docx |

## Holds (exact missing receipt)
- <role>: HOLD:CONTACTS (missing category: would-report-to-james)
- <role>: DEFERRED_MIROFISH (MiroFish unreachable, local panel advisory only)

## KPI
Interviews this week 1 of 2 | touches 12 | applications 4 | response rate 8% | networking 64%

## What James does today
1. Apply to <role> with CLEAN.docx; send note to <person> (messages.md, 200 characters or fewer).
2. Ask <former colleague> for a LinkedIn recommendation (draft in messages.md).
```

1. `PACK.md` at `packs/deliverables/<run-id>/PACK.md`: the banner line, a ranked table of selected roles (rank, company, title, location, fit composite, tier, status), one line per hold with the exact missing receipt, the KPI line (interviews this week against 2, touches, applications, networking share), and a "what James does today" list ordered by action.
2. `packet.md` per role: the role, why James wins it (three facts with figures), the JD map summary (must-haves matched, gaps), the three or more people with the message file to use, the resume file to attach, and the verdict line.
3. `messages.md` per role: for each person, the connection note (200 characters or fewer), the DM, the recommendation ask where it applies, each with its SlopMonster and Jev receipt ids.
4. `CLEAN.docx` and `REVIEW-RED.docx` per role, 2 pages, rendered to PNG and judged by hosted Jev Image with receipts on disk.
5. `verdict.json` per role with `metric_type: simulated_panel_composite`, the disclaimer, iterations, final numbers and status.
6. The Aside chat brief the routine reads to James: the PACK.md banner and the "what James does today" list, nothing else.
7. `james-launch doctor check --json`: install, llm, gate transports, windmill, linkedin_identity, linkedin_batch3.
8. `james-launch kpi show --week current --json`: interviews, touches, applications, response rate, networking share, next_change, caps_exceeded.

## Alternatives Considered

### Alternative A: Extend Mike's `/jobsearchos` with a James profile

*   **Pros**: one codebase; Mike's scorer, gates and the MiroFish harness already exist and are tested.
*   **Cons**: that repo hard-codes Mike's identity floors (apply from his address, a base-pay floor, a blocked company by name, per-role approval by Mike) in code and in 27 bots; a profile switch leaves those in James's path. It is not installable on Windows and not private to James.
*   **Reason for Rejection**: identity coupling and the install target. Reused instead: the MiroFish panel sequence and the SlopMonster checker are vendored with no identity rules attached.

### Alternative B: Windmill as the only scheduler, no Aside routine

*   **Pros**: one scheduler; the RIG workflow artifact gate reads Windmill artifacts.
*   **Cons**: requires Docker on James's Windows machine, which is unverified; cannot do the browser capture, which must run inside Aside under James's identity; adds a service to maintain for one person's daily run.
*   **Reason for Rejection**: operational burden and the browser capture gap. Windmill stays as importable flows with schedule off by default.

### Alternative C: The agent drives LinkedIn inside the graph

*   **Pros**: fully hands-off contact research and outreach.
*   **Cons**: breaks on throttle and checkpoint pages; cannot satisfy the identity guard with a read-back; the lane's 2026-10-20 decision made LinkedIn writes manual; a node that types into LinkedIn has no honest receipt for what was sent.
*   **Reason for Rejection**: the lane rules and the missing receipt. The skill captures people into a file; the graph consumes it.

### Alternative D: One-time pack only, no package

*   **Pros**: James gets 10 applications and 30 messages this week; no LangGraph, Windmill or installer to maintain.
*   **Cons**: the method does not repeat; next week is manual again; the brief asks for an installable routine with LangGraph and Windmill.
*   **Reason for Rejection**: the brief. The first pack is still produced in this build, so week-one value is not delayed.

## Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Gates unreachable from James's machine (LAN or Tailscale down) | transport `none` writes DEFERRED receipts and an UNVERIFIED banner; nothing passes; drafts are still useful |
| LinkedIn session drift (logged out, or another account) | identity guard halts LinkedIn steps with exit 4; capture files do not grow; `discover` continues from ATS APIs |
| Windmill and Aside both running | single scheduler by default; file lock on the ledger; run id with minute resolution |
| LLM cost and non-determinism | temperature 0; scores cached by role-record hash; max calls per run recorded; panel max 4 rounds; iterations max 3 |
| Invented facts in resumes | fact audit before CLEAN; bracket regex; numeral whitelist from the fact base |
| Vacuous gate passes | every gate needs a receipt file with a status; `pack` counts receipts and writes the missing list |
| Quota pressure producing weak roles | shortfall stated; tiers never relaxed silently; tier C needs a flag |
| Personal data in git | business contact data with public URLs only; first pack committed; later deliverables gitignored |
| Word rendering differs on Windows | PDF export through Word on Windows; macOS render path recorded in the receipt |
| Flash model sneaking in | CLI rejects Flash ids; routine contract names the rule |

--------------------------------------------------------------------------------

## Non-Functional Requirements

*   **Security & Privacy**: private repository; secrets only in `.env`; lint rules above; James's LinkedIn password never requested or typed by an agent.
*   **Performance & Latency**: a full run over 20 to 30 roles targets under 20 minutes excluding browser capture and the panel.
*   **Rollout & Rollback**: append-only ledgers; per-run folders; tag-pinned installs; `run_withdrawn` rows.
*   **Portability**: Python 3.11+, uv, git; Windows-first installer, bash installer elsewhere; `pathlib` everywhere.

--------------------------------------------------------------------------------

### Additional Resources

*   Brief and rules: [concepts_brief.md](./concepts_brief.md); lane doctrine `~/.aside/u/0/doctrine/james-lane.md`; project memory `~/.aside/u/0/projects/james-job/MEMORY.md`
*   Reused: MiroFish panel sequence from `~/Developer/job-search-os/harness/mirofish_resume_loop.py`; SlopMonster `tools/deslop.py` from `~/Developer/SlopMonster` (MIT, (c) 2026 Jack Roberts, license kept in the vendored folder); Lucy corpus from `~/.omp/agent/skills/lucy-skills/`
*   Reviews: `reviews/zoom_out_report.md`, `reviews/comprehension_report.md`, `reviews/design_critic_report.md`, `reviews/implementation_readiness_report.md`
*   Pins and Windmill layout: `../stack-research.md`, `../pins.json`

### Future Improvements

*   A weekly rejection review that joins rejections to lane and channel and feeds the criterion weights.

--------------------------------------------------------------------------------

## Detailed Implementation Plan

Phases, each with a verify command. Files are listed per phase.

### Phase 1: foundation (verify: `uv run pytest -k "lint or scoring" -q` exits 0)

#### 1. `pyproject.toml` (Create)
*   Pins from `../pins.json`; console script `james-launch = "james_launch.cli:main"`; package path `workflows/langgraph`.
#### 2. `packs/facts/james-facts.json` and `packs/facts/README.md` (Create; built in this build)
#### 3. `packs/facts/james-preferences.json` (Create)
#### 4. `packs/facts/open-questions.md` (Create)
#### 5. `packs/rubric/criteria-40.json` and `packs/rubric/README.md` (Create)
#### 6. `workflows/langgraph/james_launch/lint.py` (Create)
#### 7. `workflows/langgraph/james_launch/scoring.py` (Create)
#### 8. `workflows/langgraph/james_launch/llm.py` (Create)

### Phase 2: graph (verify: `uv run pytest -k graph -q` exits 0)

#### 9. `workflows/langgraph/james_launch/state.py` (Create)
#### 10. `workflows/langgraph/james_launch/gates.py` (Create)
#### 11. `workflows/langgraph/james_launch/resume.py` (Create)
#### 12. `workflows/langgraph/james_launch/panel.py` (Create)
#### 13. `workflows/langgraph/james_launch/nodes.py` (Create)
#### 14. `workflows/langgraph/james_launch/graph.py` and `__init__.py` (Create)
#### 15. `workflows/langgraph/james_launch/outreach.py` (Create)
#### 16. `workflows/langgraph/james_launch/ledger.py` and `kpi.py` (Create)
#### 17. `workflows/langgraph/james_launch/cli.py` (Create)
#### 18. `workflows/langgraph/tests/` (Create): `test_lint.py`, `test_scoring.py`, `test_resume.py`, `test_gates.py`, `test_graph.py`, `test_ledger.py`, `test_kpi.py`, `test_cli.py`

### Phase 3: skills, installer, Windmill (verify: `bin/verify.sh` exits 0 on macOS)

#### 19. `skills/james-launch/SKILL.md` and `ROUTINE.md` (Create)
#### 20. `skills/jl-discover/`, `jl-score40/`, `jl-jd-reverse/`, `jl-resume/`, `jl-contacts/`, `jl-outreach/`, `jl-mirofish/`, `jl-apply/`, `jl-followup/`, `jl-kpi/` each `SKILL.md` (Create)
#### 21. `skills/lucy-skills/` (Copy; exact list: `SKILL.md`, `playbooks/interview-practice.md`, `playbooks/optimize-linkedin.md`, `scripts/linkedin_profile_audit.js`, `scripts/outreach_lint.mjs`, `scripts/packet_lint.mjs`, `scripts/profile_keyword_gap.py`, `scripts/selftest.mjs`, `scripts/tailor_resume.py`, `scripts/warm_network_scan.js`, the 28 `sub-skills/**/*.md`; excludes `state/` and `*.bak*`)
#### 22. `skills/slopmonster/` (Copy; exact list: `SKILL.md`, `LICENSE`, `README.md`, `tools/deslop.py`, `tools/cleanse.sh`, `references/principles.md`, `references/signs-of-ai-writing.md`, `references/sources.md`)
#### 23. `bin/james-launch`, `bin/install.ps1`, `bin/install.sh`, `bin/verify.sh` (Create)
#### 24. `workflows/windmill/` (Create): `wmill.yaml`, `f/james_launch/folder.meta.yaml`, `f/james_launch/daily__flow/flow.yaml`, `f/james_launch/weekly_review__flow/flow.yaml`, `f/james_launch/artifact_gate__flow/flow.yaml`, `f/james_launch/scripts/daily.sh`, `weekly.sh`, `artifact_gate.sh` (each with its `.script.yaml`), `f/james_launch/weekday_morning.schedule.yaml` and `weekly.schedule.yaml` (6-field cron, `enabled: false`), `docker-compose.yml` (image `ghcr.io/windmill-labs/windmill:1.891.0`, repo mounted at `/workspace/james-job-launch`, `WHITELIST_ENVS`), `README.md`, `validate.py`
#### 25. `README.md`, `AGENTS.md`, `EVIDENCE.md`, `.gitignore`, `.env.example` (Create; no top-level LICENSE)

### Phase 4: first pack (verify: `uv run james-launch run start --stage all --json` exits 0 or 2 and `PACK.md` exists)

#### 26. `packs/jobs/research/slice-1..3.jsonl`, `people-slice-*.jsonl`, `slice-*-notes.md` (research workers)
#### 27. `packs/jobs/shortlist.jsonl`, `selected.json` (CLI)
#### 28. `packs/deliverables/<run-id>/<role-slug>/` (CLI, one per selected role)
#### 29. `packs/deliverables/<run-id>/PACK.md` (CLI)

### Phase 5: ship (verify: `git ls-remote --tags origin` shows `v0.1.0`; `gh api repos/mrodgersjs-web/james-job-launch/collaborators/jloehr2131/permission` returns pull)

#### 30. Private repository, tag `v0.1.0`, collaborator `jloehr2131` (pull)
#### 31. `EVIDENCE.md` rows for every task and the three done claims

### Minimum evidence and shortfall rules

Fewer than 20 knockout-free roles: the shortlist holds what exists and `PACK.md` states `SHORTFALL: N roles`. Fewer than 10 roles in tiers A or B: fewer are selected and `selected.shortfall` holds the integer max(0, 10 - selected A-or-B count); a tier C fill needs a human flag and does not reduce it. Fewer than 3 contacts: `HOLD:CONTACTS`. No message passing the gates: `HOLD:OUTREACH`. No MiroFish: `DEFERRED_MIROFISH`. The quota is never filled silently.
