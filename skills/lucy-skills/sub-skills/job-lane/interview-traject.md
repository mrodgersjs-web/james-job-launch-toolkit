---
name: lucy-job-interview-traject
description: How Lucy's interview process plugs into Traject's interview-prep rooms (cockpit-nine-black.vercel.app/interview-prep) and the local pre-interview drill app. Covers one shared "Lucy Method" tab in every room, plus per-stage drills.
parent: lucy-skills
---

# Interview prep: Traject rooms plus the Lucy method

**Surfaces:**
- Traject `/interview-prep` holds one room per live process, 16 rooms as of 2026-09-22.
- The local drill engine is `~/Documents/ChatGPT/Operation Get a Job/pre-interview/`.
- The curriculum is `../interview.md`.

**Integration:** every room appends `SHARED_INTERVIEW_DISCIPLINE_TABS` (defined in `cockpit-v2/src/app/interview-prep/page.tsx`). The Lucy Method tab lives there, so every current and future room gets it.
- Source: `cockpit-v2/src/lib/lucyMethodContent.ts`.
- Its content is paraphrased doctrine with SRC ids. No transcript text.

## Per interview, the order to run it
1. **Read the room type** (-N3so1FQiMY). Agency recruiter: a business conversation. Internal talent acquisition: checkbox fit and band. Hiring manager: peer-level consulting.
   - Traject rooms already record this (for example, Presidio: "recruiter screen, not a hiring-manager evaluation").
2. **Tell me about yourself:** present, past, future, pointed at their problem, in under 90 seconds. This matches the room's "The 90 Seconds" tab.
3. **Answer frameworks:**
   - Seniors lead with the outcome, not a full STAR walk-through.
   - Ask a clarifying question before answering an ambiguous one.
   - Don't pitch; show how you think.
4. **Question bank:** run the 13 categories in `interview.md` §4 as drills. Add the room's own "Likely Questions" tab.
5. **Authority:**
   - Take a 3-second pause, and never say "good question".
   - Keep your pace calm.
   - For video, set the camera at eye level and the lighting in front of you.
6. **Questions to ask:** her two types, about the role's success and about the person's own view, plus the room's mandatory 3 questions. Never ask "what's the culture like?".
7. **Close and follow-up:**
   - Close verbally by restating fit and asking about next steps.
   - Send a thank-you the same day.
   - Nudge twice at most, then send a close-the-file email.
8. **Red flags:** use her toxic-company tells as a listening checklist.

## Drill loop
- Run it on the pre-interview app (`/lucy-skills interview practice <company>`): one question, the full answer, a score against the PASS-WHEN rule and the /20 rubric, one gap, one retry.
- Log real debriefs through `aside-job-learning`. A rehearsal never becomes a reported interview.
