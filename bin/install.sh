#!/usr/bin/env bash
set -euo pipefail

fail() { printf 'INSTALL:%s\n' "$*" >&2; exit 1; }
trap 'fail "FAILED at line $LINENO"' ERR

tag=v0.1.0
repo_url=https://github.com/mrodgersjs-web/james-job-launch-toolkit.git
dry_run=false
while (($#)); do
    case $1 in
        --dry-run) dry_run=true; shift ;;
        --tag|--repo-url)
            (($# >= 2)) || fail "MISSING_ARGUMENT: $1"
            case $1 in
                --tag) tag=$2 ;;
                --repo-url) repo_url=$2 ;;
            esac
            shift 2 ;;
        *) fail "UNKNOWN_ARGUMENT: $1" ;;
    esac
done
[[ -n $tag && -n $repo_url ]] || fail 'EMPTY_TAG_OR_REPO_URL'
: "${HOME:?INSTALL:MISSING_HOME}"
source_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
target="$HOME/Developer/james-job-launch"

if ! $dry_run; then
    command -v git >/dev/null 2>&1 || fail 'MISSING_GIT: install git and add it to PATH.'
    python_cmd=
    for candidate in python3 python; do
        if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import sys; sys.exit(not ((3, 11) <= sys.version_info < (4,)))' >/dev/null 2>&1; then
            python_cmd=$candidate
            break
        fi
    done
    [[ -n $python_cmd ]] || fail 'MISSING_PYTHON: add Python 3.11 or newer (Python 3) to PATH.'
    if ! command -v uv >/dev/null 2>&1; then
        pins_file="$source_root/packs/blueprints/james-job-launch/pins.json"
        [[ -f $pins_file ]] || pins_file="$target/packs/blueprints/james-job-launch/pins.json"
        uv_pin=0.13.10  # keep in sync with packs/blueprints/james-job-launch/pins.json
        if [[ -f $pins_file ]]; then
            uv_version=$("$python_cmd" -c 'import json,sys; print(json.load(open(sys.argv[1]))["uv_version"])' "$pins_file") || uv_version=$uv_pin
        fi
        uv_version=${uv_version:-$uv_pin}
        printf 'Pinned install command: curl -LsSf https://astral.sh/uv/%s/install.sh | sh\n' "$uv_version" >&2
        fail 'MISSING_UV: install uv and add it to PATH, then rerun.'
    fi
fi

skills_dir=
for candidate in "$HOME"/.aside/u/*/skills; do
    [[ -d $candidate && -f ${candidate%/skills}/settings.json ]] || continue
    if grep -Fqi -- 'jloehr2131@gmail.com' "${candidate%/skills}/settings.json"; then
        [[ -z $skills_dir ]] || fail 'AMBIGUOUS_ASIDE_ACCOUNT: more than one settings.json matches James.'
        skills_dir=$candidate
    fi
done
skills_dir=${skills_dir:-${ASIDE_SKILLS_DIR:-}}
[[ -n $skills_dir ]] || fail 'ASIDE_ACCOUNT_NOT_FOUND: James, set ASIDE_SKILLS_DIR to your Aside skills folder.'
[[ $skills_dir == /* ]] || skills_dir="$PWD/$skills_dir"

if $dry_run; then
    printf 'DRY RUN: no changes\n'
    printf 'Check git, Python 3.11+ and uv on PATH.\n'
    if [[ -d $target ]]; then
        printf 'Fetch tags from origin in %s and check out %s.\n' "$target" "$tag"
    else
        printf 'Clone %s into %s and check out %s.\n' "$repo_url" "$target" "$tag"
    fi
    printf 'Run uv lock && uv sync --frozen.\n'
    printf 'Copy skills/* into %s.\n' "$skills_dir"
    printf 'Create .env if absent, run doctor check --json, and print skills/james-launch/ROUTINE.md.\n'
    exit 0
fi

if [[ -e $target || -L $target ]]; then
    checkout=$(git -C "$target" rev-parse --show-toplevel 2>/dev/null) || fail 'NOT_A_GIT_CHECKOUT'
    [[ $checkout -ef $target && ! -L $target ]] || fail 'NOT_A_GIT_CHECKOUT'
    git -C "$target" fetch --tags origin || fail 'GIT_FETCH_FAILED'
else
    git clone --no-checkout -- "$repo_url" "$target" || fail 'GIT_CLONE_FAILED'
fi
git -C "$target" checkout --detach "refs/tags/$tag" || fail "GIT_CHECKOUT_FAILED: $tag"
cd -- "$target"
if [[ ! -f uv.lock ]]; then
    uv lock || fail 'UV_SETUP_FAILED'
fi
uv sync --frozen || fail 'UV_SETUP_FAILED'

[[ ! -L $skills_dir ]] || fail 'ASIDE_SKILLS_SYMLINK: use the actual skills directory.'
mkdir -p -- "$skills_dir" || fail 'ASIDE_SKILLS_DIR_FAILED'
for skill in skills/*; do
    [[ -d $skill ]] || continue
    destination="$skills_dir/${skill##*/}"
    [[ ! -L $destination ]] || fail "SKILL_SYMLINK: $destination"
    links=$(find "$skill" -type l -print) || fail "SKILL_READ_FAILED: $skill"
    [[ -z $links ]] || fail "SKILL_SYMLINK: $skill"
    if [[ -d $destination ]]; then
        links=$(find "$destination" -type l -print) || fail "SKILL_READ_FAILED: $destination"
        [[ -z $links ]] || fail "SKILL_SYMLINK: $destination"
    fi
    [[ ! -e $destination || -d $destination ]] || fail "SKILL_DESTINATION_NOT_DIRECTORY: $destination"
    cp -R -P -- "$skill" "$skills_dir/" || fail "SKILL_COPY_FAILED: $skill"
done
if [[ ! -e .env && ! -L .env ]]; then
    cp -- .env.example .env || fail 'ENV_COPY_FAILED'
fi
uv run james-launch doctor check --json || fail 'DOCTOR_FAILED'
printf '\nJames: paste the following prompt into a new routine in your Aside account.\n\n'
cat skills/james-launch/ROUTINE.md || fail 'ROUTINE_READ_FAILED'
