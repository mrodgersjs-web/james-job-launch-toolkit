# packs

- `rubric/`: the 40-criterion questionnaire (`criteria-40.json`) and how it is scored.
- `facts/`: the fact base (`james-facts.json`), James's preferences, open questions, the LinkedIn captures and the v21 to v22 diff.
- `jobs/research/`: verified live roles and named people from research, plus the dedupe list. `jobs/shortlist.jsonl` and `jobs/selected.json` are written by the CLI.
- `deliverables/`: one folder per run (`<date>-<hhmm>`), one subfolder per selected role, plus `PACK.md`. The first pack is committed; later runs are gitignored.
- `templates/`: the immutable resume masters (v21, v22) and the v22 build script.
- `ledger/`: append-only JSONL ledgers (applied, contacts, touches, replies, interviews, runs) and receipts.
- `blueprints/`: the the-architect blueprint bundle, the EGM design and its goldfish reviews, the stack research and pins.
- `jev/`: hosted Jev receipts for the v22 resume page renders.
