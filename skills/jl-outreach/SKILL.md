---
name: jl-outreach
description: Draft the connection note, DM and recommendation ask for each contact, then gate every message with SlopMonster and hosted Jev before James sees it. Use for "write the messages", or as step 4 of building a packet.
---

# jl-outreach

Command: `uv run python -m james_launch outreach draft --role <id> --json`. The verb prints the drafted messages as JSON on stdout for review; it writes no files. `messages.md`, `contacts.json` and the gate receipts are written by `run start` (the full graph).

Per person: a connection note (200 characters or fewer), a DM (120 words or fewer, specific to the person's role and the posting), and for peers and people who reported to James a recommendation ask (a LinkedIn recommendation, or a referral to the hiring leader). If James has Sales Navigator (unknown today, `james-preferences.json` `sales_navigator` false), an InMail variant. First person, James's voice, plain words, no flattery, no buzzwords, no em dashes.

Gates, in order, per message: SlopMonster `python3 skills/slopmonster/tools/deslop.py --text "<message>"` must print 5 of 5 (rewrite up to 3 times); hosted Jev `rig-s1gate check outreach.first` for notes, `outreach.intro` for DMs, `outreach.grounded` for asks, each with subject `<role-id>:<kind>:<person-slug>:<sha12>`; exit 0 PASS, 1 FAIL, 2 HOLD. Record decision_id, verdict and exit code. Known calibration fact (2026-11-30): the note rubric escalates most 200-character LinkedIn connection notes for "sender identity or opt-out missing", a cold-email rule; those notes are HOLD for James's own review, never self-approved.

Done test: every message has a SlopMonster result and a Jev decision id; the packet shows PASS or HOLD per message. Nothing is ever sent by this skill.
