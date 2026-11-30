---
name: lucy-job-warm-network
description: Mike's daily "people I know at companies that are hiring" lane. Finds where in-band roles and hiring signals are, finds his 1st-degree connections there, drops anyone he talked to in the last 60 days (LinkedIn + Gmail), ranks the rest, drafts a T5/T6 evergreen note ("I'd like to join X, these are the roles I want, let me know if something opens"), lints and JEV-scores it, and queues it for send. Built and run live 2026-09-23. Use for "warm run", "who do I know at", "reach out to people I know", or the daily job outreach.
parent: lucy-skills
---

# Warm network lane (daily)

**Why this lane exists.** Lucy: roughly 30-40% of jobs fill by referral vs about 2% through online applications, and about
80% are never advertised (all Lucy's claims, TrCmyZhHbmI, Z3_ZsXwIBjc). The application lane (`apply-run.md`) and the cold
hiring-manager lane (`outreach.md` T1/T2) already exist. This lane covers the third door: people who already know Mike,
at companies that are hiring for his kind of role, asked for something tiny.

**Mike's instruction (2026-09-23), verbatim intent:** find where the jobs and hiring people are, reach out to people I know
there *as long as I haven't talked to them in the last two months*, say I'm interested in joining the company, name the
roles I'm looking for, ask them to let me know if anything materializes, so they push my profile toward someone there.

## The funnel, in order (each step has a stop rule)

| # | Step | Tool | Stop / guard |
|---|---|---|---|
| 1 | **Demand list** (companies, max 15/day) | see "Demand sources" | Only companies with an in-band role or a named hiring signal. Never pad with weak fits. |
| 2 | **Company id** | `warmCompanyId(slug, displayName)` | Name-token match is mandatory: `oracle-health` resolved to "Future Cardia" on 2026-09-23. A miss returns null; never guess. Parents with subsidiaries need each id (UHG + Optum, Cigna + Evernorth). |
| 3 | **1st-degree at that company** | `warmFirstDegree(tab, id)` | One search page per company, 3-7s jitter, ~15 companies max per run. Control first: Salesforce id `3185` must return 7 (2026-09-23). A zero on a company where the control passed is real; a zero on the control is an extractor bug. |
| 4 | **Rank** | `warmScore(p, {liveRole, formerEmployer})` | Deterministic. Talent/recruiting and senior-in-function score highest; support roles are demoted. Former employer (Advocate, Oracle) comes from the company, never a headline word. |
| 5 | **60-day rule, LinkedIn** | `warmRecency(tab, name)` | `NO_THREAD` requires LinkedIn's own "We didn't find anything" text. `UNKNOWN` is never eligible. Control: a name messaged this week must return `THREAD`. |
| 6 | **60-day rule, Gmail** | `warmGmail(name)` on uid 0,1,2 | `from:"Name" OR to:"Name" newer_than:60d`. A bare-name query matches LinkedIn notification mail and over-excludes. Control: `from:"Luca" newer_than:30d` must hit. Never search uid 3 (not Mike). |
| 7 | **Known-contact bar** | thread history | A connection with **no message thread ever** is not "someone Mike knows". Status `HOLD_COMMENT_FIRST`: one real comment on their post first (Lucy 20-10-5, `linkedin-activity.md`), DM after they engage. |
| 8 | **Draft** T5 / T6 | this file, "Templates" | Written fresh per person in Mike's voice (`memory/users/mike-rodgers-voice.md`). |
| 9 | **Lint** | `scripts/outreach_lint.mjs` | Must be CLEAR. W-recency and W-connected BLOCK; W-samecompany warns above 2 people at one company per day. |
| 10 | **JEV** | `rig-s1gate check jobhunt.warm --file <txt> --subject jobhunt.warm --json` | Advisory (uncalibrated): use it to **rewrite**, not to block. Rewrite until i2 (truthful basis) and i4 (ask size) stop being the named reasons, or the contact is demoted. A PASS is still not send permission. |
| 11 | **Send list → send** | Mike approves; see "Send authority" | Max 10 DMs/day total across all lanes, 3-10 min apart, no InMail. |
| 12 | **Log + follow-up** | `~/.applypilot/warm-network-log.jsonl` | One ask, one nudge after 5+ business days with something new, then go around them. |

## Demand sources (where the jobs and the hiring people are)

1. **Live in-band roles.** Today's `~/.applypilot/imports/<date>/WAVE-supply.json` plus the QUEUED/IN_PROGRESS rows in
   `applications.sqlite3`. Pay and location filters from `OPERATING-PLAN.md` still apply ($250K base target, $200K floor).
   2026-09-23 reality check: the feed had 134 rows and only ~3 in-band fits (Workday Global Director Digital Value
   Management $209-313K, doctronic Director of Implementation $225-250K, Salesforce). The queued 10-role batch carried the day.
2. **Company-first list.** `~/.applypilot/target-companies.json` tier 1-2 (former employers Advocate Health and Oracle Health,
   Salesforce, Included Health, doctronic). T6 applies: no posting needed.
3. **AI leaders already in his network (hiring signal).** `/search/results/people/?network=["F"]&keywords=AI` returns
   1st-degree CAIOs, CDAOs, VP AI and AI COE leads (2026-09-23: Cargill CDAO, Medtronic Enterprise AI COE, SonderMind VP
   Engineering AI in Denver, VA acting CAIO, two CAIO co-founders). People who run AI functions are the ones who hire
   AI strategy leaders. Treat as T6 evergreen, never a referral ask.
4. **Premium "Actively hiring" filter.** Appears on the people search **only after a company filter is set** (seen on the
   Salesforce search 2026-09-23; absent on a keyword-only search). Next run: test it per demand company and record the result here.
5. **Not worth the budget:** post search for "hiring" + "head of AI" (2026-09-23: agency pitches, resume-service ads, a
   Toronto chief of staff), and people search on the word "hiring" (matches consultants and vendors). Use only as a spot check.

## Templates (structure; write each fresh)

**T5, warm contact, company has a live role.**
- L1 the true, checkable basis: "We last traded messages back in April." / "We last talked back in 2020." Never "it's been a
  while" alone (JEV i2 2.6/9) and never a shared memory you have not read.
- L2 "I'd like to join <Company> in <role type>, and I saw <team> is hiring <exact title>."
- L3 one proof line tied to their customer, from `SF-Interview-Voice-Practice/brief/01-facts-and-bans.md` only.
- L4 a tiny ask with an easy out: "If roles like that open on your side, would you let me know, or pass my profile along if it fits?"

**T6, warm contact, no posting (company-first).**
- L1 basis. L2 "I'd like to join / come back to <Company> in a Head of AI or AI strategy role as that work grows."
- L3 one proof line. L4 "If something like that opens up, keep me in mind."

What moved JEV `jobhunt.warm` on 2026-09-23 (Salesforce draft): naming the real basis took i2 from 2.64 to 4.8; replacing
"put in a word with the hiring team" with "let me know if one opens" took i4 from 0.82 to 4.3-5.1. The rubric rewards
evergreen framing (interest in the company, one observed reason, ask for almost nothing), which matches Mike's own wording.

**Never:** "any openings for me" (Lucy ban), "I applied" to a hiring manager, a resume on first touch, desperation words,
a number that is not on the résumé, three people at one company on the same day, or a DM to a non-connection (InMail).

## Send authority (read before sending anything)
- 2026-09-22 owner authorization lets Aside send LinkedIn notes/DMs, max 10/day, spaced, no InMail, and says to report
  outcomes before widening scope. The warm lane is a new message type, so **the first warm batch goes to Mike as an exact
  send list and waits for his yes** (2026-09-23). After he approves a batch shape once, later batches of the same shape
  within the 10/day cap may be sent by the 07:30 routine; record that approval in `OPERATING-PLAN.md` before relying on it.
- Send with `linkedin.sendMessage({ recipients: [<profile URN or public id>], text })` only to `connected:true` recipients.
  Stop the batch on any 429 / 999 / 403 / checkpoint. Vary the greeting line; never send identical bodies.
- A send counts only when the message is observed in the thread afterwards. Log `sent_at` then, not at click.

## Log format (`~/.applypilot/warm-network-log.jsonl`, append-only)
One JSON line per touch: `{date, name, profileUrl, company, template, touch, body_sha256, lint, jev_reasons, status:
DRAFTED|APPROVED|SENT|REPLIED|REFERRED|NO_REPLY|HOLD_COMMENT_FIRST, sent_at, reply_at, next_action, next_action_date}`.
If a matching `applications.sqlite3` row exists (same company + requisition), also write `warm_name / warm_profile /
warm_message / warm_status` there. Never create a parallel applications database.

## Daily runbook (Aside REPL)
```js
(0, eval)(await fs.readFile('/Users/rig128gb/.aside/u/0/skills/user/lucy-skills/scripts/warm_network_scan.js','utf8'));
const t = await openTab('https://www.linkedin.com/messaging/');           // own tab; never drive Mike's visible tab
if ((await warmFirstDegree(t, '3185')).length < 5) throw new Error('control failed: extractor broken');
// for each demand company: id -> warmFirstDegree -> warmScore; top ~12 -> warmRecency + warmGmail -> eligible set
```
Keep each REPL call under ~90s (the REPL hard-times-out at 120s); batch companies 6-8 per call and persist
`warmResults` to the session tmp dir between calls. Then write drafts to `~/.applypilot/outreach-drafts/<date>/warm-<slug>.json`,
lint, JEV, rewrite, and present the send list.

## Known tool defects (2026-09-23; re-test before trusting a fix)
- `linkedin.getInbox({createdBefore})` ignores the cursor: every page returns the same 20 threads. No bulk 60-day history.
- `/messaging/` "Load more conversations" does not load under automation, and the list is virtualized.
- `getByRole(...)` started throwing "Cannot find context with specified id" after ~20 navigations in one tab;
  CSS locators kept working. Opening a fresh tab did not fix `getByRole`; the CSS locator did.
- Clicking a search-result row on /messaging/ can open the newest unrelated thread (Pavlo Shumylo). Do not read "shared
  history" from the open pane unless the pane header names the person.

## Weekly measure (Sunday)
Warm notes sent / replied / referred / intro to hiring manager / interview, by template and by source (live role,
company-first, AI-leader bench). Report observed counts only. One change for next week.
