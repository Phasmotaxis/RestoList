# AI Tooling Guide — Orca + Devin CLI for the EIMS Team


> **Repository hub:** [README.md](../README.md) — the true north for navigating this codebase and its documentation ([full documentation map](../README.md#1-documentation-map)).
> **Purpose**: Step-by-step instructions for the project maintainer on how to (1) get AI coding help via **Devin CLI**, and (2) optionally orchestrate multiple agents in parallel via **Orca**. Written so a first-time user can follow it top to bottom.
>
> **The 10-second version**: install Devin CLI → `devin auth login` → `cd` into the repo → type `devin` → paste the one-liner from [AI-BRIEFING.md](AI-BRIEFING.md) §9 ("Read AGENTS.md, then docs/AI-BRIEFING.md, docs/CODE-MAP.md, and docs/MODIFICATION-GUIDES.md…") followed by your task. The repo's `AGENTS.md` + `CLAUDE.md` + `docs/` teach the agent the project layout automatically — you don't need to explain the codebase.

---

## Part 1 — Devin CLI (do this first)

Devin CLI is a local AI coding agent that runs in your terminal. It reads this repo's `AGENTS.md`/`CLAUDE.md`/`docs/` automatically, so it already knows the rules (strict types, no inline styles, explicit-path git staging, etc.).

### 1.1 Sign up / get access

1. Go to **https://devin.ai** and create an account (sign up with Google/GitHub/email — pick whatever your team uses; ask your team lead which org/workspace to join if you were invited to a team plan).
2. If your team gave you an invite or API key instead, use that — credentials are managed by your team admin, not this repo.

### 1.2 Install Devin CLI (robust, step-by-step)

**Step 0 — prerequisites.** You need: an internet connection, `curl` (Linux/macOS) or PowerShell (Windows), and ~200 MB free disk. Check first:

```bash
# Linux / macOS
curl --version && git --version

# Windows PowerShell
curl.exe --version; git --version
```

**Step 1 — install.**

Linux / macOS:
```bash
curl -fsSL https://cli.devin.ai/install.sh | bash
```

Windows (PowerShell — NOT cmd.exe):
```powershell
irm https://static.devin.ai/cli/setup.ps1 | iex
```

If the script fails or you want a specific version, download the binary manually from the links in `devin --help` output / the Devin docs site, or ask your team lead for the pinned version the team uses.

**Step 2 — make sure `devin` is on your PATH.**

The installer puts the binary at `~/.local/bin/devin` (Linux/macOS) or `%LOCALAPPDATA%\devin\` (Windows). **Restart your terminal** after install, then verify:

```bash
devin --version
which devin        # Linux/macOS — should print a path, not "command not found"
Get-Command devin  # Windows PowerShell equivalent
```

If `devin: command not found`:
- Linux/macOS: add `export PATH="$HOME/.local/bin:$PATH"` to `~/.bashrc` (or `~/.zshrc`), then `source ~/.bashrc`.
- Windows: reopen PowerShell; if still missing, re-run the installer or add the install dir to your user `PATH` in *Settings → Environment Variables*.
- WSL2: install INSIDE Ubuntu (`curl … | bash` in the Ubuntu shell), not in PowerShell — the CLI needs a POSIX environment for full functionality.

**Step 3 — first run.** `cd` into the cloned repo and type `devin`. On first launch it may prompt for auth (see 1.3).

### 1.3 Log in

```bash
devin auth login
```

This opens a browser flow — approve it and you're done. If you're on a headless/SSH machine or the browser doesn't open:

```bash
devin auth login --force-manual-token-flow   # prints a URL + code; paste the token back
```

Check status anytime:
```bash
devin auth status        # shows account + auth state
```

**Auth troubleshooting:**
| Symptom | Fix |
|---|---|
| `devin auth login` hangs | Use `--force-manual-token-flow`; check you're signed into the right account at devin.ai first |
| 401 / permission errors | `devin auth logout && devin auth login`; ask your team admin if your account lacks CLI access |
| Works on one machine, not another | Auth is per-machine — run `devin auth login` on each machine you use |

### 1.4 Put Devin in BYPASS MODE (recommended for this repo)

This project is doc-heavy and agent-friendly — the operator consistently reports frustration with permission prompts on every file edit. **Run Devin in Bypass mode** so it edits/tests without asking each time:

```bash
# Start a session already in bypass mode
devin --permission-mode bypass

# Or inside a running session, type:
/bypass          # aliases: /yolo, /dangerous
# or: /mode bypass
```

What the modes mean:
| Mode | Behavior | When to use |
|---|---|---|
| `/normal` (default) | Asks before writes/exec | unfamiliar repos |
| `/plan` | Proposes plan, no edits until approved | risky/large tasks |
| `/accept-edits` | Auto-approves file edits only | middle ground |
| `/smart` | Auto-approves "safe" ops | middle ground |
| **`/bypass`** | **Approves everything** | **this repo — recommended** |
| `--sandbox` → Autonomous | Bypass-level freedom inside an OS sandbox | want unattended runs with guardrails |

⚠️ Bypass means the agent CAN run any command on your machine. That's fine here (it's a class project repo), but still review `git diff` before committing — bypass removes prompts, not judgment. If you want sandboxed unattended runs instead: `devin --sandbox` (Linux/macOS; needs `bwrap`+`socat`).

### 1.5 Use it on this project

```bash
cd /path/to/RestoList        # the repo root
devin --permission-mode bypass   # recommended: no per-edit prompts (see 1.4)
devin                        # or start normally, then type /bypass inside
```

Or one-shot, no REPL:
```bash
devin --permission-mode bypass -- explain how routing works in this project
devin -p "add a /healthz route that returns JSON"   # single prompt, prints answer, exits
```

**Useful in-session commands:**
| Command | What it does |
|---|---|
| `/help` | List slash commands |
| `/plan` | Agent proposes a plan first, you approve before it edits |
| `/ask` | Read-only Q&A mode — agent can't change files |
| `/normal` `/accept-edits` `/smart` | Permission modes (how much it asks before acting) |
| **`/bypass`** | **No prompts — recommended for this repo** |
| `/clear` | Reset the conversation |
| `@` (in prompt) | Autocomplete to attach files/dirs as context |
| `Ctrl+V` | Paste an image into the prompt |

### 1.6 Recommended workflow with Devin on EIMS

1. `git checkout main && git pull` — always start fresh.
2. Create your branch (`git checkout -b feat/...`).
3. `devin` → switch to `/plan` mode → describe the task → approve the plan → let it edit.
4. When it finishes, **verify yourself**: `php -l` the files it touched, run `just lint` + the relevant `just test-*` recipe. Agents lie about done-ness; exit codes don't.
5. Review `git diff` before committing. Stage explicit paths only.

**Golden prompts that work well here** (the agent has the docs, so be specific about the *what*, not the *where*):
- `"Add a new admin page for editing restaurant business hours. Follow the existing admin module pattern."`
- `"I want to change the Hiraya Bistro theme colors. Update the theme files and check the theming guide."`
- `"Write an integration test for the waitlist auto-backfill in dev/tests/."`

**Cloud mode (optional, heavier tasks):** `devin --cloud` runs the task on a Devin VM instead of your machine — good for long-running work that shouldn't tie up your laptop. Requires the same account. `devin --cloud -r` resumes a past session.

---

## Part 2 — Orca (optional: parallel multi-agent orchestration)

**What Orca is**: a multi-agent orchestrator — an IDE/CLI that manages git worktrees, terminals, and AI agents (Devin, Claude, Codex, etc.) so several agents can work on separate branches at once without stepping on each other.

**⚠️ Binary name warning (Linux)**: on many Linux machines, bare `orca` resolves to the **GNOME screen reader** (`/usr/bin/orca`) — running it starts speech output. This project bans TTS daemons. Use one of these instead:
- `orca-ide` — the production CLI (usually `~/.local/bin/orca-ide`)
- the `ORCA_CLI_COMMAND` env var if Orca started your terminal
- If unsure which binary is the real Orca CLI, ask your team lead or run `which -a orca orca-ide` and pick the one inside `~/.local/bin` or Orca's install dir — **never** `/usr/bin/orca`.

### 2.1 Get Orca

Orca is installed via your team/org — ask your team lead for the installer or org invite link. Once installed:

1. **Verify the install**: run `orca --version` (or `orca-ide --version` on Linux). If "command not found", the installer didn't add it to PATH — re-run the installer or add its bin dir to PATH, then restart your terminal.
2. **First launch**: open Orca, sign in with the account your team lead gave you.
3. **Open this project**: `File → Open Folder` → select the cloned `RestoList` directory. Orca detects the git repo automatically and lists it under your projects.
4. **Sanity check**: run `orca worktree current --json` — it should print your workspace info, not an error.

### 2.2 Core concepts (30 seconds)

- **Worktree** = an Orca-tracked git worktree: its own checkout, terminals, and agent sessions, shown as a card in the UI.
- **Agent** = an AI CLI session (Devin, Claude Code, Codex…) running inside a worktree, either as a chat tab or a terminal.
- **Terminal** = a shell inside a worktree you can send commands to.
- **Mail** = `orchestration send` — how agents message each other without typing into each other's terminals.

### 2.3 Commands you'll actually use

```bash
# See what agents are installed on this machine
orca agent installed --json

# Create a worktree AND start an agent on a task in one shot
orca worktree create --name fix-waitlist-bug --no-parent --agent devin \
    --prompt "Fix the waitlist position bug described in TSK-XXX. Read AGENTS.md and docs/CODE-MAP.md first." --json

# Or: create the worktree, then launch an agent in the CURRENT one
orca agent launch --agent devin --prompt "Review the diff on this branch and report issues" --json

# See running agents
orca agent list --json

# Read what an agent said/did
orca agent read <agent-id> --json

# Message a running agent (never type into its terminal!)
orca orchestration send --to <handle-or-session-id> \
    --subject "Status check" --body "Where are you on the task?" --type question --json

# Terminals
orca terminal list --json
orca terminal read --terminal <handle> --json
orca terminal send --terminal <handle> --text "just test" --enter --json

# Manage worktrees
orca worktree list --json
orca worktree set --worktree active --comment "tests passing, opening PR" --json
orca worktree rm --worktree id:<repoId>::<path> --force --json
```

**Golden rules for Orca:**
- `--json` on everything so output is machine-readable.
- Always address agents by the handle/session ID the launch returned — never guess.
- Use `worktree create --no-parent` for independent tasks; omit `--no-parent`/`--parent-worktree` only for stacked work.
- Agents in separate worktrees can't see each other's uncommitted files — that's the point.
- For the full command reference, run `orca skills get orca-cli` (version-matched guide).

### 2.4 Suggested team workflow

1. **Solo work**: just use Devin CLI (Part 1). Orca optional.
2. **Parallel feature work**: one Orca worktree per ticket → one Devin/Claude agent per worktree → each agent commits on its own branch → you review diffs and open PRs.
3. **"Have another agent review this"**: `orca agent launch --agent devin --prompt "Review branch X vs main; report bugs only."` in a separate worktree.

---

## Part 3 — Repo Rules Your Agent Must Follow (already enforced via AGENTS.md)

Your agent reads `AGENTS.md` automatically, but know these yourself so you can catch agent mistakes:

- Every PHP file starts with `declare(strict_types=1);`
- Zero external frameworks — vanilla PHP 8.3, semantic HTML/CSS only
- **No inline `style="..."`** anywhere; CSS custom properties only
- All SQL via `App\Core\Database::executeQuery()` with bound params; always filter `org_id`/`tenant_id`
- POST forms need `Session::csrfField()`; JS uses `eimsFetch()`
- Git: explicit paths only (`git add src/app/Views/foo.php`), conventional commits (`feat(scope): ...`), never push to `main`, never `git add .`
- Verification: `php -l` + `just test` must exit 0 before claiming done
- **No real names/legal emails** in code/docs (DPA 2012) — handle only
- Push only via the team's push policy; when in doubt, ask before pushing

If your agent violates any of these, correct it — the docs (`docs/CODE-MAP.md`, `docs/MODIFICATION-GUIDES.md`) exist so neither you nor the agent has to guess.

---

## Part 4 — Cheat Sheet

| I want to… | Command |
|---|---|
| Start AI help on this repo (bypass) | `cd <repo> && devin --permission-mode bypass` |
| Start AI help (interactive) | `cd <repo> && devin` then `/bypass` inside |
| One-shot prompt | `devin -p "your task"` |
| Plan before edits | `/plan` inside devin |
| Cloud (remote) session | `devin --cloud` |
| Check auth | `devin auth status` |
| Skip permission prompts | `/bypass` inside devin, or `--permission-mode bypass` at launch |
| List Orca agents | `orca agent list --json` |
| Spawn agent on new branch | `orca worktree create --name task --no-parent --agent devin --prompt "..." --json` |
| Message an agent | `orca orchestration send --to <id> --subject ".." --body ".." --json` |
| Verify my work | `just lint && just test` |
