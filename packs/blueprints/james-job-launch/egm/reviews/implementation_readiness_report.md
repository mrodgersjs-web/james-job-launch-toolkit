# Implementation readiness review: james-job-launch design_draft.md (DetailedRange)

Reviewer: EGM goldfish `implementation_readiness`, fresh context, model pin chatgpt-pool/openai-codex/gpt-6.1-terra (Stage 9). Reviewer was read-only; the parent saved this file verbatim from the reviewer's returned report. Date: 2026-11-30.

## Summary

The plan is not ready to implement. It names many files but leaves core behavior and interfaces to the builder. The most consequential gaps are the MiroFish protocol, data contracts, gate behavior, scoring rules, and Windows installation path.

## Findings

- Blocker, items 17 and 20, lines 259-273: MiroFish HTTP mode says only "seed shaped like the existing harness." Specify the harness reference, endpoints and methods, authentication, request and response schemas, polling states and intervals, timeout, retries, composite calculation, and fallback conditions. Define whether a local-panel result can satisfy the 95% gate.
- Blocker, items 14 and 15, lines 247-253: The twelve nodes and conditional edges are named but not implementable from their descriptions. Specify each node's inputs, outputs, transformations, failure handling, and per-role continuation semantics, including how held roles still produce a visible packet.
- Blocker, items 18 and 30, lines 263-265: The scorer and 40-criterion instrument lack the actual questions, weights, anchors, deterministic rules, LLM assignments, and tie-breaking. Define those values and the model settings or other mechanism needed to support the claim that repeated scoring is consistent.
- Blocker, items 13 and 32-34, lines 243-245 and 325-335: Research, people, shortlist, selected-role, and state schemas are unspecified. The architecture's `research/*.jsonl` role input also matches `people.jsonl`. Define required fields, types and validation, and explicitly separate the role and people inputs.
- Blocker, items 17 and 35, lines 259-261 and 337-339: Receipt dictionaries and their `receipts/` location are undefined, while the per-role file list names `slopmonster.json` and `verdict.json` but no receipt directory. Define one canonical receipt schema, paths, artifact hashes, statuses, and the verdict's references to all required receipts.
- Major, item 17, lines 259-261: Missing binaries or failed calls return `DEFERRED`, but the plan does not define failed-quality thresholds, malformed receipts, retry exhaustion, or how `FAIL`, `HOLD`, and `DEFERRED` affect each artifact and exit code. Specify the outcome and downstream behavior for each gate.
- Major, item 8, lines 222-224: The CLI is described as `<noun> <verb> --json`, yet the referenced workflow uses commands such as `run --stage all` and `kpi --week current`. Publish the complete command grammar, arguments, JSON response envelopes, and exit-code mapping, then use it consistently in the skills and flows.
- Major, item 9, lines 226-228: The Windows installer cannot be implemented reliably from "clones or pulls" and `uv sync` alone. Specify how a fresh user obtains and invokes the script, private Git authentication, clone URL and pinned tag, working directory, `uv run` or executable resolution, update behavior, error propagation, and Windows verification commands.
- Major, items 11 and 21-24, lines 234-236 and 275-291: The done-test references a Windmill schema check without naming its tool, schema version, or command. The plan also lacks concrete Windows installer, HTTP polling, gate-failure, ledger, and insufficient-role tests. Provide executable checks and assertions, including a real Windmill import test or an explicitly non-passing deferred state.
- Major, items 19 and 31, lines 267-269 and 321-323: Resume generation does not specify fact schema, selection and ordering rules, treatment of unsupported requirements, template editing, or how CLEAN is verified against confirmed facts. Specify those algorithms and tests for fabricated facts and unconfirmed items.
- Major, items 22-24 and 26, lines 281-301: Flow contents, schedules, worker configuration, paths, image version, and coordination with the Aside routine are not specified. Define the exact steps and concurrency policy so scheduled runs do not duplicate work.
- Major, items 28-29 and 38, lines 307-313 and 351-353: Directory-level copies and wildcards do not form the exact file allowlist required by the standard. Enumerate the vendored files, fixed script names, and review outputs, and identify any required license notices.
- Major, entire detailed plan, lines 184-353: The file list has no incremental phases or phase-specific buildable checkpoints. Partition the work into ordered phases with dependencies, exact verification commands, expected outcomes, and failure handling.
- Major, items 32-36, lines 325-343: The plan assumes 20 live qualifying roles and 10 complete packets without defining what happens when research, contact coverage, or verification produces fewer. Define the minimum evidence and the explicit incomplete or hold outcome rather than silently filling the quota.

## Verdict

NOT READY
