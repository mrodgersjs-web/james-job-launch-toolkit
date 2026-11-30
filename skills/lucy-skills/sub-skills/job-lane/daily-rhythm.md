---
name: lucy-job-daily-rhythm
description: Mike's daily and weekly job-search operating rhythm. It combines Lucy's 20-10-5 routine with her apply-less, approach-more cadence, adjusted to LinkedIn's measured throttling on his account and to the existing JOB routines (06:00, 07:30, 12:30, 17:30, Sunday).
parent: lucy-skills
---

# Daily rhythm

Her system: every weekday, 20 targeted connection requests, 10 real comments and 5 personal messages, in about 15-30 minutes, plus a 24-hour follow-up on anyone who engages (t9_Hdq6DA1Q, 6dvO8t0Stjw).
She also caps invites at about 100 a week and says to spread them across mornings.
On Mike's account LinkedIn degraded after about 13 profile loads in one session. So the agent **prepares** the targets and Mike does the clicks, until the pilot ends.

| Slot (MDT) | Owner | Work | Lucy source |
|---|---|---|---|
| 06:00 daily | routine `9dxyXs17hlMBRksL` | Reconcile inbox and Luca's filings. Fresh-verify postings. Score with Jev. Prepare up to 3 job-first packets that pass `packet_lint`. Queue 10 company-first targets. **New:** for each packet, find and verify the hiring manager and draft T1 through `outreach_lint`. | apply-standard, outreach |
| 06:00 daily (warm lane, added 2026-09-23) | routine `9dxyXs17hlMBRksL` | Run `warm-network.md` steps 1-10: demand list (max 15 companies), 1st-degree scan, 60-day LinkedIn + Gmail check, rank, draft T5/T6, lint, JEV rewrite. Save drafts to `~/.applypilot/outreach-drafts/<date>/warm-*.json`. Target 5 warm notes/day, inside the shared 10 DM/day cap. | referral lane (TrCmyZhHbmI) |
| 07:30 weekdays | routine `xdAGdPx5U3w3GF2x` | Fill forms one at a time, stopping at Submit for Mike. **New:** present the day's "5 messages" as a send list: the verified recipient, the exact text, the lint result. | 20-10-5 "5" |
| 12:30 and 17:30 weekdays | routine `DNwu6crI5e1KGxVU` | Receipts, replies and stalled items. **New:** apply the 24-hour rule. List new connections, commenters and profile viewers who fit a target, with a suggested comment or reply. Surface T4 nudges that are due, capped at one per contact. | 24h rule, cadence |
| Mike, 15 min weekdays | Mike | Send the approved messages. Send up to **10** targeted invites without notes, which is below her 20 for account safety. Leave 5-10 real comments on target hiring managers' posts. | 20-10-5 |
| Sunday 18:00 | weekly learning (`zu35ka4ezb5yzmdn` memory) | Report funnel denominators: messages drafted, sent and replied to. Her benchmark is about 4 replies per 10 hiring-manager messages (Lucy's claim, wnS0I51Yfmc); compare against it. Make one change for next week. Run one Lucy interview drill per active Traject room. | weekly loop |

## Daily volume budget (all lanes share it)
- LinkedIn DMs + notes: **10/day total** (warm T5/T6 about 5, hiring-manager T1 about 3, nudges T4 the rest). Spaced 3-10 min.
- Profile/search page loads: about 40/day for the warm scan (15 company searches + 12 message searches + controls), under the 100/day read cap.
- Comments: 5-10 on target people's posts, which is also how a `HOLD_COMMENT_FIRST` contact becomes messageable.

## Guards
- **Invites:** at most 10 a day and 60 a week while the account shows any throttle signal. Stop on a logged-out shell, HTTP 999, or "Sign in to follow" (`linkedin-site-mechanics`).
- **Comments** are positive and specific, one insight each, never an AI-sounding compliment. They are the "visibility, relevance, familiarity" ramp that comes before a DM (t9_Hdq6DA1Q).
- **Report** the counts that were sent and observed, not the counts that were drafted. A draft is not outreach.
