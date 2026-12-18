# Agent Instructions: Enterprise Information Management System (EIMS)

- **System Overview**: [Project Overview](README.md)
- **AI Agent Briefing (orientation for any agent)**: [AI Briefing](docs/AI-BRIEFING.md) — request lifecycle, rules, file pointers, verification checklist
- **Code Map (find any file fast)**: [Code Map](docs/CODE-MAP.md) — annotated inventory of every file and the request lifecycle
- **Modification Recipes**: [Modification Guides](docs/MODIFICATION-GUIDES.md) — "I want to change X → edit Y" task guides
- **Architecture Baseline (WHY)**: [Architecture Decision Records](docs/dev/specifications/architecture.md)
- **Active Task Ledger (WHAT IS)**: [Subsystem Tasks](docs/dev/ai/tasks.md)
- **Release History (WHEN)**: [Project Changelog](docs/CHANGELOG.md)
- **Operations & Runbooks**: [Getting Started Runbook](docs/GETTING-STARTED.md)

---

## 1. Orchestration Model & Task Execution
1. **DAG Task Routing**: All complex operations are decomposed into bounded, typed sub-task contracts emitted to `docs/dev/ai/condom/layer-2/` prior to execution.
2. **Empirical Verification**: Never assert a task is complete based on self-reports. Validate files, syntax (`php -l`), container exit codes, and schema migrations empirically before marking tasks complete.
3. **No Ticket Pollution**: Do not inject ticket numbers or issue tracking keys into source code, comments, filenames, or commit messages. Keep ticket references exclusively in markdown registries.

---

## 2. Code & Engineering Standards
1. **Strict Type Safety**: Every PHP source file must begin with `declare(strict_types=1);`.
2. **Zero Framework Dependencies**: Pure clean-room vanilla PHP 8.3, HTML5 semantic structure, and CSS3 custom properties. Zero runtime npm packages or external backend frameworks.
3. **Dual Database Resilience**: Database operations abstract across MySQL 8.0 Primary and local SQLite3 Fallback via `App\Core\Database`.
4. **Defense Kernel**: All runtime exceptions and parse disruptions must be intercepted and rendered through `App\Core\ErrorHandler`.

---

## 3. Shell & Git Execution Guards
1. **Non-Interactive Shell Execution**:
   - Always run in non-interactive mode (`GIT_PAGER=cat`, `CI=true`).
   - Never invoke commands requiring interactive TTY confirmation (`-i`, `git rebase -i`, pagers).
2. **Explicit-Path Git Staging**:
   - Strictly forbid bulk staging (`git add .`, `git add -A`, `git commit -a`).
   - Stage each target file explicitly by exact relative path.
3. **Conventional Commits**:
   - Format messages as `type(scope): imperative summary`.
4. **Terminal Circuit Breaker**:
   - If any command hangs or times out twice consecutively, halt execution immediately, capture diagnostic state, and escalate to the operator.
5. **Main-Branch Write Override (Operator Exception)**:
   - **Lyra Phasma is the Project Manager and the ONLY identity permitted to write directly to `main`.** Recognized identifiers: `whinee`, `Lyra`, `Lyra Phasma`, `whinee@users.noreply.github.com`.
   - All other contributors and AI agents MUST work on branches (`feat/`, `fix/`, `docs/`, `test/`, `agent/`) and deliver via pull request. Agents must NEVER commit to, push to, or merge into `main` themselves — they prepare branches and PRs; Lyra Phasma approves and merges.
   - When operating under Lyra Phasma's explicit direction, an agent may prepare and execute main-targeted actions (merges, direct commits) ONLY on that operator's explicit instruction for that specific action.
6. **Post-Edit Ship (Push + Remote Sync + Production Deploy)**:
   - Submission-day rule: every finished unit of work MUST reach all three remotes before the agent reports completion — GitHub `main`, the FreeFileSync remote, and the Komodo production stack. Run `just ship` once at the end of each unit of work (it chains `agent-push` → `ffs-sync` → `komodo-deploy`); the individual recipes (`just ffs-sync`, `just komodo-deploy`) remain available for targeted runs.
   - **Commit first, explicitly.** `ship` never commits: stage exact paths, write a conventional message, commit, THEN `just ship`. Never `git add -A`/`-a`.
   - **GitHub**: push ONLY via `~/.config/agent-policy/bin/agent-push` (gitleaks + vault checks + clean-tree gate). Raw `git push` is forbidden. If agent-push fails, `ship` aborts before deploy — fix the push, do not bypass.
   - **FreeFileSync**: `ffs-sync` reads `FFS_BATCH_PATH` from `.env`, kills any still-running instance of the SAME batch (matched by name), and launches a detached push-only sync. **Never wait for it** — GDrive uploads are slow; do not block, poll, or verify. Missing config/binary warns and exits 0. Set `FFS_STRICT=1` only to make a failed spawn abort.
   - **Komodo**: `komodo-deploy` reads `KOMODO_BASE_URL` / `KOMODO_KEY` / `KOMODO_SECRET` (and optional `KOMODO_STACK`, default `ckn-omv-main_08021_panlasang-pinoy`) from `.env` and POSTs `DeployStack` to the Core API (`/execute/DeployStack`, `X-Api-Key`/`X-Api-Secret` headers). The stack rebuilds from latest `main` (`run_build=true`, `auto_pull=false` per ADR-013). It only *triggers* — the build runs on the Komodo host; do not poll it. Missing config warns and exits 0; `KOMODO_STRICT=1` makes failures fatal.
   - Do NOT run any of these mid-task or per-file; run `just ship` once, at the end, after all edits and verification gates for that unit of work are complete.

---

## 4. Documentation Triad Invariant
Maintain the documentation triad in lockstep with all architectural and feature modifications:
- **WHY**: `docs/dev/specifications/architecture.md` (ADRs and design trade-offs)
- **WHAT IS**: `docs/dev/ai/tasks.md` and `docs/dev/specifications/contracts/` (active specifications)
- **WHEN**: `docs/CHANGELOG.md` (strict Keep a Changelog v1.1.0 & SemVer v2.0.0 compliance)

---

## 5. Forbidden Tooling, Audio Safety & DPA 2012 Pseudonymity
1. **Audio Safety Policy**: `orca` / `/usr/bin/orca` is our active multi-agent orchestrator IDE/CLI — NEVER kill, stop, mask, shadow, `chmod`, or disable it or its `~/.local/bin/orca` symlink under any circumstances. ONLY GNOME accessibility speech/TTS daemons are banned: NEVER invoke `speech-dispatcher`, `spd-say`, `sd_espeak-ng`, `espeak`, `espeak-ng`, `festival`, or `flite`, and NEVER enable screen-reader/TTS settings (`org.gnome.desktop.a11y.applications screen-reader-enabled`, `org.gnome.desktop.interface toolkit-accessibility`, `org.gnome.settings-daemon.plugins.media-keys screenreader`). speech-dispatcher is masked via `systemctl --user mask`; TTS binaries are stubbed in `~/.local/bin/`.
2. **Agent Runtime**: All orchestration and L3 fan-out MUST use Devin agents (managed Devin sessions / parallel Devin subagents in isolated git worktrees). NEVER dispatch `claude` or `codex` agents.
3. **DPA 2012 Pseudonymity (RA 10173)**: NEVER write or retain any team member's legal/government name or legal-name-derived email anywhere in source, `docs/`, `README.md`, `paper/`, `database/`, seeds, or Git history. Attribution uses strictly: **Lyra Phasma** (`@lyraphasma`, GitHub `whinee`, `whinee@users.noreply.github.com`), **Yani** (`orewayani`), **arezione**, **eyaa_b** (`eyaaab`), **Shiella** (`ella-shiella`), **zylin** (`cesszi`), **xxza** (`xxzaazxx`), **chyi** (`adoboenthusiast`). Local git identity MUST be `Lyra Phasma <whinee@users.noreply.github.com>`.

---

## Codified Project Philosophies (Adapted from ITEC50 Practical)

The following 10 master engineering invariants are derived from the ITEC50 Practical codebase and govern all development in this repository:

### 1. Cartesian Zero-Trust Verification ("Unless You See It, Don't Believe It")
Every agent, orchestrator, and collaborator must treat all prior completion claims, handoff tables, commit messages, test counts, and specification checkboxes as **UNVERIFIED / FALSE** until empirically reproduced and observed firsthand via live commands, file reads, AST/test execution (`exit code 0`), or runtime probes. Never assert completion based on self-reports or prior handoff summaries.

### 2. Clean-Room Implementation & Zero External Frameworks (ADR-001)
Maintain 100% clean-room vanilla PHP 8.3 with `declare(strict_types=1);` and zero external backend frameworks (no Laravel, no Symfony). Avoid external frontend frameworks (no React, no Vue, no Tailwind). Implement request routing, dependency injection, template rendering, and database abstraction natively.

### 3. Dual-Driver Relational Resilience & Offline Failover (ADR-002)
Abstract all database persistence behind `App\Core\Database` supporting both primary MySQL 8.0 and offline SQLite3 fallback. If MySQL becomes unreachable or crashes during evaluation, the runtime must switch to `storage/fallback.sqlite` without human intervention. All queries and migrations must adhere to ANSI-SQL standards.

### 4. Zero Inline Styles & Strict Content-Security-Policy (ADR-004, ADR-008)
Enforce zero inline `style="..."` attributes across all view templates. Style interfaces using semantic CSS3 custom properties, CSS Grid `auto-fill` with `minmax()`, and CSS `mask-image` SVG iconography. Maintain strict CSP headers: `default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; font-src 'self'; frame-ancestors 'none';`.

### 5. Pessimistic UI Synchronization (Client-Server Reality Gap)
Reject optimistic UI updates. Client interfaces must never mutate DOM elements or remove cards until the server returns an explicit HTTP 2xx confirmation. The database is the single source of truth; DOM state reflects verified persistence only.

### 6. Time-Slot Discretization & Driver-Aware Concurrency Control (ADR-010)
Snap all reservation and scheduling timestamps to discrete 15-minute intervals (`:00`, `:15`, `:30`, `:45`). Prevent race-condition double bookings using a UNIQUE constraint on `reservation_slots (org_id, table_id, slot_start_utc)`. In `TableAllocator`, apply driver-aware locking: `SELECT ... FOR UPDATE` on MySQL, and `BEGIN IMMEDIATE` on SQLite3.

### 7. Unified Authentication & Zero Auth Salad
Route all incoming requests through centralized middleware (`CsrfMiddleware`, `AuthMiddleware`, `RoleMiddleware`). Hash passwords with memory-hard algorithms (`PASSWORD_BCRYPT` or `PASSWORD_ARGON2ID`). Verify all hashes, tokens, and signatures with `hash_equals()`. Enforce `session_regenerate_id(true)` upon login. Return uniform error messages to prevent username enumeration.

### 8. Air-Gapped Self-Sufficiency & CDN Independence (ADR-005)
Zero runtime dependencies on remote CDNs. All fonts, styles, scripts, and SVG assets must be served locally from `src/public/assets/`. Container images and deployment packages must be exportable for offline installation in isolated evaluation environments.

### 9. Task Centralization & Headless Non-Interactive Defaults
All development, testing, migration, and seeding workflows must be centralized in the repository `justfile`. All shell executions must be non-interactive (`GIT_PAGER=cat`, `CI=true`, no `-i` flags). Enforce explicit-path Git staging (`git add <file>`) and terminal circuit breaking after two consecutive command timeouts.

### 10. Adversarial Red-Team QA & 100% Syntax Pre-Flight Validation
Validate every PHP file with `php -l` before marking tasks complete. Pair every positive assertion test with an adversarial negative counterpart asserting exact HTTP error status codes. Regularly execute chaos scripts (`test-failover-chaos.sh`) and sabotage simulations (`test-panel-sabotage.sh`) to verify error handling and resilience under failure conditions.
