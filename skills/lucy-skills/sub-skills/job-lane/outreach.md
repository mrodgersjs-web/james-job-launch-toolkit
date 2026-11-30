---
name: lucy-job-outreach
description: Lucy Gilmour's direct-approach outreach (hiring manager first, recruiters second, referrals from warm contacts) turned into message templates, a cadence and a linter (scripts/outreach_lint.mjs). Drafts only. Under the first-five pilot, Mike clicks Send.
parent: lucy-skills
---

# Outreach: go to the hiring manager

## Who to message, in order
1. **The would-be boss.** Director, head or team lead; the founder or CEO at a small company. She says the "Meet the hiring team" widget is usually talent acquisition. Find the boss through the company's People tab by searching the likely boss title (y3IKiVsXJUA, wnS0I51Yfmc).
2. **Warm contacts at the company**, for a referral. Only ask people you already have rapport with (gz8x_x9a4yo).
3. **One niche agency recruiter** at Mike's level, as a side channel. Never the main strategy (re5K_jNA2PM, L09LdYSEU6M).
- **Verify before drafting:** the person exists, holds that title at that company, and is active. She ranks contacts who post and comment above dormant ones (wnS0I51Yfmc).
- Record `verified:true` and the profile URL. `hiring-manager-contacts.json` entries marked `named_not_verified` are not draftable yet.

## Evidence that you have the right person (strongest first; learned 2026-09-22)
1. **The posting names the hiring manager.** Example: Databricks names Christian Nimsch.
2. **A public source ties the person to the function.** Examples: a press release appointing a CINO or CTO; the company site listing them as head of the practice (Bounteous events page, Katy Allen).
3. **A People-tab search shows the likely boss title**, confirmed on their LinkedIn with name, title and company.
4. **The name came from Luca or another third party.** Treat it as unverified until step 3; 2 of Luca's 4 names on 2026-09-22 did not hold up.

- JEV `jobhunt.hm` (h1_right_person) scores this evidence, not the wording. When it's low, add Lucy's redirect line ("or is there someone on your team I should speak with instead?") and send anyway only if steps 1-3 hold.
- `linkedin.searchPeople` and `linkedin.sendInvitation` need a live browser tab. When the task window closes they fail with "Tab ... is no longer available". Queue the drafts and resume once the window is back.

## Message templates (structure only; write every message fresh in Mike's voice)
**T1 Live-role note to the hiring manager**, when a posting exists. Max 5 sentences, or 300 characters as a connection note.
- S1: you're hiring for [exact role title]. Reference the role, **not** "I applied". She says mentioning the online application gets you routed back to talent acquisition (L09LdYSEU6M).
- S2: two or three of their requirements matched with real numbers from Mike's verified facts.
- S3: one outcome from a similar environment.
- S4: one light question, such as whether they're open to a short conversation.

**T2 Problem-led**, when there is no posting or the company is in the company-first queue.
- S1: a named recent company event, or a common challenge in their space.
- S2: what Mike did about that exact challenge, with one number.
- S3: one question (qw0gcxGZ17s, nl53wqimasw).

**T3 Warm referral ask**, to a contact with existing rapport.
- One sentence of catch-up, then the role and requisition link.
- Say why Mike fits in one line, then ask exactly one thing: a referral or a word with the hiring manager (gz8x_x9a4yo).

**T5 Warm contact, live role** and **T6 Warm contact, company-first**: people Mike already knows at a hiring company,
only if not contacted in 60 days on LinkedIn or Gmail. Full rules, scanner and runbook: `warm-network.md`.
Linter rules W-recency, W-connected (BLOCK) and W-company, W-roletypes, W-samecompany (WARN).

**T4 Nudge**, once, 5 or more business days after the first touch.
- Two sentences: add one new, useful thing (a relevant idea or result), then repeat the ask lightly.
- No "just checking in" (wwtx_Vp-uuU). After the nudge: stop, and go around them to another person at the company.

## Hard rules (Mike's measured rules win where they differ from Lucy)
- **One ask, one nudge, then go around.** On 2026-09-18, two contacts were asked twice, and the repeat read as broadcast. Lucy's advice here varies ("once", "persist", "two then move on"); your rule is the strictest version.
- **No resume on the first touch.** She says to attach a tailored resume when emailing. Your warm-intro doctrine says not to, because it turns the contact into a courier. It can go in the second message if they ask.
- **Name the role and requisition link, plus one specific true fact about the company now** (your warm-intro mechanics).
- **No banned claims:** 100+ agents, IntOps, $35M, $500K.
- **No AI tells.** She says don't send raw AI text (zedl8KXBRiY), and Luca reported that AI-written emails confuse him. Every draft passes the linter and then Mike's read.
- **Send authority (updated 2026-09-22):** Mike authorized Aside to send LinkedIn notes and DMs, at most 10 a day, spaced, with no paid InMail (see OPERATING-PLAN "Owner authorization 2026-09-22"). Before that date, the first-five pilot applied: Aside drafted and Mike sent. Log `*_message` and `*_status=DRAFTED` in the `applications.sqlite3` warm/hm/recruiter columns. Record `*_sent_at` only after the send is observed.
- **LinkedIn safety beats her volume.** See `daily-rhythm.md`. Messages to people you are not connected with can redirect to Sales Navigator and spend an InMail credit, which is a paid action that needs Mike's yes (`linkedin-site-mechanics`).

## Linter
`/Users/rig128gb/.aside/runtime/node/bin/node scripts/outreach_lint.mjs <draft.json>`

Input fields:
- `channel`: `linkedin_note` | `linkedin_dm` | `email`
- `touch`: 1 or 2
- `recipient`: `{name, title, company, verified, profileUrl}`
- `role`: `{title, reqUrl}`
- `body`
- `attachResume`
- `daysSincePrevious`

Exit codes: `0` CLEAR, `1` WARN, `2` BLOCK. Every finding names its rule id. CLEAR means the structure is fine. It is not approval to send.
