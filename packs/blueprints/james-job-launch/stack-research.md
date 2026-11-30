# Stack Research: `james-job-launch`

- **Resolved on**: `2026-11-30`
- **Target environment**: Windows 11 laptop (`win_amd64` primary, WSL2 / Docker Desktop Linux containers for Windmill) + local Python CLI managed by `uv`
- **Joint Python floor**: `>=3.11,<4.0` (recommended Windows pin: CPython `3.12.16` or `3.13.18`)
- **Persona & method**: `the-architect` `stack-researcher` against live PyPI JSON endpoints, `python.org`, `endoflife.date`, GitHub Releases, GHCR OCI v2 registry manifests, npm registry, and official Windmill OpenAPI / CLI source / documentation.

---

## 1. Executive Compatibility & Design-Draft Corrections

Live registry and upstream source checks uncovered four material mismatches against assumptions in `egm/design_draft.md` that downstream blueprint files (`pyproject.toml`, `workflows/windmill/`, and `docker-compose.yml`) must adjust:

1. **Python floor is `>=3.11,<4.0`, not `>=3.10`**: `langchain-core==1.8.5` (pulled transitively by `langgraph==1.2.24`) and `langchain-openai==1.8.5` both declare `Requires-Python: <4.0.0,>=3.11.0`. Setting `requires-python = ">=3.11,<4.0"` in `pyproject.toml` prevents `uv lock` resolution failures or silent downgrades to older `langchain-core` 1.x builds.
2. **Windmill GHCR container tag is `1.891.0` (no `v` prefix), not `v1.892.0`**: GitHub Releases cut `v1.892.0` on `2026-11-30` (and npm `windmill-cli` / PyPI `wmill` are at `1.892.0`), but a live OCI manifest `HEAD` check against `ghcr.io/v2/windmill-labs/windmill/manifests/1.892.0` returned `HTTP 404 Not Found` because the container build had not yet published at resolution time. In addition, Windmill's GHCR tags omit the leading `v` (`1.891.0`, never `v1.891.0`). The newest published, pullable multi-arch image on GHCR is `ghcr.io/windmill-labs/windmill:1.891.0` (`sha256:a0fa7b702420767c2af0d6f14f511f8dd3f77d93b2edb484730952cd4d776eb5`, matched by `ghcr.io/windmill-labs/windmill-extra:1.891.0`).
3. **Windmill raw-sync layout uses flow directories (`f/<folder>/<name>__flow/flow.yaml` or `.flow/flow.yaml`), not `<name>.flow.yaml` files**: `wmill sync push` rejects top-level paths outside `f/<folder>/` or `u/<user>/`, stores flows as directories containing `flow.yaml`, stores scripts as `<path>.<ext>` + `<path>.script.yaml` + `<path>.script.lock`, and ignores `.schedule.yaml` files unless `includeSchedules: true` is set in `wmill.yaml` or `--include-schedules` is passed on the CLI. On Windows, `nonDottedPaths: true` (`__flow`) is strongly preferred over `.flow` directory suffixes.
4. **No Windmill server env var auto-loads a local raw-sync directory**: Verified against the complete Windmill environment-variable specification (`https://www.windmill.dev/docs/core_concepts/environment_variables.md`) and upstream `docker-compose.yml`. Windmill persists all flows, scripts, and schedules in PostgreSQL (`DATABASE_URL`). Local raw-sync files reach Windmill via `wmill sync push --yes --include-schedules` (an init/bootstrap one-shot service or host CLI command), while the `windmill_worker` container bind-mounts the repo (for example `- ../../:/workspace/james-job-launch`) and uses `WHITELIST_ENVS` so worker jobs can invoke the local CLI.

---

## 2. Live Registry Resolution Table (Items 1-12 + Supporting Packages)

All rows below were queried live on `2026-11-30`. Exact pins (`==`) are recommended in `pyproject.toml` / `uv.lock` for deterministic local execution on James's laptop.

| # | Package / Artifact | Current Stable | Pin Spec | Release Date | Python Floor | Prerelease / Stale Check | Source URL | Verified |
|---|---|---|---|---|---|---|---|---|
| 1 | `langgraph` | `1.2.24` | `==1.2.24` | `2026-11-20` | `>=3.10` | Active; pulls `langgraph-checkpoint<5.0.0,>=4.3.0` (`4.3.2` current) and `langchain-core<2,>=1.4.7` | `https://pypi.org/pypi/langgraph/json` | `true` |
| 1b | `langgraph-checkpoint` | `4.3.2` | `==4.3.2` | `2026-11-14` | `>=3.10` | Active; transitive core checkpointer interface | `https://pypi.org/pypi/langgraph-checkpoint/json` | `true` |
| 2 | `langgraph-checkpoint-sqlite` | `3.1.3` | `==3.1.3` | `2026-10-30` | `>=3.10` | Active (`3.1.0a1` alpha superseded by `3.1.3` stable); pulls `aiosqlite>=0.20` (`0.22.1`) and `sqlite-vec>=0.1.6` (`0.1.9`) | `https://pypi.org/pypi/langgraph-checkpoint-sqlite/json` | `true` |
| 3 | `langchain-core` | `1.8.5` | `==1.8.5` | `2026-11-25` | `<4.0.0,>=3.11.0` | Active; sets the `>=3.11` project floor; already depends on `httpx>=0.23.0` | `https://pypi.org/pypi/langchain-core/json` | `true` |
| 4a | `langchain-openai` | `1.8.5` | `==1.8.5` (not recommended) | `2026-11-19` | `<4.0.0,>=3.11.0` | Active; pulls `openai>=2.45.0` and `tiktoken>=0.7.0` (`0.14.0`) | `https://pypi.org/pypi/langchain-openai/json` | `true` |
| 4b | `openai` | `3.60.0` | `==3.60.0` (optional SDK) | `2026-11-26` | `>=3.10` | Active; note `openai` 3.x depends on `httpx2<3,>=2.12.0` | `https://pypi.org/pypi/openai/json` | `true` |
| 5 | `pydantic` | `2.14.4` | `==2.14.4` | `2026-11-19` | `>=3.10` | Active (`pydantic-core==2.50.5` has prebuilt `win_amd64` and `win_arm64` wheels for 3.11-3.15) | `https://pypi.org/pypi/pydantic/json` | `true` |
| 6 | `python-docx` | `1.2.0` | `==1.2.0` | `2025-06-16` | `>=3.9` | **STALE (>12 months: ~17.5 months old)**; still the official stable release; pure-Python wheel backed by `lxml==6.2.1` | `https://pypi.org/pypi/python-docx/json` | `true` |
| 7 | `httpx` | `0.29.0` | `==0.29.0` | `2026-11-26` | `>=3.10` | Active (`1.0.dev6` is prerelease and excluded; pin `==0.29.0` because `0.x` minors can break) | `https://pypi.org/pypi/httpx/json` | `true` |
| 8 | `pyyaml` | `6.0.4` | `==6.0.4` | `2026-11-20` | `>=3.10` | Active; prebuilt Windows wheels for 3.11-3.15 (`win_amd64`, `win_arm64` on 3.12+) | `https://pypi.org/pypi/pyyaml/json` | `true` |
| 9 | `pytest` | `9.2.0` | `==9.2.0` | `2026-10-27` | `>=3.10` | Active; auto-installs `colorama>=0.4` on `sys_platform == "win32"` | `https://pypi.org/pypi/pytest/json` | `true` |
| 10 | `uv` | `0.13.10` | `==0.13.10` | `2026-11-24` | `>=3.8` | Active standalone Rust binary + PyPI wheel | `https://pypi.org/pypi/uv/json` and `https://github.com/astral-sh/uv/releases/tag/0.13.10` | `true` |
| 11 | `python` (CPython) | `3.12.16` / `3.13.18` | `>=3.11,<4.0` | `2026-10-25` | `>=3.11` | `3.12.16` (security support until `2028-10-31`), `3.13.18` (EOL `2029-10-31`); `3.14.10` and `3.15.2` also released | `https://www.python.org/downloads/` and `https://endoflife.date/api/python.json` | `true` |
| 12a | `ghcr.io/windmill-labs/windmill` | `1.891.0` | `1.891.0` | `2026-11-29` | N/A (OCI) | Verified `200 OK` on GHCR (`sha256:a0fa7b70...`); `1.892.0` GitHub tag (`2026-11-30`) returned `404` on GHCR at check time | `https://ghcr.io/v2/windmill-labs/windmill/tags/list` | `true` |
| 12b | `windmill-cli` (npm) / `wmill` (PyPI) | `1.892.0` | `1.892.0` | `2026-11-30` | `<4.0,>=3.11` (`wmill`) | Active; `windmill-cli` on npm provides the `wmill` CLI binary | `https://registry.npmjs.org/-/package/windmill-cli/dist-tags` and `https://pypi.org/pypi/wmill/json` | `true` |

---

## 3. Detailed Decisions & Compatibility Notes (Items 4, 6, 10, 11)

### Item 4: `langchain-openai` vs `openai` + `langgraph` vs direct `httpx`
- **Recommendation**: **Skip `langchain-openai`. Use direct `httpx==0.29.0` against the OpenAI-compatible `/v1/chat/completions` endpoint (or `openai==3.60.0` + `langgraph==1.2.24` if typed SDK retries/streaming are desired).**
- **Why**:
  1. `james-job-launch` uses a plain `langgraph` `StateGraph` with typed Pydantic state and deterministic JSON prompts against `JL_LLM_BASE_URL` / `JL_LLM_MODEL` / `JL_LLM_API_KEY` (defaulting to a local OpenAI-compatible endpoint and deterministic `--offline` fixtures in tests). It does not use LangChain LCEL chains, `ChatPromptTemplate`, or LangSmith callback trees.
  2. `langchain-openai==1.8.5` pulls both `openai>=2.45.0` and `tiktoken>=0.7.0` (`0.14.0`, which ships `win_amd64` wheels only and no `win_arm64` wheels on PyPI).
  3. `openai==3.60.0` (released `2026-11-26`) migrated to `httpx2<3,>=2.12.0`, whereas `langchain-core==1.8.5` (already required by `langgraph==1.2.24`) depends on `httpx>=0.23.0`. Using `httpx==0.29.0` directly for both ATS HTTP fetches (Greenhouse, Lever, Ashby) and `/chat/completions` keeps a single HTTP client in the lockfile. If an SDK wrapper is preferred later, `openai==3.60.0` is verified and recorded in `pins.json`.

### Item 6: `python-docx` Staleness & Windows Wheel Check
- `python-docx==1.2.0` was last published to PyPI on `2025-06-16` (~17.5 months before `2026-11-30`), exceeding the 12-month staleness threshold.
- **Assessment**: Keep `python-docx==1.2.0`. Word `.docx` OOXML schemas (`w:document`, `w:p`, `w:r`, styles, tables) are stable, `python-docx` 1.2.0 is pure Python (`py3-none-any.whl`), and its only native C dependency (`lxml==6.2.1`) is actively maintained and ships prebuilt `win_amd64`, `win_arm64`, and `win32` wheels for CPython 3.11 through 3.15. No alternative Python `.docx` writer has comparable fidelity for in-place paragraph/run editing.

### Item 10: `uv` Version & Exact Windows Install Command
- **Latest stable `uv`**: `0.13.10` (published `2026-11-24` on GitHub Releases and PyPI).
- **Official Windows PowerShell install command** (verified at `https://docs.astral.sh/uv/getting-started/installation/`):
  - Pinned to `0.13.10` (recommended for reproducible setup scripts):
    ```powershell
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/0.13.10/install.ps1 | iex"
    ```
  - Unpinned latest channel:
    ```powershell
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    ```
  - WinGet alternative:
    ```powershell
    winget install --id=astral-sh.uv -e
    ```

### Item 11: Python Floor, CPython Patch Versions & Windows Native Wheel Audit
- **Minimum Python supported by all pins**: `>=3.11,<4.0` (driven by `langchain-core==1.8.5`).
- **Current stable CPython 3.12 / 3.13 patch versions** (verified `2026-11-30` at `https://www.python.org/downloads/` and `https://endoflife.date/api/python.json`):
  - **3.12**: `3.12.16` (`2026-10-25`)
  - **3.13**: `3.13.18` (`2026-10-25`)
  - *(Note: CPython `3.14.10` and `3.15.2` are also live, but `3.12.16` or `3.13.18` is the safest target for Windows `.python-version`.)*
- **Windows wheel caveat (`sqlite-vec` via `langgraph-checkpoint-sqlite==3.1.3`)**:
  - Live wheel inspection on PyPI shows `pydantic-core` (`2.50.5`), `lxml` (`6.2.1`), `xxhash` (`4.1.0`), and `pyyaml` (`6.0.4` on 3.12+) publish both `win_amd64` and `win_arm64` wheels.
  - However, `sqlite-vec` (`0.1.9`, required via `sqlite-vec>=0.1.6` by `langgraph-checkpoint-sqlite==3.1.3`) publishes `sqlite_vec-0.1.9-py3-none-win_amd64.whl` for Windows x64, with **no `win_arm64` wheel**. On standard x86_64 Windows laptops (`win_amd64`), `uv sync --python 3.12` works out of the box. On Windows-on-ARM laptops (Snapdragon X Elite), `uv` must use an x64 Python build (`--python cpython-3.12.16-windows-x86_64-none`) under Windows x64 emulation if `langgraph-checkpoint-sqlite` is installed.

---

## 4. Windmill Orchestrator Verification (Items 12-16)

### Item 12: Windmill Container Image Tags
- **Verified GHCR server/worker image**: `ghcr.io/windmill-labs/windmill:1.891.0`
  - Manifest digest: `sha256:a0fa7b702420767c2af0d6f14f511f8dd3f77d93b2edb484730952cd4d776eb5`
  - Companion LSP/debugger image: `ghcr.io/windmill-labs/windmill-extra:1.891.0`
  - Companion Caddy L4 image (if Caddy is used): `ghcr.io/windmill-labs/caddy-l4:2.11.4-1`
  - Companion Postgres image in upstream `docker-compose.yml`: `postgres:18` (mounts `db_data:/var/lib/postgresql`, not `/var/lib/postgresql/data`)
- **Important tag warning**: GitHub Releases use a `v` prefix (`v1.891.0`, `v1.892.0`), whereas GHCR image tags **never** include `v` (`1.891.0`). As of `2026-11-30`, `1.892.0` was tagged on GitHub/npm/PyPI, while `1.891.0` is the newest published image on `ghcr.io/windmill-labs/windmill`. Pin `1.891.0` in `docker-compose.yml` so `docker compose up -d` never hits a missing tag.

### Item 13: Windmill Workspace Raw-Sync Folder Layout & OpenFlow YAML Keys
Verified against `openflow.openapi.yaml`, `backend/windmill-api/openapi.yaml`, `cli/src/commands/schedule/schedule.ts`, `cli/src/utils/resource_folders.ts`, and `https://www.windmill.dev/docs/advanced/local_development.md`:

1. **Workspace path prefix rule**:
   - Every synced script, flow, or schedule must reside under `f/<folder_name>/...` (folder space) or `u/<username>/...` (user space).
   - Every folder under `f/` requires `f/<folder_name>/folder.meta.yaml` (minimum fields: `summary`, `display_name`, `owners`, `extra_perms`) so non-superadmin `wmill sync push` succeeds.
   - Root configuration file `wmill.yaml` sits at the sync directory root (`workflows/windmill/wmill.yaml`). Recommended `wmill.yaml` for Windows compatibility:
     ```yaml
     defaultTs: bun
     includes:
       - f/**
     excludes: []
     codebases: []
     skipVariables: true
     skipResources: true
     skipResourceTypes: true
     skipSecrets: true
     skipScripts: false
     skipFlows: false
     skipApps: true
     skipFolders: false
     includeSchedules: true
     includeTriggers: false
     includeUsers: false
     includeGroups: false
     includeSettings: false
     includeKey: false
     nonDottedPaths: true
     ```

2. **Flows on disk (`f/james_launch/<flow_name>__flow/flow.yaml` or `.flow/flow.yaml`)**:
   - Flows are **directories**, never `<flow_name>.flow.yaml` flat files.
   - When `nonDottedPaths: true` in `wmill.yaml` (default of modern `wmill init` and friendlier to Windows Explorer/tools): directory is `f/james_launch/daily__flow/flow.yaml`.
   - When `nonDottedPaths: false`: directory is `f/james_launch/daily.flow/flow.yaml`.
   - `wmill sync push` throws a format error if `.flow` directories are present when `nonDottedPaths: true` (or vice versa).
   - **Exact OpenFlow `flow.yaml` top-level keys** (`OpenFlow` schema in `openflow.openapi.yaml`):
     - `summary` *(string, required)*: short human title
     - `description` *(string, optional)*: detailed description
     - `value` *(FlowValue object, required)*:
       - `modules` *(array of `FlowModule`, required)*: ordered flow steps
       - `failure_module` *(FlowModule with `id: failure`, optional)*: failure handler (`script` or `rawscript` only; never put `id: failure` inside `modules`)
       - `preprocessor_module` *(FlowModule with `id: preprocessor`, optional)*: input preprocessor (`script` or `rawscript` only)
       - Optional flow-level settings: `same_worker` *(bool)*, `concurrent_limit` *(int)*, `concurrency_time_window_s` *(int)*, `concurrency_key` *(string)*, `on_concurrency_limit` (`queue` | `fail`), `skip_expr` *(string)*, `cache_ttl` *(int)*, `timeout` *(int)*, `priority` *(int)*, `early_return` *(string)*, `flow_env` *(map)*.
     - `schema` *(JSON Schema object, optional)*: e.g. `{"$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object", "properties": {...}, "required": [...]}`
     - `ws_error_handler_muted` *(boolean, optional, default `false`)*
   - **Exact `FlowModule` step keys**:
     - `id` *(string, required, unique identifier with underscores, e.g. `discover_and_stage`)*
     - `summary` *(string, optional)*
     - `value` *(required, discriminated by `type`)*:
       - Path script reference (`type: script`): `path` *(e.g. `f/james_launch/run_daily`)*, `input_transforms` *(map of `{arg: {type: "javascript", expr: "flow_input.x"} | {type: "static", value: ...}}`)*, optional `hash`, `tag_override`, `is_trigger`.
       - Inline script (`type: rawscript`): `language` (`bash` | `python3` | `powershell` | `bun` | ...), `content` *(inline string or quoted `'!inline <step_id>.inline_script.<ext>'`)*, `input_transforms`, optional `lock`, `tag`.
     - Step control keys (optional): `suspend` (`{required_events: 1, timeout: 86400, resume_form: ...}` for approval/suspend gates), `stop_after_if` (`{expr, skip_if_stopped}`), `skip_if` (`{expr}`), `retry` (`{constant: {attempts, seconds}, exponential: {attempts, multiplier, seconds}}`), `timeout`, `continue_on_error`, `cache_ttl`, `sleep`, `mock`.

3. **Scripts on disk (`f/james_launch/<script_name>.<ext>`)**:
   - Code file: `f/james_launch/run_daily.sh` (for `bash`) or `f/james_launch/run_daily.py` (for `python3`).
   - Metadata sidecar: `f/james_launch/run_daily.script.yaml` with keys:
     - `summary` *(string)*
     - `description` *(string)*
     - `lock` *(string or `'!inline f/james_launch/run_daily.script.lock'`)*
     - `kind` (`script` | ` trigger` | `failure` | `command` | `approval`)
     - `schema` *(JSON Schema `draft/2020-12` describing script arguments)*
     - Optional: `language` *(inferred from extension: `.sh` -> `bash`, `.py` -> `python3`, `.ps1` -> `powershell`)*, `tag`, `concurrent_limit`, `concurrency_time_window_s`, `dedicated_worker`, `ws_error_handler_muted`, `no_main_func`.
   - Lockfile sidecar: `f/james_launch/run_daily.script.lock` (empty file for `bash` scripts; pinned requirements for Windmill-managed `python3` scripts; refreshed via `wmill generate-metadata`).

4. **Schedules on disk (`f/james_launch/<schedule_name>.schedule.yaml`)**:
   - File naming: `f/james_launch/weekday_morning.schedule.yaml` (the schedule's Windmill path `f/james_launch/weekday_morning` is derived from the filename, not stored inside the YAML).
   - **Exact `ScheduleFile` keys** (verified in `cli/src/commands/schedule/schedule.ts` and `backend/windmill-api/openapi.yaml`):
     - `schedule` *(string, required)*: **6-field cron expression starting with seconds** (e.g. `"0 0 7 * * 1-5"` for 07:00 weekdays)
     - `timezone` *(string, required)*: IANA timezone (e.g. `"America/Denver"` or `"Etc/UTC"`)
     - `script_path` *(string, required)*: target flow or script path without leading slash (e.g. `"f/james_launch/daily"`)
     - `is_flow` *(boolean, required)*: `true` when `script_path` is a flow, `false` when it is a script
     - `args` *(object, required)*: static input payload passed to the script/flow (e.g. `{}`)
     - `enabled` *(boolean, required)*: `false` by default in version control until explicitly enabled by the user
     - `on_failure` *(string, optional/nullable, `""` in `wmill schedule new` template)*: failure handler script/flow path
     - Optional OpenAPI `NewSchedule`/`EditSchedule` fields accepted by `pushSchedule` spread: `no_flow_overlap` *(boolean)*, `summary` *(string)*, `description` *(string)*, `ws_error_handler_muted` *(boolean)*, `retry` *(Retry object)*, `tag` *(string)*, `on_failure_times`, `on_failure_exact`, `on_recovery`, `on_success`.

### Item 14: Windmill Schedule Cron Format (6 Fields with Leading Seconds)
- Verified at `https://www.windmill.dev/docs/core_concepts/scheduling.md`, `cli/src/commands/schedule/schedule.ts`, and `backend/windmill-api/openapi.yaml`:
  - Windmill uses `croner-rust` with a **mandatory 6-field cron syntax** where field 1 is **seconds**:
    `second (0-59) minute (0-59) hour (0-23) day-of-month (1-31) month (1-12) day-of-week (0-6, 0=Sun)`
  - Standard 5-field Unix cron strings (such as `0 7 * * 1-5`) are invalid in Windmill; weekday 07:00 AM must be written `"0 0 7 * * 1-5"`.

### Item 15: Exact `wmill` Sync Command & Raw-Sync Env Var Check
- **Env var pointing Windmill at a raw-sync folder**: **None exists (`null`)**. Verified against every server/worker env var in `https://www.windmill.dev/docs/core_concepts/environment_variables.md`.
  - Windmill does not watch or read a mounted local directory on `windmill_server` to populate flows/scripts. All workspace definitions live in Postgres (`DATABASE_URL`).
  - Note on similarly named env vars that do **not** sync folders: `WINDMILL_DIR` (defaults to `/tmp/windmill`, worker scratch dir for job execution), `WM_MOCKED_API_FILE` (local script test mock JSON), `WHITELIST_ENVS` (comma-separated worker env var names exposed to job subprocesses), and `ALLOW_PRIVATE_AI_BASE_URLS=true` (needed if Windmill AI steps call a local LLM on `host.docker.internal` / private LAN).
- **Exact `wmill` sync push command** (run from `workflows/windmill/`, non-interactive, including schedules):
  - If `wmill` is installed globally (`npm install -g windmill-cli@1.892.0`) or invoked via `npx`:
    ```bash
    npx --yes windmill-cli@1.892.0 sync push --yes --include-schedules --workspace james-launch --base-url http://127.0.0.1:8000 --token "$WM_TOKEN"
    ```
  - Or inside Docker Compose using a one-shot Node/CLI init container after `windmill_server` passes healthcheck. (`--raw` is now the default behavior of `wmill sync push` and no longer needs to be passed explicitly.)

### Item 16: Minimal Single-Host `docker-compose.yml` Shape for Local Windows (Docker Desktop / WSL2)
Verified against `https://raw.githubusercontent.com/windmill-labs/windmill/main/docker-compose.yml`:
- Upstream `docker-compose.yml` runs 6 services (`db`, `windmill_server`, `windmill_worker`, `windmill_worker_native`, `windmill_extra`, `caddy`).
- For a minimal single-laptop local stack without port-80/25 conflicts on Windows, `caddy`, `windmill_extra`, and `windmill_indexer` can be omitted if `windmill_server` publishes `127.0.0.1:8000:8000` directly (LSP/multiplayer WebSockets are only needed for the in-browser code editor, not for running synced flows/schedules).
- **Minimal verified 4-service local `docker-compose.yml` shape**:
  1. **`db` (`postgres:18`)**:
     - `shm_size: 1g`, `environment: {POSTGRES_PASSWORD: changeme, POSTGRES_DB: windmill}`
     - **Critical Postgres 18 volume path**: `db_data:/var/lib/postgresql` (Postgres 18 requires mounting `/var/lib/postgresql`, **not** `/var/lib/postgresql/data`, or the container exits immediately).
     - `healthcheck`: `["CMD-SHELL", "pg_isready -U postgres -d windmill"]`
  2. **`windmill_server` (`ghcr.io/windmill-labs/windmill:1.891.0`)**:
     - `environment`: `DATABASE_URL=postgres://postgres:changeme@db:5432/windmill?sslmode=disable`, `MODE=server`, `BASE_URL=http://localhost:8000`, `ALLOW_PRIVATE_AI_BASE_URLS=true`
     - `ports`: `["127.0.0.1:8000:8000"]`
     - `depends_on`: `db: {condition: service_healthy}`
     - `volumes`: `worker_logs:/tmp/windmill/logs`
  3. **`windmill_worker` (`ghcr.io/windmill-labs/windmill:1.891.0`)**:
     - `replicas: 1` (single laptop; upstream defaults to 3), `mem_limit: 2048m`
     - `environment`: `DATABASE_URL=postgres://postgres:changeme@db:5432/windmill?sslmode=disable`, `MODE=worker`, `WORKER_GROUP=default`, `DISABLE_NSJAIL=true`, `ALLOW_PRIVATE_AI_BASE_URLS=true`, `WHITELIST_ENVS=JL_DATA_DIR,JL_CONFIG_DIR,JL_LLM_BASE_URL,JL_LLM_MODEL,JL_LLM_API_KEY,JL_OFFLINE`
     - *(Windows Docker Desktop note: avoid `FAVOR_UNSHARE_PID=true` / `privileged: true` unless needed; `DISABLE_NSJAIL=true` is the default and works cleanly inside WSL2 Docker Desktop without nested namespace friction.)*
     - `volumes`:
       - `worker_dependency_cache:/tmp/windmill/cache`
       - `worker_logs:/tmp/windmill/logs`
       - `../../:/workspace/james-job-launch` *(bind-mounts repo so worker bash scripts can run the CLI or hit a host bridge; note that inside Linux worker containers `uv` is not preinstalled in `windmill:1.891.0` unless installed in worker cache/custom Dockerfile or called over HTTP/CLI wrapper)*
  4. **`windmill_worker_native` (`ghcr.io/windmill-labs/windmill:1.891.0`)**:
     - `replicas: 1`, `environment`: `DATABASE_URL=...`, `MODE=worker`, `WORKER_GROUP=native`, `NATIVE_MODE=true`, `SLEEP_QUEUE=200`
     - Handles lightweight flow orchestration steps without consuming the default worker slot.
  - **Alternative native Windows execution**: Windmill also supports running a native Windows worker (`windmill.exe` with `MODE=worker` on the host, documented at `https://www.windmill.dev/docs/misc/windows_workers.md`) pointed at the Dockerized `windmill_server`/`db`, which executes PowerShell/Python directly against James's local Windows filesystem and `uv` environment without Linux container path translation.

---

## 5. Recommended `pyproject.toml` Dependency Block

```toml
[project]
name = "james-job-launch"
version = "0.1.0"
description = "Local-first career transition and job-launch operating system for James Loehr"
requires-python = ">=3.11,<4.0"
dependencies = [
  "langgraph==1.2.24",
  "langgraph-checkpoint==4.3.2",
  "langgraph-checkpoint-sqlite==3.1.3",
  "langchain-core==1.8.5",
  "pydantic==2.14.4",
  "python-docx==1.2.0",
  "httpx==0.29.0",
  "pyyaml==6.0.4",
]

[project.optional-dependencies]
openai-sdk = [
  "openai==3.60.0",
]
dev = [
  "pytest==9.2.0",
]
```
