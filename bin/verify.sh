#!/usr/bin/env bash
set -e
# Resolve uv: PATH first, then the blueprint's recorded location (~/.local/bin/uv).
if ! command -v uv >/dev/null 2>&1; then
    if [ -x "$HOME/.local/bin/uv" ]; then export PATH="$HOME/.local/bin:$PATH"; else echo "MISSING_UV: install uv and add it to PATH" >&2; exit 1; fi
fi

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
D=$(mktemp -d)
trap 'rm -rf -- "$D"' EXIT
# The build gate runs offline and must not create a fifth top-level folder.
export UV_OFFLINE=1 UV_LOCKED=1 PYTEST_ADDOPTS='-p no:cacheprovider'

uv run pytest -q
echo 'PASS pytest'

s=0
uv run python -m james_launch lint check --path skills --json > "$D/lint.json" || s=$?
cat "$D/lint.json"
if test "$s" -ne 0; then
    test "$s" -eq 1
    python3 bin/verify_inputs.py envelope "$D/lint.json" "$s"
    python3 - "$D/lint.json" <<'PY'
import json
import sys
from pathlib import Path

findings = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["data"]["findings"]
vendored = [Path("skills/lucy-skills").resolve(), Path("skills/slopmonster").resolve()]
sys.exit(not (findings and any(Path(row["path"]).resolve().is_relative_to(root)
                              for row in findings for root in vendored)))
PY
    echo 'NOTE whole-tree lint flagged vendored content; checking authored skills separately.'
    for skill in skills/james-launch skills/jl-*; do
        uv run python -m james_launch lint check --path "$skill" --json
    done
    echo 'PASS lint (authored skills only; whole-tree lint did not pass)'
else
    echo 'PASS lint (skills tree; see envelope for any skipped vendored files)'
fi

uv run python -m james_launch doctor check --json
echo 'PASS doctor'

uv run python workflows/windmill/validate.py
echo 'PASS Windmill schema'

python3 bin/verify_inputs.py four_folders
echo 'PASS four folders and no top-level license'

uv run python -m james_launch validate research --in packs/jobs/research --json
echo 'PASS research validation'

if test -f packs/jobs/shortlist.jsonl; then
    uv run python -m james_launch validate shortlist --json
    echo 'PASS shortlist validation'
else
    echo 'SKIP shortlist validation: packs/jobs/shortlist.jsonl has not been created.'
fi

s=0
JL_LLM_MODE=stub JL_GATE_MODE=offline JL_ROOT="$D/root" MIROFISH_URL=http://127.0.0.1:9 uv run python -m james_launch run start --stage all --json > "$D/env.json" || s=$?
if ! { test "$s" -eq 0 || test "$s" -eq 2; }; then
    cat "$D/env.json"
    exit "$s"
fi
python3 bin/verify_inputs.py envelope "$D/env.json" "$s"
R=$(python3 bin/verify_inputs.py run_id "$D/env.json")
echo "PASS offline stub run (exit $s)"

s=0
uv run python -m james_launch validate pack --dir "$D/root/packs/deliverables" --run "$R" --ledger "$D/root/packs/ledger" --json > "$D/vp.json" || s=$?
if ! { test "$s" -eq 0 || test "$s" -eq 2; }; then
    cat "$D/vp.json"
    exit "$s"
fi
echo "PASS offline pack validation (exit $s)"

if grep -Eq '^\| E[0-9]+-T[0-9]+ \|' EVIDENCE.md; then
    python3 bin/verify_inputs.py evidence EVIDENCE.md packs/blueprints/james-job-launch/tasks.json
    echo 'PASS task evidence'
else
    echo 'SKIP task evidence: EVIDENCE.md has no task rows yet.'
fi
