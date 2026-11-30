---
name: jl-contacts
description: Name at least three people per target company (hiring leader, peer, someone who would report to James, or the recruiter) and reverse-engineer the ideal candidate from the people already doing the role. Use for "who do I reach at <company>", or as step 3 of building a packet.
---

# jl-contacts

Identity guard first: open `linkedin.com/in/me/`. If the profile is not `james-loehr-b40ab069`, or the page is a login, checkpoint or restriction page, stop every LinkedIn step for the day, write `LINKEDIN:BLOCKED <reason>` and fall back to public sources only. Never pick an account, never sign in, never cycle passwords.

Capture (read-only navigation, no Connect, Follow or Message clicks): LinkedIn people search filtered by the company and by the role's title words; record hiring leader, peers (same level in the same function), people who would report to the role (district or general managers), and recruiters (search "recruiter" or "talent acquisition" at the company). For up to 3 incumbents in the target title at other companies, read their public profile and record what they list (titles, scope words, metrics, certifications) as ideal-candidate evidence in `incumbents.md`; that feeds the red example lines. Append `packs/jobs/research/people-<date>.jsonl`: company, name, title, source_url, evidence, confidence, relationship, linkedin_verified true (because you read it under James's identity), note. Public sources (leadership pages, press releases, trade press) stay allowed and are marked linkedin_verified false.

Caps: at most 3 contacts per company per 24 hours; stop on any throttle or checkpoint signal.

Done test: `python3 bin/verify_inputs.py people packs/jobs/research` exits 0; each selected company has 3 people covering at least 2 relationship categories, else HOLD:CONTACTS names the missing category.
