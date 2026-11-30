---
name: jl-jd-reverse
description: Reverse-engineer one job description line by line into a requirement map and an ideal-candidate profile. Use for "map this JD", "what does this job really want", or as step 2 of building a packet.
---

# jl-jd-reverse

Input: `jd.txt` for the role (full posting text, verbatim, no compensation lines). Output: `jd-requirements.json` (every requirement line with a verbatim quote and type must_have, nice_to_have, responsibility, outcome or metric; the top 6 to 10 by the posting's own priority) and `ideal-candidate.md` (role mandate, decision rights, P&L and scope, 90-day and first-year outcomes, capability and leadership depth, ideal proof with figures, constraints, tradeoffs, the questions a hiring panel would ask, and for each requirement an ideal result example with impactful bracketed figures such as [NPS +15]).

Method: read the posting twice, once for what it says and once for what it rewards (the outcomes it names twice, the metrics it asks for, the words it repeats). The ideal-candidate profile is a pattern built from the posting, never a claim about James. Then `jd-coverage.json`: requirement -> James proof (fact ids from `packs/facts/james-facts.json`, confirmed only) or gap; one line per requirement; gaps named plainly.

Done test: every requirement in the posting appears in `jd-requirements.json`; every requirement has a coverage line; no em dashes; no compensation figure.
