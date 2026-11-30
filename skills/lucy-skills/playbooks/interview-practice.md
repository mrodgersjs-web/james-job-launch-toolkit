---
name: lucy-interview-practice
description: Runbook for "/lucy-skills interview practice [company/role]". Walks Mike through Lucy's full interview process as practice reps, using the existing pre-interview app as the drill engine and sub-skills/interview.md as the curriculum.
parent: lucy-skills
---

# Interview practice (Lucy's process, drilled)

**Engine:** the existing app at `~/Documents/ChatGPT/Operation Get a Job/pre-interview/`. Start it with `./start.sh`, which prints the port (usually 3119).
Its voice contract is `PLAYBOOK.md`, and Codex Voice can drive it. Do not build a second drill app.
**Curriculum:** `../sub-skills/interview.md`. Each item there carries a RULE, a PRACTICE DRILL, a PASS-WHEN line and its SRC.

## The process in order (one session = one stage, or a full mock)

| Stage | What Mike practises | Sub-skill section | App mode |
|---|---|---|---|
| 1 Prep | Her 10-step prep. Research the company and interviewer. Read the room: agency recruiter vs internal screen vs hiring manager | §1 | BRIEF / MAP |
| 2 Opening | Tell Me About Yourself: a 60-90s present → past → future answer, tied to their problem | §2 | OPENER |
| 3 Frameworks | STAR for juniors vs outcome-first for seniors. Consult instead of audition. Ask a qualifying question before answering. Don't pitch | §3 | DRILL |
| 4 Question bank | Pressure, weakness, why you, what makes you different, the AI question, fired, gaps, short tenure, overqualified, don't know, salary, "interviewing elsewhere?", illegal questions | §4 | DRILL / HARD |
| 5 Authority | Pace, pauses (the 3-second pause, never "good question"), status, body language, video/HireVue setup | §5 | MOCK / LIVE |
| 6 Questions to ask | Her two types of end-of-interview question, and the one she says never to ask | §6 | CLOSE |
| 7 Close and after | Verbal close, same-day thank-you, the two-nudge follow-up and a close-the-file email, the waiting period, signs it went well, handling rejection | §7 | CLOSE |
| 8 Red flags | Toxic-company tells to watch for while being interviewed | §8 | MAP |

## Running a rep
1. Pick the stage, or for a live loop name the company. Load the brief from `public/data/mike.json`. Load the posting if Mike has one.
2. Ask **one** question and let Mike answer in full, by voice or text.
3. Score it against that item's PASS-WHEN line and the app's /20 rubric. Quote Mike's own words when scoring.
   - Name the **single** biggest gap.
   - Give one follow-up question and allow one retry.
4. Never invent an achievement. Story cards and hard limits come from `mike.json`, and scaffold-only stories stay marked as scaffold-only.
5. Log each rep through the app's `score` step (`python3 .os/scripts/run.py score ...`) so the drill history is real. An empty `scores/` folder means he has never drilled.

## Known gaps in the app (from the corpus pass on 2026-09-22)
`sub-skills/interview.md` → "GAPS vs EXISTING APP" lists 42 of them.

Whole areas the app does not cover:
- the 10-step prep checklist
- illegal and proxy questions
- "are you interviewing elsewhere"
- signs the interview went well
- what to do while waiting, and after a rejection
- body language

Frameworks it is missing:
- Equalizer pause
- outcome-first answers
- internal pivot
- in-demand frame
- labels and mirrors
- commitment lock
- a thank-you note structure
- the two-nudge follow-up

**One conflict needs Mike's decision:** early salary numbers with an internal recruiter. One video says to give a range with a high low end and then ask for their budget. The app says to hold the number back. Until he chooses, drill both.

Merging these gaps into `questions.json` / `method.json` changes the app. Offer it; do it only on his yes, and re-run `tools/validate.py` afterward.
