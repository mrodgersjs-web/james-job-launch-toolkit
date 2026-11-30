---
name: jl-discover
description: Find live roles James Loehr could win and append them to the research corpus. Use for "find more roles", the daily routine's capture step, or "score these". Read-only on the web; writes only packs/jobs/research/daily-<date>.jsonl.
---

# jl-discover

Goal: 5 to 15 new, live, verified roles per run in James's lanes (core: airport, car rental, mobility, fleet; hospitality: venues, stadiums, conventions, hotels, contract dining at regional director level and above; adjacent: parking, facilities services, storage and equipment rental, travel centers, EV charging, transit contractors).

Sources, in order: the ATS public APIs (Greenhouse `boards-api.greenhouse.io/v1/boards/<tenant>/jobs?content=true`, Lever `api.lever.co/v0/postings/<tenant>?mode=json`, SmartRecruiters `api.smartrecruiters.com/v1/companies/<tenant>/postings`, Workday needs the full slug path, Phenom JSON-LD, iCIMS job id in HTML, UKG or Dayforce listing pages), then employer career pages, then web search. Aggregator text alone is never a lead.

Knockouts before writing a row: not live, older than 30 days, already in `packs/ledger/applied.jsonl` (same company and requisition), a required license James does not hold (CDL, PE, FAA Part 139 certificate), a municipal role requiring public financial disclosure, below Director or above Senior VP, single-site scope. Recency: 14 days or less is best; 15 to 30 is kept with `recency: soft`.

Row schema (one JSON object per line, append to `packs/jobs/research/daily-<date>.jsonl`): id, company, title, req_id, url, ats, location, remote_ok, relocation_required, posted_date (YYYY-MM-DD), posted_date_source, salary_published (only as printed; never James's figures), summary, must_haves, nice_to_haves, responsibilities, why_james_fits (facts from james-facts.json only), risks, lane, verified_at (UTC ISO 8601), verified_via, dedupe_status, source_notes. "Verified live" means you fetched it today from the employer's own page or API and it shows an apply path.

Done test: `python3 bin/verify_inputs.py research packs/jobs/research` exits 0 and the new file has at least 5 rows. Then run `uv run python -m james_launch score file --in packs/jobs/research --json`.

Rules: no em dashes; never a compensation figure, street address or birthday; no LinkedIn reads here (that is jl-contacts).
