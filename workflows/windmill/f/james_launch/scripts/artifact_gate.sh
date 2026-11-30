#!/usr/bin/env bash
set -euo pipefail
# Use the packaged counterpart of bin/james-launch in the mounted project.
cd /workspace/james-job-launch
exec uv run --project /workspace/james-job-launch james-launch lint check --path packs/deliverables --json
