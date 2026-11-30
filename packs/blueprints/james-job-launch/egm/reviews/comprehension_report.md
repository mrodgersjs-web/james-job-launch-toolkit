# Comprehension test: james-job-launch design_draft.md

Reviewer: EGM goldfish `comprehension`, fresh context, model pin aside-litellm/github_copilot/gpt-6.1-sol (Stage 6). The reviewer read only the design document (no brief, no doctrine). Reviewer was read-only; the parent saved this file verbatim from the reviewer's returned report. Date: 2026-11-30.

Result: SELF_CONTAINED = no, with 0 Blocker and 18 Major findings.

## Paraphrase of the feature (FeatureRange)

The proposed system is a private, locally operated job-search package for James Loehr. His Aside agent collects job and contact research, then a command-line pipeline scores opportunities, selects suitable roles, maps their requirements to James's evidence, creates tailored resumes, and drafts outreach. James performs all applications and social actions himself. The initial delivery is 20 scored roles and 10 application packets, with an ongoing target of two interviews each week.

The package separates browser work, pipeline execution, and scheduling between Aside skills, LangGraph, and Windmill. Confirmed facts support the clean resume; hypothetical or unconfirmed material stays visibly bracketed in a review version. Text checks, visual checks, and simulated hiring-panel results produce saved evidence. Missing checks prevent a passing verdict, and the panel's percentage is explicitly not a real hiring probability.

The existing situation, as described here, is that James uses a generic resume and applies with little relationship-building. Mike already has related methods and automation, but those contain Mike-specific identities and policies. This proposal creates a separate James-specific package while reusing selected methods, content, and verification tools.

## Paraphrase of the implementation plan (DetailedRange)

Build a Python repository with installers, a single command-line entry point, configuration, agent instructions, tests, and an evidence log. Implement the job-processing graph through modules for state, node execution, scoring, resume generation, model access, external checks, and panel evaluation. Add Windmill flows and worker scripts that invoke the same command-line tool.

Create a front-door Aside skill, a daily routine, and step-specific skills. Copy the Lucy corpus without personal state and vendor the SlopMonster checker. Populate a fact base, scoring questionnaire, researched roles, and researched contacts, then use the pipeline to create the shortlist, selected roles, individual application packets, and a summary pack. Store immutable resume templates and blueprint records alongside the implementation.

## Findings

1. Major | Lines 31, 130, 172, 198, 277: The James lane rules depend on external documents. The banned phrases, numerical daily LinkedIn caps, and the identity-guard procedure and stop conditions cannot be determined from the document alone. Fix: include a compact rule table with prohibited language, cap values and counting scope, identity checks, and required behavior when a check fails.

2. Major | Lines 46, 112, 118: James's targeting boundaries are not stated. The core lane and James's hard floors are undefined; the referenced question file is unnamed. Fix: summarize the current core lane and hard exclusions, identify unresolved preferences, and state how unresolved preferences affect selection.

3. Major | Lines 105, 110-112, 317-319: The fixed questionnaire is not actually supplied. The eight groups of five criteria are promised but most groups name fewer than five items; weights and anchors cannot be recovered. Fix: include the complete questionnaire or an inline appendix identifying all 40 questions, weights, and anchor meanings.

4. Major | Lines 16, 26-28, 67, 112, 330: Fixed delivery counts are not reconciled with selection gates. The document always describes 20 shortlisted roles and 10 selected packets. Fix: state whether it researches further, returns a smaller pack with an explicit shortfall, or holds the run; confirm thresholds are not relaxed silently.

5. Major | Lines 22, 28, 118, 155, 163, 272-273: The panel verdict depends on an external definition. The five personas, what they assess, how outputs become the composite, how Jev affects the verdict, and the relationship between four panel rounds and three resume iterations are unstated; whether `LOCAL_PANEL` can satisfy the verification goal is unclear. Fix: define the panel roles, assessment inputs and outputs, aggregation, stopping rules, and fallback verdict policy inline.

6. Major | Lines 27-28, 126, 174, 260-261: Gate names stand in for acceptance rules. The five SlopMonster dimensions, the Jev acceptance thresholds, and the median-of-3 requirement are not explained; recommendation asks and pack briefs have no assigned text rubric; the visual check lacks an acceptance meaning. Fix: add a gate matrix naming each artifact, its checker, what passing means, and its failure status.

7. Major | Lines 40, 53-55, 122, 162, 214, 228, 313: External-service prerequisites are not explained. Only SlopMonster is explicitly local; how James obtains the Jev executables, hosted access, MiroFish backend, or compatible model service is unstated; a Zep key appears only in an alternative. Fix: list required and optional external services, who supplies access, where each runs, and what installation can successfully do without them.

8. Major | Lines 104, 173, 268, 308-309, 321-323, 345-347: Referenced source material carries unstated content (v21 resume, project file, panel harness, Lucy corpus). Fix: summarize the necessary candidate evidence and Lucy behaviors, identify source artifacts unambiguously, and describe the panel seed within this document.

9. Major | Lines 130, 143, 351-353: Named estate conventions are not defined (the 2026-11-12 LIV pack contract; RIG workflow doctrine; the-architect). Fix: state the required routine clauses and artifact obligations inline.

10. Major | Lines 61, 106, 118, 150, 179, 325-335: Research handoffs and current scope conflict. Fix: separate initial manual research from the daily workflow; for each, name the producer, output file, minimum evidence, and whether people-file writing is included now.

11. Major | Lines 67, 118, 126, 338-343: Holding a role may prevent writing the evidence that explains the hold, because `pack` is downstream of the gates. Fix: explain how unsuccessful roles still reach a reporting path, which artifacts they receive, and how item statuses determine the role and run statuses.

12. Major | Lines 30, 36, 61, 73, 107, 118: Ledger-dependent outputs lack a complete input story (how James records applications, responses, minutes, interviews, the original sent date for day-6 follow-ups; what counts as a touch; the response-rate population). Fix: describe the human reporting workflow and the meaning of each tracked event and KPI.

13. Major | Lines 60-61, 122, 130: The two schedulers' daily responsibilities are ambiguous. Fix: choose the default scheduler arrangement, explain the capture-to-processing handoff, and state exactly who registers each schedule after confirmation.

14. Major | Lines 61, 72, 86, 122, 223-224: The public CLI has incompatible descriptions (`<noun> <verb>` versus `run --stage all`, `doctor --json`). Fix: declare one command grammar and show the actual commands; remove or define the "BAMA-style" label.

15. Major | Lines 29, 44, 53-55, 164, 228-232: The installation contract is inconsistent (linked versus copied; Windmill prerequisite omitted; tag pin versus clones-or-pulls; how the installer is invoked before the repository is cloned). Fix: give one bootstrap sequence, one skill-installation policy, one version-selection policy, and separate mandatory prerequisites from optional Windmill setup.

16. Major | Lines 137, 162, 236, 277: The no-compensation rule has conflicting scope (no figure in any file, yet the design's rejected alternative contains one; lint covers only `packs/`; tests contain banned phrases as fixtures). Fix: distinguish rules for outward artifacts from repository-wide privacy rules, and identify documentation, research, and test-fixture exceptions.

17. Major | Lines 164, 337-343: Pack identity and rollback are unclear (same-day runs share a date path; deleting a folder leaves ledger rows). Fix: define how multiple same-day runs are identified and how a withdrawn run is represented in the ledger.

18. Major | Lines 16, 28, 47, 126, 202, 236, 277: "Build done" has several meanings (every task has an evidence row; verifier exit zero; first pack requires real receipts while tests stub gates; Windmill import deferred). Fix: separate software-build completion, live first-pack acceptance, and post-install validation, and state the evidence needed for each.

19. Nit | Lines 90-91, 248, 303-305: Node and skill counts do not match (13 nodes listed, 12 promised; ten step skills "one per node"; apply is not a node). Fix: correct the node count and explain which nodes share a skill or are internal-only, and what the apply skill does without submitting.

20. Nit | Lines 186, 206, 210, 260, 283: Some references rely on unspecified sessions or locations. Fix: replace session-relative references with recorded versions or an explicit future verification step, cite the schema source, and locate receipts inside a named permitted folder.

21. Nit | Lines 118, 334-335: Contact coverage and verification status are ambiguous (three roles means three people or three categories; whether `linkedin_verified: false` contacts may appear; dedupe semantics). Fix: state the minimum people and category coverage, explain unverified-contact handling, and distinguish record dedupe from contact exclusion.

22. Nit | Lines 118, 264-265: Repeatable scoring is asserted without explaining its meaning. Fix: state whether scores are reused from recorded evidence or may vary on a new judgment.
