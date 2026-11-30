# Notice: SlopMonster (vendored)

Vendored on 2026-11-30 from `~/Developer/SlopMonster` (MIT License, Copyright (c) 2026 Jack Roberts; the LICENSE file here is byte-identical to the source, sha256 prefix c0f18cfb62c0745f). Files copied: SKILL.md, LICENSE, README.md, tools/deslop.py, tools/cleanse.sh, references/principles.md, references/signs-of-ai-writing.md, references/sources.md. `tools/deslop.py` reads only the file or text it is given (no data files at runtime); `tools/cleanse.sh` is the optional second pass and needs a writer CLI that is not part of this package.

Test recorded at vendoring time:
- `python3 skills/slopmonster/tools/deslop.py --text "I'm thrilled to share that our team is leveraging cutting-edge synergy to unlock game-changing results."` printed `score 4/5  needs a cleanse` and exited 1 (expected: below 5/5).
- `python3 skills/slopmonster/tools/deslop.py --text "James Loehr ran 37 airport and rental operations in Denver with a $65-95M P&L."` printed `score 5/5  CLEAN` and exited 0.
