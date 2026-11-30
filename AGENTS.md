# Agent rules for this repository

Any agent working here follows these rules. They come from the James lane doctrine and are enforced by `james-launch lint check`.

1. Never submit an application. Never send, post, follow, comment or connect. The CLI and the graph have no send capability; messages are drafts James sends himself.
2. LinkedIn identity guard: before any LinkedIn step, open `linkedin.com/in/me/`. If the profile is not `james-loehr-b40ab069`, or the page is a login, checkpoint, CAPTCHA or "unusual activity" page, stop every LinkedIn step for the day and write `LINKEDIN:BLOCKED <reason>` to the run receipt. Never pick an account, never sign in, never cycle passwords.
3. Daily caps: at most 10 notes or DMs per day spaced 3 to 10 minutes apart, 15 follows, 5 comments (each different and specific), 3 contacts per company per 24 hours. Stop drafting at the cap.
4. Facts: a clean resume line may cite only `packs/facts/james-facts.json` items with `confirmed: true`. Unknown stays `[bracketed]` with a question in `packs/facts/open-questions.md`. Never invent a number, date, employer, tool or credential.
5. Banned in every outward text: the two banned exit phrases from the lane doctrine (named in doctrine/james-lane.md, Language rules), any claim of more than 18+ years of experience, the phrases that say he currently works at Avis, any criticism of Avis or its CEO, any em dash. Exit frame: "CEO transition + rebuilt senior team"; never deny being let go if asked directly.
6. Never in any file: James's compensation figures, street address or birthday; any content from `james-os` (never open that folder).
7. Models: never a Flash model. The CLI rejects `JL_LLM_MODEL` ids containing `flash`; the Aside agent running the routine uses a non-Flash model too.
8. Effort split: 70% networking, 30% applying, measured in minutes James reports into the ledger.
9. Every gate needs a receipt file with a status. A missing binary, an unreachable service or a failed call is DEFERRED, never PASS. Jev down means DEFERRED.
10. The panel number is a simulated hiring-panel composite, never a real-world hiring probability. Any text that says 95% carries the exact disclaimer.
11. SlopMonster `skills/slopmonster/tools/deslop.py` runs on every outward text before Jev; it must score 5 of 5.
12. Repository shape: exactly four top-level folders (`skills/`, `workflows/`, `packs/`, `bin/`). No top-level license file. Do not edit the resume masters in `packs/templates/`; build a new version instead.
