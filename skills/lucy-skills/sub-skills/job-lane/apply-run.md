---
name: lucy-job-apply-run
description: End-to-end procedure for one Lucy-style application batch (source, qualify, tailor, review, outreach, submit, receipt), built from the first real run on 2026-09-22. Every step names the script or gate that proves it. Load this for "/lucy-skills apply run" or any batch of applications.
parent: lucy-skills
---

# Apply run (proven order, 2026-09-22)

**Authority:** read `~/.aside/u/0/projects/rig-job/OPERATING-PLAN.md` first.
- On 2026-09-22 the owner authorized Aside to submit for a batch of 10 and to send outreach at up to 10/day, with no paid InMail.
- Everything else in that plan still binds.

## 0. Preflight the tools BEFORE any work (lesson: the browser disappeared mid-run)
- **Browser:** `openTab('about:blank')` must succeed. If it throws "task browser window is no longer available", **LinkedIn API calls fail too**, because `linkedin.*` rides on a live tab. In that case do only non-browser work (steps 1-5) and notify Mike.
- **Reviewer:** `curl 127.0.0.1:8655/v1/models` must list `mimo-v2.6-pro`.
  - The old id `mimo-v2.6-pro-ultraspeed` is gone.
  - Blackwell :8011 did not answer on 2026-09-22.
  - Never use a Flash model.
- **Shell storage:** each shell call gets a private `/tmp`. Write all scratch files under the session `tmp/` folder.

## 1. Source (parallel researchers, then the parent re-filters)
- Give researchers the hard filters **verbatim**, and state this: "never change the band; if supply is thin, report the shortfall".
  - One researcher lowered the floor to $175K on its own. The parent must re-filter every list to base max >= $200K.
- Researchers must write results to a file **as they go**. Two of three stalled with no result, and one of those left a partial file that still held its verdicts.
- Dedupe against the ledger **and** the operating plan's protected items. Example: iRhythm JR1774 is the held Sep 18 receipt, so it is never re-applied.

## 2. Qualify in this order: location, then pay, then fit
- On 2026-09-22 location failed 6 of 12 checked roles: Woodruff, Consello, Highlight AI, Aircall, Regeneron, Viam.
- `packet_lint` rule A12 now blocks roles that require presence outside Colorado.
- For pay, treat an aggregator number as REVIEW; prefer the official posting's number.

## 3. Tailor: `scripts/tailor_resume.py`
- Lane follows the registry rule: delivery, FDE or deployment roles use `deployment_strategy`; strategy and transformation roles use `ai_strategy_transformation`; adoption and enablement roles use `ai_adoption_enablement`.
- The script changes only the URL, the headline and the competencies line. It adds a keyword only when an evidence line in the résumé backs it, then proves every other paragraph is byte-identical.
- It runs two proofread gates:
  - a style-aware empty-bullet check. Julie's `proof_read` keys on `<w:numPr>` only, so it misses empty "List Bullet"-styled lines. This was proven with a planted empty bullet.
  - Julie's own `proof_read`.
- **Headline truth limit (Lucy A1 vs owner truth):** echo the posting's title words only where they don't claim a title never held. Write "AI&D Scaled Operations & Transformation Leader", not "Associate Vice President".

## 4. Packet: `scripts/packet_lint.mjs`
- The cover letter is 3 sentences: why you're writing, one proof line taken from that lane's résumé, one light question.
- A11 blocks any number in the letter that is not on the résumé. Time phrases like "first 90 days" are exempt.
- A1, A2 and A8 warnings are advisory. Fix A1 where it can be done truthfully.

## 5. Independent review (the gate needs a reviewer id different from the author)
- `mimo-v2.6-pro` on 127.0.0.1:8655, `max_tokens` >= 6000.
  - It is a reasoning model: with 900 tokens it returned **empty content**, and empty is a retry, never a pass.
- Tell the reviewer that appended competency terms are expected and are not new claims. Otherwise it lists them as "new claims" while still ruling "clear".
- Save the reply to `independent-review.json` with the execution id and the reviewed résumé SHA-256.

## 6. Layout review
- LibreOffice and headless Chrome both abort in the sandbox (exit 134).
- Fallback: `textutil -convert html` the DOCX, render it with `page.setContent`, screenshot it, and count empty `li` elements.
- Record the limitation as an HTML approximation, not Word pagination.

## 7. Direct approach (Lucy): find, verify, draft, send
- **Best evidence of the hiring manager is the posting itself.** Example: Databricks names Christian Nimsch.
- Next best: a public source saying the person owns the function, e.g. a press release naming a CINO or CTO.
- Verify on LinkedIn: name, title and company. Then draft T1 through `outreach_lint`.
- JEV `jobhunt.hm` scores whether the recipient is the right person on evidence about them, not on wording. If it's low, add Lucy's redirect line ("or is there someone on your team I should speak with instead?") rather than reworking the copy.
- Send with `linkedin.sendInvitation`, capped at 10 a day. Record the invitation URN in the draft file and in `hiring-manager-contacts.json`.

## 8. Submit and receipt
- Build the `gate.mjs preflight` packet: schema v1 with job, pay, account, dedupe, resume `upload-cleared`, review (claims, layout, independent ids), answers with evidence, form state, consents, approval.
- STRUCTURAL_CLEAR is required. Record `submission_attempted` in the ledger, click once, then run `gate.mjs receipt`.
- An unknown required answer or a new legal consent **parks only that application**.

## 9. Learn
- Every defect found goes in four places: a regression case in `scripts/selftest.mjs`, one line here, the `state/ledger.json` history, and the meta `SKILL.md` changelog.
