---
name: jl-followup
description: Day-6 follow-up drafts for touches with no reply, plus reply detection from the ledger. Use for "follow up", "who has not replied", or the daily followup stage.
---

# jl-followup

Command: `uv run python -m james_launch run start --stage followup --json`.

Reads `packs/ledger/touches.jsonl` and `packs/ledger/replies.jsonl`. A touch is due for a bump 6 business days after its `sent_at` when no reply row answers it. For each due touch, draft one short bump (two or three sentences, a reason to reply, no pressure), gate it with SlopMonster 5 of 5 and hosted Jev `followup.note`, and add it to the day's messages with its receipt. One bump per touch; a second silence closes the thread.

Read back to James: how many touches are due, the drafts, and which threads closed. Never send from here.
