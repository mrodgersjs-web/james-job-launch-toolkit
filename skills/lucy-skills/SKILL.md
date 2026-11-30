---
name: lucy-skills
description: "Meta skill and slash command (/lucy-skills) built from all 527 Career Growth With Lucy videos (Lucy Gilmour, ex-recruiter). Routes to 8 focus areas and their sub-skill checklists (positioning, LinkedIn profile section by section, LinkedIn activity and 20-10-5, resume/ATS/cover letter, direct-approach job search, the full interview process for practice, salary negotiation, career growth), then executes them. USE WHEN Mike says /lucy-skills, 'optimize my LinkedIn', 'do what Lucy says', 'Lucy audit', 'run my interview practice', 'fix my resume the Lucy way', 'salary script', or 'plan my job-search week'. Profile edits are shown as exact before/after values and applied only after Mike approves them."
---

# lucy-skills: the Lucy Gilmour operating system for Mike's job search

**Router plus runbooks.** Doctrine lives in `sub-skills/`, and each checklist item carries `SRC:` videoIds.
Load only the sub-skill a command needs.

## Source and scope (read once)

- **Corpus:** 527 items (174 long-form, 353 Shorts), 472 with transcripts. It is kept locally at
  `~/Documents/ChatGPT/Operation Get a Job/pre-interview/corpus/`. On 2026-09-22 the channel header still read "527 videos"
  and the first pages showed no new IDs, so the corpus is current as of that date.
- **Extraction:** five readers covered every transcript that has text. The result is about 840 checklist rules, paraphrased,
  with every SRC id resolved against the corpus index. A copyright gate checks for quoted spans over 12 words and for
  12-word verbatim runs against the corpus. It ended with **0 long quotes**, and the 3 short generic overlaps it found were reworded.
- **Privacy:** the transcripts never leave this machine. This skill holds only synthesis. If it is ever mirrored to the public
  `rig-skills` repo, `state/` and anything under the Operation Get a Job folder stay out.
- **Every number she gives is labelled "(Lucy's claim)".** Her videos also pitch her paid program; items that exist to sell it are marked `[PITCH]`.
- **She contradicts herself over time.** Examples: Open to Work went from "never" in 2023 to "Recruiters only" in 2024-25, and her skills limit and
  connection-volume numbers shift between videos. Use **the latest dated position** unless Mike decides otherwise.
  The dated list is in `sub-skills/linkedin-profile/_principles-mistakes-contradictions.md`.

## The 8 focus areas (meta → sub-skills)

| # | Focus area | Sub-skill file(s) | Rules | Mike's lane owner |
|---|---|---|---|---|
| 1 | **Positioning** (A-player target, positioning vs lying, 60-day 5-step framework) | `sub-skills/positioning.md` | ~28 | foundation; every other area reads it |
| 2 | **LinkedIn profile** (18 section sub-skills) | `sub-skills/linkedin-profile/*.md` | ~120 | `playbooks/optimize-linkedin.md` |
| 3 | **LinkedIn activity** (posting, commenting, 20-10-5, messaging, first-to-apply, scams) | `sub-skills/linkedin-activity.md` | ~44 | daily rhythm |
| 4 | **Resume / ATS / cover letter** | `sub-skills/resume.md` | 181 | ApplyPilot resume registry is the source of truth |
| 5 | **Job search, direct approach** (hiring managers, recruiters, hidden market, Boolean, psychology, weekly rhythm) | `sub-skills/job-search.md` | ~130 | Project Get a Job plan |
| 6 | **Interview process** (prep → TMAY → frameworks → question bank → authority → questions to ask → close/follow-up → red flags) | `sub-skills/interview.md` | 180 + 42 gaps | `playbooks/interview-practice.md` → existing pre-interview app |
| 7 | **Salary and offer negotiation** | `sub-skills/salary-negotiation.md` | ~35 | base-band rule: $250K target, $200K floor |
| 8 | **Career growth on the job** (promotions, first 30 days, toxic boss, pivots) | `sub-skills/career-growth.md` | ~50 | after the offer |

LinkedIn profile section sub-skills: `photo, banner, headline, custom-url, verification, open-to-work, about, experience,
education, licenses-certs, skills, featured, recommendations, contact-privacy, location-preferences, recruiter-settings,
creator-other, discoverability`.

**Job lane (`sub-skills/job-lane/`)** applies areas 1, 3, 4, 5 and 6 to Mike's live pipeline (ApplyPilot, aside-job-*, the three JOB routines):
`apply-standard.md` (packet checks A1-A10, `scripts/packet_lint.mjs`), `outreach.md` (hiring-manager-first templates T1-T4 +
cadence, `scripts/outreach_lint.mjs`), `daily-rhythm.md` (20-10-5 adapted to account safety, mapped onto the routines),
`interview-traject.md` (Lucy process inside Traject prep rooms), `warm-network.md` (people Mike knows at hiring companies, 60-day rule, T5/T6). Wired in through `~/.aside/u/0/projects/rig-job/OPERATING-PLAN.md`
("Lucy job lane" section), which all three JOB routines read every run. Checker selftest: `scripts/selftest.mjs` (22 cases).

## Commands (what `/lucy-skills <ask>` does)

| Mike says | Do this |
|---|---|
| `optimize my linkedin` / `lucy linkedin` | Run `playbooks/optimize-linkedin.md` end to end in the sidepanel browser |
| `audit my linkedin` | Same playbook, stop after Step 3 (the scorecard); make no changes |
| `optimize my <section>` (e.g. headline, about) | Playbook Steps 1-2 plus only that section's loop |
| `interview practice [company/role]` | `playbooks/interview-practice.md` |
| `resume audit <file>` | Score the file against `sub-skills/resume.md`, one row per rule: PASS/FAIL/N-A plus the fix. The resume registry lane rules still apply |
| `cover letter <posting>` | Her 3-sentence structure from `resume.md` §7, drafted only (never sent) |
| `job search week` | Build the week from `job-search.md` §8 and `linkedin-activity.md` 20-10-5, as a list plus Kanban cards on the `job` stream |
| `salary script <stage>` | `salary-negotiation.md` slots filled with Mike's base band |
| `lucy status` | Read `state/ledger.json` and report done / pending / decision-needed per focus area |
| `apply run [n]` | `sub-skills/job-lane/apply-run.md`: source, then qualify (location, pay, fit), tailor (`tailor_resume.py`), `packet_lint`, independent review, layout, verified hiring-manager outreach, preflight, submit, receipt, learn |
| `outreach <company/role>` | Verify the hiring manager, draft T1 per `job-lane/outreach.md`, run `outreach_lint.mjs`, save to `~/.applypilot/outreach-drafts/<date>/`, present for Mike's Send |
| `warm run` / `who do I know at <company>` | `sub-skills/job-lane/warm-network.md`: hiring companies, 1st-degree contacts there, 60-day LinkedIn + Gmail rule, T5/T6 drafts, lint, JEV rewrite, send list |
| `seo check` | `scripts/profile_keyword_gap.py` against 40 live target postings; lists terms absent from headline/About/Experience/Skills. Edits still go through `playbooks/optimize-linkedin.md` approval |
| `send list` | Show today's drafts (verified recipient, exact text, lint verdict, holds). Never sends |
| `packet check <packet.json>` | `packet_lint.mjs` plus the existing `aside-job-operator` gate.mjs preflight |
| `job week` | `job-lane/daily-rhythm.md` for this week, with counts drafted/sent/replied |

## Changelog (what real runs taught; each item has a regression case in `scripts/selftest.mjs` where it can be tested)
- **2026-09-23, warm network lane + recruiter SEO:**
  - New `job-lane/warm-network.md`, `scripts/warm_network_scan.js`, `scripts/profile_keyword_gap.py`; linter templates T5/T6 with W-* rules; selftest 40/40, W-recency proven red when disabled (sha 6a416ddc -> f936e26b -> restored).
  - SEO: 40 live target postings; 25 terms used by 22-68% of them were absent from the whole profile (roadmap 68%, adoption 58%, responsible AI 48%). Batch 3 drafted in `state/profile-batch3-2026-09-23.md`, awaiting Mike.
  - Live run: 18 companies scanned, 43 first-degree contacts, 60-day rule excluded 2 (Amgen and Trace3 talent leads, both messaged Sep 6), 2 held as never-messaged, 2 held UNKNOWN, 5 send-ready.
  - Tool defects recorded in warm-network.md (inbox cursor ignored, getByRole context error, slug resolving to the wrong company).
- **2026-09-22, first 10-role batch:**
  - Location disqualified 6 of 12 roles, so A12 now checks location first.
  - A11 blocks any cover-letter number that isn't on the résumé.
  - The "$500K" ban was narrowed to the actual banned claim; the broad version false-blocked a true line.
  - Julie's `proof_read` misses empty style-based bullets, so `tailor_resume.py` adds its own check.
  - The keyword evidence map now reads the deployment lane's phrasing ("customer-embedded" counts as customer-facing).
  - The reviewer (`mimo-v2.6-pro`) needs a 6000-token budget; an empty answer means retry.
  - A researcher lowered the pay band on its own, so the parent always re-filters.
  - LinkedIn API calls need a live browser tab.
  - Outcome: 1 hiring-manager note sent (Katy Allen, Bounteous); 10 packets built and checked; submissions paused while the browser window was down.
  - Details are in `sub-skills/job-lane/apply-run.md` and `state/ledger.json`.

## Hard rules (these override Lucy)

1. **Truth beats her tactics.** Her "rename your title" and headline-proof advice only applies to claims Mike can defend line
   by line. Figures listed as unsupported or banned in `~/Desktop/SF-Interview-Voice-Practice/brief/01-facts-and-bans.md`
   (for example "100+ AI agents in production") are **never** written into the profile by the agent. They go on the decision list.
   Fix a contested claim on **every surface together** (headline, About, DM template, resume) or not at all.
2. **Three goals compete for one profile:** getting the job, RIG clients, and influencer reach. Lucy optimises only for recruiters.
   Step 1 of the LinkedIn playbook asks which goal owns the profile if `state/ledger.json` has no recorded answer. Never assume.
3. **Profile edits are public.** Show the exact before and after text for every field. Mike approves each batch with one word, and only then is it applied.
   Read the value back after saving. His blanket "approve all" covers reversible text edits in that batch only, and you must name the values in that same turn.
4. **Signed-in guard.** If Mike's own profile shows "Sign in to view full profile", a Follow button, or masked experience,
   you are looking at the logged-out shell. **Stop all profile writes** and ask him to sign in (see `linkedin-site-mechanics`).
5. **Outward sends need owner scope.** Since 2026-09-22, Aside may send LinkedIn notes and DMs (at most 10/day, spaced, no paid InMail) and submit the authorized application batch. Comments, posts and anything beyond that scope stay drafted until Mike says yes.
   Volume follows `linkedin-site-mechanics` safety limits, not her 20/day, which exceeds the measured throttle ladder.
6. **Do not duplicate carriers.** Interview drilling runs in the existing pre-interview app. Creator and client funnel work stays in
   `linkedin-optimizer` / `linkedin-growth-os`. Resumes go through `~/.applypilot/resume-registry.json` lanes.
7. **Before "done":** run the JEV lookup from AGENTS.md for the work kind. If `rig-s1gate` or the kind is missing, say so. Never guess a verdict.
