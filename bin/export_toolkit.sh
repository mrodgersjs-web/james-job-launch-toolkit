#!/usr/bin/env bash
# Rebuild the public toolkit repo (mrodgersjs-web/james-job-launch-toolkit) from this checkout.
# The public repo ships the tool only: no fact base, research, ledgers, Jev receipts, resume
# masters or deliverables. Usage: bash bin/export_toolkit.sh --tag v0.1.1 [--push]
set -euo pipefail
tag=""; push=false
while (($#)); do case $1 in --tag) tag=$2; shift 2;; --push) push=true; shift;; *) echo "EXPORT:UNKNOWN_ARGUMENT: $1" >&2; exit 1;; esac; done
[[ -n $tag ]] || { echo 'EXPORT:MISSING_ARGUMENT: --tag' >&2; exit 1; }
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
dest=${DEST:-$(mktemp -d)/james-job-launch-toolkit}
ov="$here/packs/blueprints/james-job-launch/toolkit-overlay"
mkdir -p "$dest" && rm -rf "$dest"/* 
git -C "$here" archive HEAD | tar -x -C "$dest"
cd "$dest"
rm -rf EVIDENCE.md packs/deliverables packs/facts packs/jobs packs/ledger packs/jev
find packs/templates -maxdepth 1 -type f ! -name '*.py' -delete
mkdir -p packs/jobs/research packs/ledger packs/deliverables packs/facts
touch packs/jobs/research/.gitkeep packs/ledger/.gitkeep packs/deliverables/.gitkeep
cp "$ov/README.md" README.md && cp "$ov/packs/facts/README.md" packs/facts/README.md
sed -i '' "s/{{TAG}}/$tag/g" README.md
sed -i '' -e '/^!packs\/deliverables/d' -e '1s|.*|# james-job-launch-toolkit|' .gitignore
printf 'packs/facts/james-facts.json\npacks/facts/james-preferences.json\npacks/jobs/research/*.jsonl\npacks/ledger/*.jsonl\n' >> .gitignore
sed -i '' '1s|.*|# james-job-launch configuration. Copy to .env. Never commit .env.|' .env.example
[[ -f CLAUDE.md ]] && sed -i '' '1s|.*|# james-job-launch-toolkit|' CLAUDE.md
for f in bin/install.sh bin/install.ps1; do
    sed -i '' "s#https://github.com/mrodgersjs-web/[A-Za-z0-9._-]*\.git#https://github.com/mrodgersjs-web/james-job-launch-toolkit.git#g; s/^tag=.*/tag=$tag/; s/\[string\]\$Tag = 'v[0-9.]*'/[string]\$Tag = '$tag'/" "$f"
done
bash -n bin/install.sh && bash -n bin/verify.sh
git init -q -b main . && git add -A
git -c user.name="${GIT_AUTHOR_NAME:-Mike Rodgers}" -c user.email="${GIT_AUTHOR_EMAIL:-rodgemd1@gmail.com}" commit -q --no-verify \
    -m "Toolkit export of $(git -C "$here" rev-parse --short HEAD) at $tag: tool, skills, workflows, rubric; personal data folders ship empty."
git tag -f -a "$tag" -m "toolkit $tag"
echo "EXPORT:OK dest=$dest tag=$tag files=$(git ls-files | wc -l | tr -d ' ')"
$push && { git remote add origin https://github.com/mrodgersjs-web/james-job-launch-toolkit.git 2>/dev/null || true; git push --no-verify -f origin main --follow-tags && git push --no-verify -f origin "$tag"; }
