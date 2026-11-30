---
name: lucy-optimize-linkedin
description: Runbook for "/lucy-skills optimize my linkedin". Audits Mike's own LinkedIn profile against every Lucy profile sub-skill, drafts exact replacement values, gets approval per batch, applies them in the sidepanel browser, and verifies by readback.
parent: lucy-skills
---

# Optimize my LinkedIn (Lucy method), step by step

Runs in Aside's sidepanel browser (`page`). Tell Mike what each screen shows: the URL, what is on it, the one action, and the result.

## Step 0: Load
- Read `../SKILL.md` hard rules, `state/ledger.json` (it may not exist yet), and `sub-skills/positioning.md` (only the formula lines).
- Read `~/.aside/u/0/skills/user/linkedin-site-mechanics/SKILL.md` for the editor quirks and the throttle ladder.

## Step 1: Positioning inputs (ask only for what the ledger does not already hold)
Lucy's profile rules all assume **one target**. You need the following before drafting anything:
1. **Which goal owns the profile:** job, RIG clients, or influencer. If Mike picks job, Lucy's recruiter lens applies in full. If he picks something else, apply only the recruiter-neutral items (photo, URL, skills, contact, discoverability) and flag the rest.
2. **Target title family**, taken from the job lane: senior customer-facing AI deployment (Deployment Strategist, Head of AI,
   AI Solutions / Forward Deployed lead). Confirm the exact searchable title he wants first in the headline.
3. **Years in the target sector** as a number, plus 2-3 hard-skill keywords.
   - Derive the keywords with her word-frequency method from 5-10 real target postings. Pull the postings from the ApplyPilot DB or a LinkedIn job search.
4. **Proof points he can defend**, checked against `~/Desktop/SF-Interview-Voice-Practice/brief/01-facts-and-bans.md`. Anything banned or contested goes on the decision list and is never drafted into a field.
5. **Open decisions already on record** (projects/operation-get-a-job.md, 2026-09-18). Resolve these before touching the fields:
   - Open to Work visibility set to Recruiters only?
   - A headline that leads with "Head of AI", with Founder moved into Experience?
   - The "100+ AI agents in production" figure in the headline?
   - Employment months and the "EmOpti" spelling.
Save the answers to `state/ledger.json` under `positioning`.

## Step 2: Signed-in guard, then read the profile
1. `await page.goto('https://www.linkedin.com/in/me/')`. It redirects to his own slug.
2. Load and run the reader:
   ```js
   const lucySrc = await fs.readFile('/Users/rig128gb/.aside/u/0/skills/user/lucy-skills/scripts/linkedin_profile_audit.js','utf8');
   (0, eval)(lucySrc);
   const lucyRead = await lucyReadProfile(page);   // DOM read, no writes
   ```
3. If `lucyRead.signedIn === false`, **STOP**. Report the guard evidence it found and ask Mike to sign in. Do not retry-loop.
4. Save the snapshot to `state/profile-<date>.json` so there is a "before" record.
5. **Also read the detail pages** `/in/me/details/{experience,skills,education,recommendations,certifications,honors}/`.
   As of 2026-09-22 the main profile page shows only the top card, About, Featured, Activity and Experience, so Skills,
   Education, Recommendations and Certifications exist **only** on those pages. A `*.present` FAIL from the reader is
   not evidence the section is missing until the matching detail page is checked. Leave ~3s between loads, since profile
   reads are throttled (see `linkedin-site-mechanics`).

**Editor mechanics (verified 2026-09-22):** Headline, About and Experience description are contenteditable DIVs.
`locator.fill()` works for the one-line headline, but multi-line text is rejected. For multi-line text: focus the editor, run
`execCommand('selectAll')` + `delete`, then `insertText` per line and `insertParagraph` between lines. Read back `innerText`
(inputValue() returns empty on these) and compare before clicking Save. Banner path: Edit background image > Edit cover image >
Change photo > Upload single photo (file chooser) > Save changes. Top skills live inside the Edit about dialog
(5 max). Only LinkedIn's standard skill names are accepted, so substitute the nearest standard one and say so.

## Step 3: Scorecard (deterministic first, judgement second)
1. `const lucyScore = lucyAuditProfile(lucyRead, ledger.positioning)`. It returns PASS / FAIL / MANUAL per check id, each mapped to a sub-skill file.
2. For each MANUAL item, open that section's sub-skill and judge it against its `DONE-WHEN` line. Use a screenshot for photo and banner.
3. Show Mike a table with these columns: section | check | status | the fix in one line | SRC. Order the rows by her priority:
   headline, photo, About, Experience, skills, URL, Open to Work, Featured, recommendations, banner, then the rest.
- `audit my linkedin` ends here.

## Step 4: Draft exact values, one section at a time
For each failing section, draft the full replacement text using that sub-skill's formula:
- **Headline:** target title with its niche | N+ years in the sector | 2-3 keywords | a quantified value line. Stay at or under 220 characters, with no buzzwords.
- **About:** use the framework from `about.md`. Put a hook in the first ~2 lines (the part shown before "see more"), then proof with numbers, target keywords, and a call to action with contact details.
- **Experience:** give each role a scope line plus 3-5 result bullets, each with a number. Use exact job titles, and only titles Mike can defend.
- **Skills:** run the skills-match pass on 3+ target postings. Add only skills he genuinely has, and pin the top 3 to his target keywords.
- **URL:** propose a clean slug, for example `mike-rodgers-ai`. Say plainly that changing it breaks old links, since his resumes cite the current slug.
- **Open to Work:** Recruiters only, with exact titles and locations, and no green frame (her 2024-25 position).
- **Featured / Recommendations / Banner / Photo:** produce a spec and a to-do. Recommendations mean drafting asks, **not** sending them.
Present each batch as a **before → after** block and wait for "yes" (or edits). Never bundle a contested claim into a batch.

## Step 5: Apply the approved batch in the browser
- Headline and location: Profile, then the pencil on the intro card ("Edit intro"), then the Headline field. Select all the text, type the new text, click Save.
- About: open the About section's pencil, replace the text, click Save.
- Experience: open that position's pencil, edit the Description field, click Save.
- Skills: "Add profile section" › Core › Skills. Pin the top skills from the Skills section's edit view.
- URL: "Edit public profile & URL" in the right rail, then the pencil next to the URL.
- Open to Work: "Open to" › "Finding a new job". Fill in the details, set visibility to Recruiters only, then Save.
- LinkedIn edit dialogs can mount slowly or not mount at all when the session is degraded. If no dialog appears after about 20s, stop and report it. Do not force the edit through DOM injection.

## Step 6: Verify and record
1. Reload the profile and rerun `lucyReadProfile`. The field must match the approved text exactly.
   - A save banner by itself is not proof.
2. Update `state/ledger.json`: set each item to `done`, recording the date, the approved text hash, and its SRC. Record anything skipped with its reason.
3. Report per section: what changed, what did not, and which decisions are still open.
4. Run the JEV lookup (AGENTS.md) for the work kind. If there is no matching kind, name the gap.

## Step 7: Hand-off to the activity rhythm (optional)
Offer the 20-10-5 week from `linkedin-activity.md`, but only as a draft queue. Sends stay manual or go through the approved daily gate.
