---
name: jl-apply
description: The checklist James follows when he applies himself to a role (which resume, form answers from the fact base, prescreening questions, receipt into the ledger). It has no submit capability. Use when James says "I'm applying to <role>".
---

# jl-apply

James submits himself. You prepare and record; you never click submit.

1. Read `packet.md`. Attach `CLEAN.docx` (never REVIEW-RED). If a form wants a PDF, export CLEAN.docx to PDF through Word first.
2. Prescreening answers come from the fact base only: work authorization, driver's license, relocation (his preference file), education (B.B.A., University of Nebraska at Omaha, 2005). Anything not in the fact base is `[NEEDS JAMES]`; never guess.
3. Referral: if a named employee referred him, put the referrer's name in the ATS referral field.
4. Greenhouse note: an invisible reCAPTCHA can silently drop an automated submit; the final click is James's, then read back the confirmation page.
5. After the confirmation: append `uv run python -m james_launch ledger append --name applied --data '{"role_id":"<id>","company":"<company>","channel":"employer site","applied_at":"<ISO>"}'`, save a screenshot of the confirmation under the role's `receipts/`, and if a referrer is involved draft the thank-you text for James's exact approval.
6. Hold rule: the agent never submits; the HOLD on agent submissions stays in force. James's own application is his decision.
