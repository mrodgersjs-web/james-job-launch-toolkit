---
name: lucy-job-apply-standard
description: Lucy Gilmour's application doctrine turned into a per-packet standard for Mike's existing pipeline (ApplyPilot discovery > aside-job-source > aside-job-resume > aside-job-browser). Checked by scripts/packet_lint.mjs. Adds to the existing gates; replaces none of them.
parent: lucy-skills
---

# Apply standard (Lucy lens on every application packet)

**Where it plugs in:** after `aside-job-source` qualifies a role and before `aside-job-resume` hands a packet to `aside-job-browser`.
Run `scripts/packet_lint.mjs <packet.json>` with the Aside node runtime.
- It is ADVISORY on style (WARN).
- It BLOCKS only on truth, pay and fit items that your operating plan already treats as hard stops.
- The existing `aside-job-operator/scripts/gate.mjs preflight` still runs, and this lint never replaces it.

## Her core position, and how it is applied to Mike
Lucy's main claim is that mass applying is the stall. The roles that get hired are the ones where the candidate goes around the pile, straight to the hiring manager. Applied here:
- Apply to fewer, better-fit roles. Pair every application with direct outreach (`outreach.md`).
- Her own number is about 5 strong-fit roles a week, not 30-50 (resume.md §9). That supports your measured supply (~9-24 in-band roles a week) over the 100/week ask.
- The volume gap is reported. It is never closed by loosening band, fit or truth.

## Packet checks (one line each; SRC ids point to the corpus)
| id | Rule | Level | SRC |
|---|---|---|---|
| A1 target-title | The resume's top third (name block and headline) carries the target title of THIS posting's family. She calls it the first thing recruiters look for. | WARN | nUcrq7JjZnE, aNkYHiJ30y0 |
| A2 keyword-coverage | Her Ctrl+F test: at least 80% of the posting's must-have terms appear in the resume text. Use the posting's exact words for things Mike has actually done. | WARN (<80%), BLOCK (<50%) | MQUkGZzYqOs, 1H6LoGnYs4E |
| A3 summary-mirrors-jd | The summary has one line per core requirement, in the posting's wording, backed by real evidence. | WARN | rTAyTfEmxxs, MQUkGZzYqOs |
| A4 bullets-have-numbers | Most bullets in recent roles carry a number (verb + task + result). | WARN (<60% of bullets) | rHUcY_EFI68, 4n-thnZ8vwc |
| A5 cover-letter-3 | The cover letter is 3 sentences: why you're writing, one JD-matched proof, and a light question to close. | WARN | jAtx6Rs54xc, _ar7P4rpQZ0 |
| A6 banned-claims | None of the claims your facts sheet bans appear (100+ agents, IntOps 5-layer, $35M, $500K avoided headcount). | BLOCK | owner rule, not Lucy |
| A7 pay-floor | Base pay is at least $200K, or unknown pay is marked REVIEW. OTE and all-in never count toward the floor. | BLOCK below floor, REVIEW if unknown | owner rule |
| A8 freshness | Apply early. She says the first days of a posting matter (her first-to-apply trick). A posting older than 14 days is marked lower priority, never blocked. | WARN | pNUVcozPjpI, QmKY9tuorP8 |
| A9 outreach-paired | Every packet names a hiring-manager target, or an explicit reason there is none. Applying without a direct-approach plan is the stall she warns about. | WARN | y3IKiVsXJUA, NxU3yNMAmiQ |
| A10 one-resume-lane | The resume comes from ONE registry lane (`~/.applypilot/resume-registry.json`). Never mix lanes in one document. | BLOCK if lane missing | owner rule |
| A11 letter-claims-on-resume | Every number in the cover letter appears on the résumé it ships with. Time phrases such as "first 90 days" are exempt. | BLOCK | added 2026-09-22 |
| A12 location-first | The role is US-remote or Colorado. Onsite, hybrid or "must live in" requirements elsewhere block. Unclear wording warns. Check this **before** pay: it disqualified 6 of 12 roles on 2026-09-22. | BLOCK or WARN | added 2026-09-22 |
| A13 profile-resume-match (manual) | LinkedIn titles and dates match the résumé being sent. Lucy: "match the resume exactly". Open mismatches on 2026-09-22: Oracle title and start month; RIG title "Principal AI Engineer" vs "Founder & AI Operator". | owner decision | a1pnNjaNo6k, Yy_Pyky7TPk |

**Truth limit on A1:** echo the posting's title words in the headline only where they don't claim a title Mike never held. Example: "AI&D Scaled Operations & Transformation Leader" is fine; "Associate Vice President" is not. Leave the A1 warning standing rather than overclaim.

Full run procedure with the scripts and gates in order: `apply-run.md`.

## Order of work for one role (her 5 steps mapped onto the pipeline)
1. **Target.** Name the role and the future boss (positioning.md). Use `aside-job-source`, then the jobhunt.select Jev score.
2. **Shop window.** Tailor the resume and use a 3-sentence cover letter. Use `aside-job-resume` plus this lint.
3. **Direct approach.** Find the hiring manager and draft the message. Use `outreach.md` plus `outreach_lint.mjs`.
4. **Apply.** Submit through the form. Under the first-five pilot Mike clicks Submit. Use `aside-job-browser`.
5. **Interview.** Open the Traject prep room and the Lucy interview curriculum (`interview-traject.md`).

## Resume hand-off (Mike is building a new resume)
- Tailoring starts only from a resume registered in `resume-registry.json` with a SHA-256.
- When Mike's new resume lands, register it as a lane master. Then re-run A1-A4 against it; old scores do not carry over.
- Luca is holding all deployment-strategist applications until a resume is named for that lane. Naming the lane unblocks him.
