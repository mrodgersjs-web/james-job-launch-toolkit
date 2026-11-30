# Optional local Windmill scheduler

Aside owns the daily run by default. Both Windmill schedules are disabled.
The daily flow prepares drafts. The weekly flow reads KPIs. The unscheduled
artifact gate checks `packs/deliverables`. All run the mounted repo's CLI.

## Check without Docker

From the repo root run `uv run python workflows/windmill/validate.py` and
`python3 bin/verify_inputs.py windmill_scripts`. These read files only. They
do not verify Docker, a workspace import, or access to external services.

## Launch checklist for James (manual, not part of validation)

1. Install Docker Desktop with Compose 2.17+ (inline Dockerfile support).
   Use a trusted private workspace: the worker mounts the repo read/write.
   Set `WM_DB_PASSWORD` locally to a long random URL-safe value. Use the
   repo's private `.env` for project settings, never commit its values.
2. From this directory, run `docker compose --env-file ../../.env up -d --build`.
   The server binds only to `127.0.0.1:8000`. Postgres uses a named volume.
   The worker adds pinned Linux uv and uses its own venv, not the host venv.
   The project must have its frozen lockfile before running flows.
3. Check `docker compose exec windmill_worker uv --version` and the project
   mount. Configure endpoints reachable *inside the worker*. Container
   localhost is not the laptop. If a required service is unavailable, keep
   its gate deferred. Do not copy private SSH keys into the image.
4. Configure the local workspace and authenticate with Windmill CLI 1.892.0.
   Confirm the selected workspace is James's local instance. From this folder
   only, manually run `wmill sync push --include-schedules` and review the
   proposed changes. The mount alone does not import the files.
5. Verify three flow targets and both schedules still disabled in the UI.
   If switching schedulers, disable the Aside routine's CLI step first and
   keep its browser capture. Only then enable the desired Windmill schedules.
   Daily: 07:00 weekdays; weekly: Friday 16:00, both America/Denver.
   Both paths use the CLI's `packs/ledger/.lock`.
6. To switch back, disable both Windmill schedules before restoring the
   Aside CLI step. `docker compose down` stops services and keeps volumes.
