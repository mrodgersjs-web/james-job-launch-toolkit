---
name: jl-mirofish
description: Verify one role with the simulated five-seat hiring panel (MiroFish) plus hosted Jev median-of-3 on the CLEAN resume; iterate the resume up to three times toward the composite target (a simulated panel score, never a real-world hiring probability); report PASS, HOLD or DEFERRED with receipts. Use for "verify <role>", "is this resume going to get an interview".
---

# jl-mirofish

Command: `uv run python -m james_launch verify panel --role <id> --json` (modes: auto, mirofish, local_panel, none). Needs `MIROFISH_URL` (on James's machine run `uv run python -m james_launch tunnel start` first); without a reachable MiroFish the panel runs locally and the verdict is DEFERRED_MIROFISH, advisory only.

Five fictional seats: ATS and recruiter operations; executive recruiter for multi-unit operations; hiring executive (VP or COO of operations); skeptical COO; candidate advocate. Each returns a verdict and a 0 to 100 score with the exact resume lines it cites and the truthful fix it asks for.

Pass rule: composite (mean seat score) 95 or more AND advance_rate_pct (100 x ADVANCE seats / 5) 95 or more AND hosted Jev medians for resume.screen and resume.recruiter 0.90 or more. Up to three resume iterations; after the third, below the rule is HOLD with the blockers listed. Blockers become the next red example lines in REVIEW-RED.

The number is a simulated hiring-panel composite, never a real-world hiring probability. Every text that shows it says so.
