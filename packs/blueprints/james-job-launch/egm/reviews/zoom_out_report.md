# Zoom-out review: james-job-launch design_draft.md

Reviewer: EGM goldfish `zoom_out`, fresh context, model pin claude-pool/anthropic/claude-opus-5-5 (Stage 5, initial zoom out). Reviewer was read-only; the parent saved this file verbatim from the reviewer's returned report. Date: 2026-11-30.

## Summary
The draft is clear about why it exists, and it is honest about the 95% figure and the no-submission rule. It does not hold together at the level of the whole system. The checks it relies on (hosted Jev at rig-s1gate, jev-image, MiroFish) live on Mike's machines. James's Windows install has no stated way to reach them, so every role he runs would end in HOLD. There are three orchestration layers (Aside routine, LangGraph, Windmill on Docker) for a linear daily job run by one person. The draft also quietly departs from the brief in four places: a fifth top-level folder, a lower scoring bar, LinkedIn scraping dropped, and an MIT license on vendored corpora. None of this is shown as a deviation for Mike to approve.

## Findings

1. Blocker | Verification chain (L124-126), Non-Goals (L39-40), CUJ 1 (L51-55). The required gates are rig-s1gate, jev-image and the MiroFish HTTP backend. They sit at `~/.rig/bin` on Mike's Mac and the RIG fleet "behind the LAN". On James's Windows machine nothing installs or reaches them, and `.env.example` leaves them blank. Because "the graph never writes PASS on its own", a James-run pack would be all HOLD or DEFERRED. Goals 3 and 4 then fail on the target machine. Fix: state how James reaches each gate (hosted endpoint plus auth, a vendored binary, or a fleet VPN). Add a CUJ 1 doctor check for each gate. If none is reachable, state openly that James-run packs are unverified drafts.

2. Major | Overview L14, Implementation Plan L186. Brief ask 8 says "4 folder structure". The draft adds `blueprints/` as a fifth top-level folder without flagging it. Fix: move `blueprints/` under an existing folder (for example `packs/blueprints/` or a docs path inside `bin/`), or list the deviation as an Open Question for Mike.

3. Major | 40-criterion section (L112) vs brief ask 7. Mike asked for scores of 9 or 10 on all criteria. The draft selects at composite >= 8.0 with a floor of 6, and caps any criterion without evidence at 8. That is a lower bar the brief did not approve. Fix: either set a 9+ target and report the gap per criterion, or record the 8.0 bar as a decision Mike accepts.

4. Major | Brief ask 6 ("scrape others linkedin ... reverse engineer") and ask 4 ("send in sales"). The draft drops scraping of incumbents' LinkedIn profiles (implied by the identity guard) and never mentions Sales Navigator. Neither is a stated Non-Goal. Fix: add explicit Non-Goal or Open Question lines with the reason. For the ideal-candidate model, name a substitute that uses public sources only.

5. Major | Data flow, CUJ 2 (L61) vs `discover` node (L118). CUJ 2 says the routine "captures new leads from employer boards". `discover` only reads `packs/jobs/research/*.jsonl`, and the first slices are built by hand in this build (L325). No component writes new research rows each day, so the daily routine has no fresh input. Fix: name the producer of research rows on James's machine (a skill step with an output schema) or drop the daily claim.

6. Major | Over-orchestration (Technical Plan L77-122, Alternative B). Aside routine, LangGraph StateGraph and Windmill-on-Docker are layered on a single-user linear pipeline. Docker on James's Windows machine is unverified, and the build Mac has no Docker. The draft also has to coordinate the two schedulers ("never both run the LinkedIn step"). Fix: keep Windmill as flow files that can be imported, as Mike asked. Make the Aside routine the only active scheduler by default and leave Windmill scheduling off until import is tested. Say this plainly.

7. Major | LICENSE (L216-218). An MIT license on a private repository that vendors the Lucy corpus and SlopMonster is a licensing decision the brief never raised. MIT does not keep third-party notices "clean"; it may misstate the rights. Fix: no top-level license (private, all rights reserved), and keep each vendored folder's own LICENSE.

8. Major | Privacy, `packs/deliverables` and `people.jsonl` committed (L333-341). Named third parties, their roles and the draft messages to them go into git history, permanently. The brief did not decide this. Fix: gitignore `deliverables/` and `people.jsonl`, or say clearly that they are committed and why.

9. Major | Unscorable criteria (L112). Many criteria (union exposure, competition signals, employer hiring velocity, matrix) cannot be read from a posting or the fact base. Without a rule for missing data, composites are noise. Fix: define N/A handling (drop from the weighted mean or set a default) and a minimum number of criteria that must be scored.

10. Nit | Goal 4 (L29) says skills are "linked". CUJ 1 and install.ps1 (L55, L228) say "copied". Copies go stale after `git pull`. Pick one; use a junction or symlink, or have the installer re-copy on update.

11. Nit | Assumes Aside account `u1` on James's machine (L53, L228), which is unverified. Detect `~/.aside/u/*` the way install.sh does.

12. Nit | Altitude. Technical Plan L116 lists TypedDict field names and L86 lists exit codes. These belong in the Implementation Plan.

13. Nit | Claims with no verification path. "Versions verified against the live registry in this session" (L206): name where the evidence is recorded (EVIDENCE.md row). The 70/30 "minute split" (L30, L73) depends on minutes James self-reports, which nothing captures. Add a ledger field, or drop it.

14. Nit | YAGNI. `card.svg` plus a Jev Image check per pack (L118, L126, L338) adds a gate and a failure point for no user need in the brief. Drop it for v1.

15. Nit | Future Improvements L179 (people capture from a James session) duplicates what CUJ 2 and L333 already claim the skill does. Reconcile the two.

## Counter-arguments
- Strongest objection to the whole approach: James needs 10 good applications and 30 outreach messages this week, not a software package. A one-time, agent-run pack (already built in this session), plus a short Aside routine skill that repeats the same method, gets most of the value. It avoids LangGraph, Windmill, Docker and a Windows installer that no one has tested. The heavy stack serves Mike's named tools more than James's outcome.
- Rejecting /jobsearchos completely (Alternative A) throws away tested scoring and harness code. Vendoring its scorer and the MiroFish loop modules, with no identity rules attached, would cut new code a lot.
- Calling the 95% figure a "simulated panel composite" is the honest choice. But Mike asked for real interview likelihood. The design should say outright that the stated goal cannot be measured, and that the real metric is the interviews-per-week ledger.

## Verdict
NO-GO. Fix the Blocker (gate reachability on James's machine) and Majors 2 to 5 (brief deviations and the missing daily input). After that it is GO WITH FIXES.
