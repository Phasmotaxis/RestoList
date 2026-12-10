# Enterprise Information Management System (EIMS) — Project Context Handoff (PCH)

Authored by: Lyra Phasma (@lyraphasma / whinee) and the EIMS Development Team  
Last Updated at: 2026-12-07 22:36 (PST)  
Last Updated by: Devin (SWE-2 Flash Medium) — Documentation generation agent

* * *

## Introduction

EIMS is a multi-tenant restaurant enterprise resource planning (ERP) and reservation platform built for the DCIT 24 Information Management capstone at Cavite State University, serving SuperAdmin governance, Restaurant Client ERP operations, and Customer Diner self-service booking. The system encompasses a native PHP 8.3 backend with a clean-room router and middleware kernel, a dual-driver (MySQL 8.0 / SQLite3) persistence layer, a bitmask RBAC authorization model, an immutable-ledger financial subsystem, a feature-flagged multi-tenant theming engine, and an air-gapped Docker/XAMPP deployment pipeline.

This document serves as the immutable, authoritative handoff artifact across human collaborators, AI sessions, model families, and orchestration environments. It synthesizes operational history, architectural invariants, ratified specifications, empirical test baselines, and incoming requirements from stakeholder interviews, logs, and direct operator decisions.

* * *

## Important (Handoff Governance Rules)

*   **Mandatory Artifact Update:** Every substantive reply or architectural change in chat must be accompanied by an update to this Project Context Handoff, provided as an updated file/artifact for review.
*   **Chronological Audit Log:** The **Audit** section must be updated for every revision, however small. Entries in the **Audit** section must be placed in **descending chronological order** (newest entry at the top).
*   **Zero Deletion Policy:** NEVER delete entries in the **Audit** section, nor is an AI or collaborator allowed to silently remove existing context from this file.
*   **Erroneous Context Quarantine:** Erroneous, deprecated, or superseded context must be relocated to the **Erroneous Context** section with an explicit invalidation date and rationale.
*   **Human-Only Raw Context:** The **Raw Context** section must not be modified by AI chatbots under any circumstances; only human maintainers are authorized to edit or update the **Raw Context** section.
*   **Empirical Verification for Done:** The **Done** section records finished and verified deliverables. When a task from _Project Blockers & Open Tensions_ or an implementation queue is empirically verified (e.g., automated tests passing with `exit code 0`), its active entry is compacted into a 1–2 line summary in **Done**.
*   **Extensible Sections:** Collaborators and AI agents may add new sections to this handoff as long as they are non-redundant and include explicit `_How to write to this section:_` instructions at the top of the section.

* * *

## Audit

_How to write to this section: Prepend new entries at the very top of this list in descending chronological order (`[YYYY-MM-DD HH:MM]`). Never delete or overwrite historical entries._

### [2026-12-09 15:10] — Devin (SWE-2 Flash Medium): Featured Filipino partner restaurant seeds + E2E/paper/package sync

*   **Author:** Devin — L3 Worker 4 on worktree `61-finals-wt-e2e`, branch `feat/l3-e2e-specimens-paper-sync`
*   **Commit / Ref:** pending local commit on `feat/l3-e2e-specimens-paper-sync`
*   **Inputs:** Operator-provided featured-restaurant reference data (six Indang Cavite partners with exact menus/prices), existing seed conventions in `src/database/seeds/` and `src/database/dcit24_resto_erp.sql`, `dev/scripts/py/migrate.py` dual-driver seed ordering, `dev/scripts/sh/package-xampp.sh`, `dev/scripts/py/generate_paper_appendices.py`.
*   **Key Changes:**
    1.  _Seeds:_ Added `src/database/seeds/003_featured_partners.sql` (applied by `just seed`/`migrate.py` for both MySQL and SQLite) seeding six new tenant organizations — KOKOKS, Dos Tres, KripyPapi, Kape & Pandesal, On D Wings, Samgyup sa Farm Fresca Indang — each with floor-plan/inventory/deposit/loyalty feature flags, two dining zones, six dining tables, the exact five-item reference menus (prices stored as integer centavos per schema), and 4–5 approved guest reviews tracking partner ratings (4.6–4.8 averages). Mirrored the identical block as section 23 of `src/database/dcit24_resto_erp.sql` (XAMPP/SQLite-DDL master schema). All pre-existing tenants, eval users (`Password123!`), IDs, and fixtures preserved; verified empirically on a scratch SQLite store (10 tenants, 12 zones, 36 tables, 30 menu items, 27 reviews, zero FK violations).
    2.  _Verification:_ `just doctor` 15/18 OK; `just lint` clean; `just test-unit` 70/70 assertions; `dev/tests/runner.php` integration 41/41; `just test-concurrency` pass (1 winner / 7 clean losers / retry OK); `just test-sabotage` 5/5 gates; `just test-static` 8/8 gates; `just test-smoke` 9/9 against running stack. `just test-chaos` and containerized `test-hardening`/`test-integration` could not run in this worktree because the shared `eims_*` container names/ports are held by the main checkout's live stack (name-conflict, not a code failure); hardening was run via the host-PHP fallback instead (81 pass / 1 pre-existing false-positive on `autoload.php` variable include, unrelated to seeds).
    3.  _Packaging:_ Rebuilt `dist/dcit24-resto-erp-xampp.zip` (221K, integrity verified) via `dev/scripts/sh/package-xampp.sh`; packaged SQL confirmed to contain all six featured tenants.
    4.  _Paper sync:_ Regenerated `paper/appendix/00_index.tex` via `generate_paper_appendices.py` (209 files / 35,768 lines; also refreshed stale `paper/symbola-chars.tex` to match current source unicode usage) and recompiled the XeLaTeX monograph.
    5.  _Compliance:_ Zero ticket numbers; DCIT24 course code only; handle-only attribution; no views/CSS/JS touched (parallel UI overhaul scope preserved); seeds are dialect-agnostic ANSI `REPLACE INTO` matching existing conventions.

### [2026-12-09 14:30] — Devin (SWE-2 Flash Medium): PRD.md and DESIGN.md rewritten for Phasmotaxis Restaurant Reservation UI overhaul

*   **Author:** Devin — Documentation generation agent (operator: Lyra Phasma); L3 Worker 1 on worktree `61-finals-wt-prd`, branch `feat/l3-prd-design-docs`
*   **Commit / Ref:** pending local commit on `feat/l3-prd-design-docs`
*   **Inputs:** Phasmotaxis UI overhaul spec (operator-provided), reference design study at `~/systems/.../Downloads/DCIT24/` (`index.html`, `style.css` ~603 lines, `script.js` ~2483 lines SPA — read-only inspiration), prior `docs/PRD.md`/`docs/DESIGN.md` drafts, `README.md`, `docs/SPECIFICATION.md`.
*   **Key Changes:**
    1.  _PRD rewrite (v2.0.0):_ Rebranded product as **PHASMOTAXIS** (public storefront) / **phasmotaxisflow.** (B2B ERP) with tagline "Lasang Pinoy. Sarap Pinoy. Sama-sama." Three user spaces reframed: B2C Public Storefront & Diner Self-Service, B2B Restaurant Client ERP, Platform SuperAdmin Console. Added §3.5 featured-partner showcase contract — six Indang Cavite restaurants (KOKOKS, Dos Tres, KripyPapi, Kape & Pandesal, On D Wings, Samgyup sa Farm Fresca Indang) with full menu/price/rating tables; existing test tenants (Hiraya Bistro, Katipunan Grill) and eval accounts (`Password123!`) remain compatible. New FRs cover live table-status board, numbered `.digital-menu-list` 86-list, waitlist auto-backfill, inventory/recipe/PO ERP, CSV exports, guest "Find my booking" self-service, deterministic `/api/concierge`, and CSP-safe interactivity (zero inline styles AND zero inline handlers). NFRs updated for strict CSP, WCAG-conscious contrast, air-gapped portability, DPA 2012 pseudonymity.
    2.  _DESIGN rewrite (v2.0.0):_ New Part I "Phasmotaxis Design System" — exact color tokens (`--forest-deep:#172f23`, `--forest-hero:#203c2b`, `--cream-b2c:#fbf8ee`, `--lime:#dff27b`, `--sage-display:#d7e7b6`, gold CTAs, live-table status palette), dual-voice typography (Georgia serif display −1.1px to −1.9px vs Inter UI sans), spacing/radii (3px–30px, 999px pills)/shadows/breakpoints (1050/950/850/760/620/560/520/480px), full component catalog (`.reference-page`, `.ref-header`, `.ref-hero`, `.ref-gallery`, `.ref-booking`, `.ref-about`, `.ref-discover`, `.restaurant`, `.digital-menu-list`, `.modal`, `.guest-chat-panel`, `.login-screen`, `.app-shell`, `.sidebar`, `.topbar`, `.stats`, `.live-table-grid`, `.table-status-summary`, `.settings-layout`, `.toast`), and binding CSP rules. Part II preserves the as-built architecture (request lifecycle, dual-driver persistence, TableAllocator concurrency, security kernel, testing, deployment, module map).
    3.  _Cross-references:_ `README.md` retitled to PHASMOTAXIS with PRD/DESIGN/SPECIFICATION hub links; `docs/SPECIFICATION.md` gained a Companion documents line linking PRD.md and DESIGN.md.
    4.  _Compliance:_ Zero ticket numbers; attribution handles only; course code DCIT 24 (verified the course-code typo scan returns 0 matches); Raw Context section untouched.

### [2026-12-07 22:36] — Devin (SWE-2 Flash Medium): Initial PCH authored; PRD.md and DESIGN.md generated

*   **Author:** Devin — Documentation generation agent (operator: Lyra Phasma)
*   **Commit / Ref:** `N/A` (uncommitted working-tree files; HEAD `313e2cc`)
*   **Inputs:** `README.md`, `docs/SPECIFICATION.md`, `docs/dev/specifications/architecture.md` (ADRs 001–012), `docs/dev/ai/tasks.md`, `docs/CHANGELOG.md`, `AGENTS.md`, `docs/AI-BRIEFING.md` index, and the universal PCH template at `~/systems/.../universal_project_context_handoff_template.md`.
*   **Key Changes:**
    1.  _Documentation triad extension:_ Created `docs/PRD.md` (product requirements: personas, FR/NFR tables, data model, API summary, eval accounts, success metrics) and `docs/DESIGN.md` (as-built architecture: request lifecycle, dual-driver persistence, concurrency model, security kernel, theming, test architecture, deployment topology) as companion artifacts to the existing WHY/WHAT-IS/WHEN triad.
    2.  _Handoff baseline:_ Established this PCH as the cross-session authoritative artifact, recording verified state at HEAD `313e2cc` plus uncommitted theming/CSS working-tree changes.
    3.  _State snapshot:_ Task ledger shows TASK-001 through TASK-022 COMPLETED except TASK-013 (PLANNED). Unreleased changelog carries the CSRF middleware hardening wave and the 24-ticket task-queue rewrite.

* * *

## Raw Context

_(This section is reserved exclusively for human editing. AI agents must never modify, truncate, or rewrite text in this block.)_

*   **Primary Maintainer(s) / Stakeholders:** Lyra Phasma (PM / sole `main` writer), Yani (`orewayani`), arezione, eyaa_b (`eyaaab`), Shiella (`ella-shiella`), zylin (`cesszi`), xxza (`xxzaazxx`), chyi (`adoboenthusiast`)
*   **Target Environments & Infrastructure:**
    *   `[ENV-01]`: Lyra workstation — Fedora Linux (kernel 7.2.15), PHP 8.3 host runtime with SQLite fallback, Docker available
    *   `[ENV-02]`: Docker Compose dev stack — `nginx:1.25-alpine`, `php:8.3-fpm-alpine`, `mysql:8.0`
    *   `[ENV-03]`: Evaluation venue — offline/air-gapped possible; XAMPP/WAMP production zip (`dist/dcit24-resto-erp-xampp.zip`)
*   **Core Repository / Module Map:**
    *   `src/public/` + `src/app/` — application entry, router, middleware, controllers, services, views (PSR-4 `App\` via `src/app/autoload.php`)
    *   `src/database/` — migrations and ordered seeds (incl. `002_eval_users.sql`)
    *   `src/public/assets/` — CSS token system + theme engine + JS (all local, no CDN)
    *   `dev/` — justfile recipes, scripts (sh/py/php), consolidated `dev/tests/` tree
    *   `docs/` — documentation triad + onboarding suite + this handoff
    *   `Paper/` — XeLaTeX capstone monograph (`main.pdf`)
*   **External Dependencies / Boundaries:**
    *   `[EXT-01]`: None at runtime — zero external backend frameworks, zero CDN assets, zero npm packages (clean-room invariant)
    *   `[EXT-02]`: Docker image registry only needed at first build; `pre-cache.sh` removes even that dependency
*   **Foundational Philosophy:** **Unless you see it, don't believe it — every claim of done requires empirical reproduction (exit codes, test counts, container states), and the system must survive live sabotage, offline venues, and database death without human intervention.**

* * *

## Architectural Invariants & Rules

_How to write to this section: List non-negotiable technical, security, and workflow constraints. Number each invariant clearly. If an invariant is overruled, move the old rule to **Erroneous Context** and update the active rule here._

1.  **Source of Truth & State Management:**
    *   The relational database is the single source of truth; the DOM reflects verified server persistence only (no optimistic UI). Git holds code/docs truth; `docs/dev/ai/condom/` orchestration artifacts are gitignored. Financial state lives exclusively in append-only ledgers — balances are computed via `SUM()`, never stored.
2.  **Configuration & Secret Hygiene:**
    *   Generic defaults in tracked files (`.env.example`, `dev/values/`); environment-specific values and secrets in gitignored `.env` overlays. Invite tokens stored hashed only (`org_invites.invite_code_hashed`). No secrets in source, docs, or history.
3.  **Module & API Boundaries:**
    *   Strict layering: `Controllers` orchestrate HTTP, `Services` own domain invariants, `Core` owns infrastructure (DB, Request, Response, Session, ErrorHandler). Views consume semantic CSS classes only — never inline styles, never hardcoded colors. Cross-tenant access is structurally impossible: every query carries `org_id`/`restaurant_id` predicates.
4.  **Privacy, Security & Compliance:**
    *   DPA 2012 / RA 10173 pseudonymity — no legal names or legal-name-derived emails anywhere in repo, docs, seeds, or Git history. Attribution strictly via handles (Lyra Phasma, Yani, arezione, eyaa_b, Shiella, zylin, xxza, chyi). CSRF on every state-changing request, bitmask RBAC, `hash_equals()` token comparison, uniform auth errors, per-email login throttle, CSP `default-src 'self'`, debug routes gated behind `APP_DEBUG`.
5.  **Verification & Definition of Done (No Self-Certification):**
    *   `declare(strict_types=1);` + `php -l` clean on every PHP file before completion. `just test` green (baseline: 41/41 integration, 82/82 hardening), chaos and sabotage harnesses pass, `exit code 0` empirically observed. Pair positive tests with adversarial negative counterparts asserting exact HTTP codes.
6.  **Git & Deployment Governance:**
    *   Non-interactive shell only (`GIT_PAGER=cat`, `CI=true`, no `-i`/pagers). Explicit-path staging only — `git add <file>`, never `-a`/`-A`/`commit -a`. Conventional Commits `type(scope): summary`. Zero ticket numbers in code/commits. **Lyra Phasma is the sole `main` writer**; all other contributors and agents work on `feat/`/`fix/`/`docs/`/`test/`/`agent/` branches via PR. Push only via `~/.config/agent-policy/bin/agent-push`, never raw `git push`. Terminal circuit breaker: halt after 2 consecutive timeouts.
7.  **Documentation & Specification Compilation:**
    *   Documentation triad maintained in lockstep: WHY = `docs/dev/specifications/architecture.md` (ADRs), WHAT IS = `docs/dev/ai/tasks.md` + `docs/dev/specifications/contracts/`, WHEN = `docs/CHANGELOG.md` (Keep a Changelog v1.1.0 + SemVer v2.0.0). `docs/SPECIFICATION.md` is LOCKED for Waves 0–3 — changes require Red Team consensus. This PCH is the cross-session authoritative artifact per its governance rules.

* * *

## Project Blockers & Open Tensions

_How to write to this section: Track active technical blockers, unresolved architectural trade-offs, and pending implementation workstreams. Once a blocker is empirically verified as resolved (`exit code 0`), compact it into a 1–2 line entry in **Done**._

1.  **Extended Domain Entities (TASK-013) (`Phase 5`):**
    *   _Ground Truth / Problem:_ Only PLANNED item in the task ledger; additional schema migrations and domain entities beyond the locked 18–22 table spec are undefined.
    *   _Ratified Direction / Requirement:_ Scope must be defined via `docs/dev/specifications/contracts/domain.contract.md` before implementation; cannot contradict the locked SPECIFICATION without Red Team consensus.
2.  **Uncommitted Theming Working Tree (`CSS/Views`):**
    *   _Ground Truth / Problem:_ `git status` shows modified `header.php`, `footer.php`, `app.css`, `base.css`, `theme-engine.js`, and all four theme files plus a staged deletion of `style.css` — work in progress not yet committed or test-verified in this session.
    *   _Ratified Direction / Requirement:_ Complete or revert the theming refactor, then run `php -l` sweep + `just test` before marking any related work done; stage files explicitly per governance.
3.  **Final Submission Pipeline (`Academics`):**
    *   _Ground Truth / Problem:_ Submission deadline December 18, 2026; 24-ticket queue (TSK-01–TSK-24) covers smoke QA, manual cross-platform QA, UI/UX polish, and final integration/submission — completion status per ticket not yet consolidated in this handoff.
    *   _Ratified Direction / Requirement:_ Retired — the team task queue was removed when the project moved to solo delivery; remaining submission work is tracked in `docs/dev/ai/tasks.md` and requires empirical verification before marking **Done**.

* * *

## Intellectual Sparring & Open Pushbacks (Active)

_How to write to this section: This section records active technical pushbacks and stress-tests raised against unchecked assumptions, hardware/scaling bottlenecks, or philosophical contradictions in newly ingested requirements. Each item must state the **Stakeholder Assumption**, the **Skeptic's Counterpoint**, and the **Proposed Resolution Options**. Once ruled upon, record the decision, update the corresponding specification/invariant, and compact the item under "Resolved Sparring Items"._

### Active Pushbacks Awaiting Verdict

*   _[None yet — raise `S#` items here as requirements or assumptions are stress-tested.]_

### Resolved Sparring Items

*   _[None yet — compact resolved `S#` items here as 1-line summaries.]_

* * *

## Done

_How to write to this section: Record completed, empirically verified (`exit code 0`) milestones in 1–2 concise lines per item. Do not include unverified work._

*   **Foundation & Scaffolding (TASK-001–004):** Repo skeleton, Docker Compose stack, error/diagnostic kernel, and dual-driver `Database` abstraction with `migrate.py`/seed pipeline — verified via `just test`, `just migrate`, `just seed`.
*   **Routing, RBAC & Canonical Routes (TASK-005):** Bitmask RBAC + 13-route dispatch verified by `just screenshot` (13/13 routes pass).
*   **LaTeX Monograph & Asset Pipeline (TASK-006):** `Paper/main.pdf` compiled via XeLaTeX; asset optimization tooling in place.
*   **Failover Chaos Harness (TASK-008):** `test-failover-chaos.sh` proves MySQL kill → SQLite fallback with write persistence.
*   **Stress Seeding & DB Benchmarking (TASK-009):** 100k+ row seeder + < 25 ms query SLA benchmark runner operational.
*   **Accessible Theming Baseline (TASK-010, TASK-022):** Zero-inline-style token system + `lyra`/`hiraya`/`katipunan` themes + cookie/localStorage theme engine (ADR-012); WCAG AAA-grade contrast verified.
*   **Onboarding Documentation Suite:** `AI-BRIEFING.md`, `CODE-MAP.md`, `MODIFICATION-GUIDES.md`, `AI-TOOLING.md` authored and linked from README/AGENTS (groupmate onboarding docs later retired under solo delivery).
*   **Userspace 2 Restaurant ERP (TASK-017):** Full controller/view suite — zones, tables, reservations, waitlist, 86-list, staff RBAC, analytics, review moderation — `just test-integration` 29/29.
*   **Userspace 3 Customer Portal (TASK-018):** Discovery, slot availability, booking flow, menu sync, waitlist portal, reviews, deposits, loyalty, concierge — integration tests 30–38 pass.
*   **Checkout & Dual-LEDGER Settlement (TASK-019):** `completeReservation`, `applyDeposit`, `earnPoints` pipeline — 41/41 integration, 82/82 hardening.
*   **Green Team Round 1 Remediation (TASK-020):** Schema parity (22 tables), topological SQL ordering, cross-driver seeds, ledger overdraw protection, UTC sync, sort allowlists, XAMPP package; Round 2 re-audit clean under 40+ hostile SQLi fuzz vectors.
*   **Diagnostics & Auto-Escalation (TASK-021):** `ensure-docker.sh`, `doctor.sh` (18-point audit), `check-latex.sh`, adaptive `just test` host-PHP fallback, `just fix-docker`/`fix-perms`.
*   **Security Hardening Wave (Unreleased):** Universal `CsrfMiddleware` pre-dispatch, `X-CSRF-Token` header support, CSRF fields on all POST forms, `/diagnostics/sabotage` gated behind `APP_DEBUG`, dead services removed.
*   **PSR-4 Autoloader & Test Consolidation:** `src/app/autoload.php` replaced ~70 manual requires; `dev/tests/` is the single test tree; stale `tests/` mirror and `docker-compose.example.yaml` removed.
*   **Task Queue (retired):** `TEAM-TASK-QUEUE.md` was rewritten as 24 broad outcome-based tickets, then removed when delivery consolidated to a single author.

* * *

## Erroneous Context

_How to write to this section: Never delete invalidated assumptions or superseded decisions from the project history. Move them here with the date they were corrected/invalidated, the original claim, and the authoritative correction._

*   _[None recorded yet — quarantine superseded assumptions here with invalidation dates as they are identified.]_

* * *

## Specification Interviews (Active)

_How to write to this section: Append each Q&A batch below as a new subsection and never edit earlier batches. Stakeholder answers must be pasted **verbatim** under each question (never paraphrase). When a question is resolved, compact it to one line under "Resolved" at the bottom of the batch while keeping the original Q&A text intact._

### Batch 1 (opened 2026-12-07)

*   _[No interview questions recorded yet. Append `Q1.x` items here as stakeholder decisions are captured; keep answers verbatim.]_

**Resolved (Batch 1):**
*   _[None yet.]_

* * *

## Shareable Principles Extract

_How to write to this section: Maintain a sanitized, zero-PII, zero-secret summary of the project's engineering principles and architectural rules that is 100% safe to share with external collaborators, public contributors, or untrusted third-party AI models._

**Philosophy:** Unless you see it, don't believe it — deterministic, empirically verified engineering over self-reported completion, with resilience against sabotage, offline venues, and infrastructure failure as first-class requirements.

*   **Source of Truth:** The database is canonical state; the UI reflects only server-confirmed persistence. Financial truth lives in append-only integer-centavo ledgers. Git and tracked docs hold code/spec truth; orchestration scratch is gitignored.
*   **Generics First, Specifics Second:** Core code is generic by default; environment-specific settings and secrets live exclusively in untracked local overlays.
*   **Append-Only Auditability:** Historical context is preserved; invalidated assumptions are quarantined rather than silently erased. Every mutation writes an immutable audit record.
*   **No Self-Certification:** Task completion requires deterministic automated verification (`exit code 0`, linting, type-checking, chaos/sabotage harnesses, and secret scanning).
*   **Safe Execution Boundaries:** Automated agents commit locally on feature branches; remote pushes and destructive infrastructure mutations require verified backups and explicit human approval.
*   **Reproducibility Over Cleverness:** Every environment, build, and deployment step must be deterministic, documented, and auditable — the entire stack must run air-gapped from pre-cached images.
