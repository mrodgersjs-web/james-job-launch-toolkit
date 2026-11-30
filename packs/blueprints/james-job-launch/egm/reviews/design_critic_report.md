# Design Critic Review: james-job-launch (Feature Spec, Lines 1-183)

Reviewer: EGM goldfish `design_critic`, fresh context, model pin aside-litellm/github_copilot/gemini-4-neon (Stage 7). Reviewer was read-only; the parent saved this file from the reviewer's returned report. Date: 2026-11-30.

## Summary

The feature specification in design_draft.md (lines 1-183) is NO-GO for implementation in its current form. While the high-level three-layer architecture (Aside skill, CLI, LangGraph spine, Windmill clock) is coherent, the spec fails the Feature Specification Standard on multiple structural requirements: it has no Risks & Mitigations section, its Alternatives section leans on author fiat rather than technical trade-offs, and its core verification and fact-safety mechanisms are underspecified to the point that unconfirmed facts can leak into CLEAN.docx and verification gates can pass vacuously. Most critically, the 40-criterion questionnaire as specified has broken math, an overly brittle hard floor, and weight/evidence rules that will misrank strong roles for James.

## Findings

1. Blocker | Lines 104, 118 | Resume CLEAN fact gate has no mechanical enforcement preventing unconfirmed or invented facts from entering CLEAN.docx. Fix: a deterministic fact_audit gate (every quantitative claim, date, title, employer, system and certification in CLEAN traces to a confirmed fact id; any bracket fails; any numeric token outside the registry fails with HOLD).
2. Blocker | Lines 112, 118 | The 40-criterion questionnaire is structurally incapable of ranking roles the way James needs: arithmetic mismatches (34 items listed for 40), no knockout separation, a "no criterion below 6" cutoff that eliminates valid roles on single peripheral criteria, and a 9/10 evidence rule that penalizes concise postings.
3. Blocker | Lines 28, 38, 118, 126 | Verification gates can pass vacuously: no explicit pass threshold or stop-on-miss rule for the 95% composite, no rule blocking a 95% claim from LOCAL_PANEL, and omitted rig-s1gate and Jev Image pass thresholds.
4. Blocker | Lines 126, 130, 162 | Missing mandatory Risks & Mitigations section and unaddressed failure modes (Jev/MiroFish unavailability on James's machine, LinkedIn session drift, Windmill/Aside schedule race).
5. Blocker | Lines 132-156 | Alternatives Considered dismisses options by author authority without weighing concrete trade-offs.
6. Major | Lines 31, 61, 130, 162 | Lane-rule enforcement omits the exact caps (10/15/5), the james-os ban, "never deny being let go", the exit frame, the 20+/25+ years ban, and the identity-guard halt behavior.
7. Major | Lines 26-31 | Goals are not fully measurable (no Jev thresholds, no definition of live and verified, no install bound, no Flash check on the Aside session).
8. Major | Lines 51-73 | CUJs have unobservable Then clauses and a bootstrap contradiction (installer inside a repo that is not yet cloned).
9. Major | Lines 36, 61, 118, 130 | Outward-action boundary gap between "James never asks permission" and the drafts-only non-goal; no read-only guardrail on capture steps.
10. Major | Lines 12, 28, 38, 118 | The 95% claim is not forced to carry the simulated-panel label in generated artifacts; no lint enforces it.
11. Nit | Lines 29, 55 | "linked" versus "copied" skills.
12. Nit | Line 112 | Group item counts do not sum to 40.

## Counter-arguments

1. Equal-granularity dilution hides dealbreakers and crown jewels: spreading a score across 40 criteria including unobservable items dilutes the factors that decide an interview for a Managing Director (P&L scale, multi-site/airport/fleet complexity, margin record, reporting-level alignment).
2. The "no criterion below 6" rule is a statistical trap across 40 criteria.
3. The 9/10 evidence rule biases toward verbose job descriptions.
4. Recommendation: keep the 40-point diagnostic for jd-map.md, but rank from a tiered model: hard knockouts, 8-10 high-signal core fit dimensions, and separate non-disqualifying actionability signals that inform outreach strategy rather than veto strong roles.

## Verdict

NO-GO. Resolve Blockers 1 through 5 and Majors 6 through 10 before implementation.
