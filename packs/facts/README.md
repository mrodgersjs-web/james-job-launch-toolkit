# packs/facts

The fact base (`james-facts.json`, `james-preferences.json`) stays private: it is James's work
history in one file, and every clean resume line has to cite an item marked `confirmed: true`.
A fresh toolkit clone ships this folder empty. Two ways to fill it:

1. Accept the GitHub collaborator invite on the private full repo
   `mrodgersjs-web/james-job-launch`, clone that checkout somewhere else (for example
   `~/Developer/james-job-launch-data`) and copy its `packs/facts/` in here. That checkout also
   carries the researched shortlist, the ledgers, the Jev receipts and the 2026-11-30 pack of 16
   tailored resumes.
2. Or start clean: rebuild the fact base from his resume and confirm every line himself before any
   resume is generated. The fact audit rejects anything not marked confirmed.

Resume masters (`packs/templates/*.docx` and `*.pdf`) stay with option 1 for the same reason.
