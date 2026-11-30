---
name: jl-score40
description: Score research roles on the 40-criterion questionnaire (0 to 10 each, evidence required for 9 and 10, gap-to-9 for the rest), rank them into tiers A, B, C and select up to 10. Use for "score these", "rank the roles", "which jobs should I apply to".
---

# jl-score40

Command: `uv run python -m james_launch score file --in packs/jobs/research --json` (writes `packs/jobs/shortlist.jsonl` and `packs/jobs/selected.json`). The instrument is `packs/rubric/criteria-40.json`; the scorer is deterministic for the rule criteria and a temperature-0 judge for the rest.

What to read back to James: the selected roles in rank order with fit composite, tier and status; then, for each role below 9 on any criterion, the figure or fact that would raise it to 9 (that list is the work). Never call the composite a probability.

Rules: a 9 or 10 needs a fact id, a posting quote or a research record; otherwise the score is capped at 8. N/A criteria drop out of the mean; 30 scored criteria or the row is tier C. Tiers: A is fit 9.0 or more with no fit criterion below 7 and 12 or more criteria at 9 or 10; B is fit 8.0 or more with nothing below 6; C only fills a shortfall and is flagged. Actionability (location, market demand, referral path) informs outreach and never vetoes a role. Fewer than 10 in A or B is a stated shortfall, never filled silently.
