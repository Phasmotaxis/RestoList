# Start Here, Groupmates — EIMS Quickstart TOC

> **You are here because you just joined the team. This page is your table of contents — follow it top to bottom and you'll be productive in under an hour.** No prior PHP/Docker experience required; the AI agent does the heavy lifting.

---

## The One Thing To Understand First

**This repo is built to be worked on WITH an AI agent.** Every doc, every file header, and `AGENTS.md` are written so an AI (Devin CLI / Orca agents) can navigate and modify the codebase safely. Your job: install the tools once, then describe what you want in plain English. The agent reads the docs and does the rest.

---

## Step 0 — Install Your AI Tools (15 min, do this first)

Follow **[docs/AI-TOOLING.md](AI-TOOLING.md)** exactly:

1. Sign up at **https://devin.ai**
2. Install **Devin CLI** (Linux/macOS: `curl -fsSL https://cli.devin.ai/install.sh | bash` · Windows PowerShell: `irm https://static.devin.ai/cli/setup.ps1 | iex`)
3. `devin auth login`
4. Launch with **bypass mode** so it stops asking permission for every edit: `devin --permission-mode bypass`
5. *(Optional but recommended)* Install **Orca** via your team lead for parallel agent worktrees

Stuck on any step? **Ask your AI agent to walk you through it** — paste it this: *"Read docs/AI-TOOLING.md and help me install Devin CLI step by step."* The guide has troubleshooting tables for every common failure.

---

## Step 1 — Clone & Boot the App (10 min)

```bash
git clone https://github.com/Phasmotaxis/RestoList.git
cd RestoList
cp .env.example .env
just doctor      # checks Docker, ports, PHP — tells you what's missing
just setup && just build && just up
just migrate && just seed
```

Then open **http://localhost:8080** — log in with any eval account (password `Password123!` for all): `manager@hirayabistro.ph` (admin), `foh@cvsu.edu.ph` (front-of-house), `kitchen@cvsu.edu.ph`, `customer@cvsu.edu.ph`, `superadmin@cvsu.edu.ph`.

Per-OS details: [Linux guide](getting-started/linux/installation.md) · [Windows/WSL2 guide](getting-started/windows/installation.md) · [full runbook](GETTING-STARTED.md). No Docker? `just test` auto-falls-back to host PHP + SQLite — that's by design.

---

## Step 2 — Teach Your AI The Repo (30 seconds)

Inside the repo, start your agent and paste **the one-liner** from [AI-BRIEFING.md §9](AI-BRIEFING.md):

```
Read AGENTS.md, then docs/AI-BRIEFING.md, docs/CODE-MAP.md, and docs/MODIFICATION-GUIDES.md in this repo — they explain the full architecture, every file's purpose, and how to modify anything safely. Follow the Golden Git Workflow in docs/TEAM-ONBOARDING-GUIDE.md (feature branch, atomic conventional commits, PR — never commit to main). Then help me with: <YOUR TASK>
```

That's it. The agent now knows: vanilla PHP 8.3, no framework, dual MySQL/SQLite, bitmask RBAC, CSRF everywhere, zero inline styles, the works.

---

## Step 3 — Pick Your Task

| You want to… | Go to |
|---|---|
| See all 24 claimable tasks | [TEAM-TASK-QUEUE.md](TEAM-TASK-QUEUE.md) |
| See tasks grouped by role | [TEAM-ALLOCATION-TASKS.md](TEAM-ALLOCATION-TASKS.md) |
| Understand git workflow, commits, PRs, merge conflicts | [TEAM-ONBOARDING-GUIDE.md](TEAM-ONBOARDING-GUIDE.md) |
| Change a specific thing (page, theme, route, DB, test) | [MODIFICATION-GUIDES.md](MODIFICATION-GUIDES.md) |
| Know where a file lives | [CODE-MAP.md](CODE-MAP.md) |
| Understand WHY the system is built this way | [dev/specifications/architecture.md](dev/specifications/architecture.md) |
| Know what the system must do | [SPECIFICATION.md](SPECIFICATION.md) |
| Demo it to the panel | [DEMO-RUNBOOK.md](DEMO-RUNBOOK.md) |

---

## Step 4 — The Golden Rules (don't skip)

1. **Never commit to `main`.** Feature branch → atomic commits → PR → review. (`docs/TEAM-ONBOARDING-GUIDE.md` Ch. 3)
2. **Stage explicit paths** — `git add src/app/Views/foo.php`, never `git add .`
3. **Verify before claiming done** — `php -l` + `just test` must exit 0
4. **No real names/emails of teammates** anywhere (DPA 2012) — handles only
5. **Update the docs triad** with your change: architecture → `dev/specifications/architecture.md`, contracts → `dev/specifications/contracts/`, releases → `docs/CHANGELOG.md`

---

## TL;DR — The Whole Onboarding In 5 Lines

```bash
# 1. Tools: devin auth login  →  devin --permission-mode bypass
# 2. App:    just doctor && just setup && just build && just up
# 3. Brain:  paste the AI-BRIEFING.md one-liner into devin
# 4. Work:   pick a ticket → branch → agent helps → just test → PR
# 5. Ship:   update CHANGELOG.md → PR → done
```

Welcome to the team. Phasmotaxis! 🫶
