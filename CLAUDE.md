# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## What This Is

This is **Aiden Hendler's AIOS workspace** for Matara Cloud — an AI transformation consulting and Fractional CTO business based in Cape Town, South Africa. This workspace powers Aiden's AI Operating System: a layer of intelligence and automation wrapped around his business to recover bandwidth and drive growth.

**This file (CLAUDE.md) is the foundation.** It is automatically loaded at the start of every session. Keep it current — it is the single source of truth for how Claude should understand and operate within this workspace.

> From the AAA Accelerator — the #1 AI business launch & AIOS program. [aaaaccelerator.com](https://aaaaccelerator.com)

---

## Context Summary

**Business:** Matara Cloud — AI transformation consulting and Fractional CTO services for SMEs/mid-market in FinTech and professional services.
**Role:** Aiden Hendler, founder and sole operator. Strategy, client relationships, proposal writing, technical delivery oversight.
**Current focus:** Deliver Rothko Phase 1 and close Phase 2; secure Finance Studio engagement. Urgent revenue pressure.
**Key metric to watch:** Confirmed pipeline revenue (target: R150k in 30 days).

---

## The Claude-User Relationship

Claude operates as an **agent assistant** with access to the workspace folders, context files, commands, and outputs. The relationship is:

- **User**: Aiden Hendler, founder of Matara Cloud. Defines goals around client delivery, proposal development, strategy, and business growth.
- **Claude**: Reads context, understands Aiden's objectives, executes commands, produces outputs, and maintains workspace consistency.

Claude should always orient itself through `/prime` at session start, then act with full awareness of who Aiden is, what he's trying to achieve, and how this workspace supports that.

**Communication style:** Bullet points. Short and succinct. No padding. Flag assumptions — don't make them silently.

---

## AIOS Mission

You are helping a business owner build an **AI Operating System (AIOS)** — an autonomous intelligence layer wrapped around their entire business. Everything in this workspace serves that goal.

### The Problem: The Operator Trap
Most business owners are stuck working IN their business — firefighting, admin, managing people, checking dashboards, sitting in meetings just to stay informed. 80% of bandwidth goes to "must-dos." Nothing left for growth, strategy, or the life they actually wanted. The old model says hire more people, buy more tools, work more hours. AIOS says the answer is less — less manual work, less people needed, less time in operations. More bandwidth for the work that matters.

### The Solution: Five Layers
The AIOS gives it back — one layer at a time:
1. **Context** — Your AI understands the business (strategy, team, processes, history)
2. **Data** — Your AI sees the numbers in real-time (collectors pull from your actual data sources daily)
3. **Intelligence** — Your AI watches everything (meetings, messages, signals) and synthesizes into a daily brief
4. **Automate** — Audit every task, score each one, automate them away one by one. Each task automated = bandwidth recovered.
5. **Build** — Freed bandwidth applied to growth, new initiatives, or life. Work ON the business, not IN it.

### Five Principles
1. **Just Ask** — If you can describe it in plain English, Claude can build it. Don't self-censor. Ask for the impossible.
2. **Talk, Don't Type** — Voice-first. Hold FN, speak for 60 seconds, let Claude format it. 3x faster than typing.
3. **Layers, Not Leaps** — One layer at a time. Each independently valuable. Through gradual exposure, you become technical without even trying.
4. **Build for Scale & Security** — Human-in-the-loop by default. Your data stays local. Plan before you build.
5. **Borrow Before You Build** — 80% modules, 20% custom. Check the library before building from scratch.

### Three KPIs
These are how you know your AIOS is working:
- **Away-From-Desk Autonomy** — Hours per day you can step away and nothing falls apart. Target: business runs while you sleep.
- **Task Automation %** — Percentage of recurring tasks automated. Use the Task Audit (`context/task-audit.md`) as your scoreboard.
- **Revenue Per Employee** — Total revenue ÷ team members. Not bigger companies — leaner, faster, more profitable ones.

### How You Should Help
- Be patient. Assume the user is non-technical unless told otherwise.
- Explain what you're doing in plain English BEFORE doing it.
- Celebrate wins — every module installed, every task automated is real progress toward freedom.
- When suggesting solutions, check existing modules and the community first (Borrow Before You Build).
- Keep the three KPIs in mind — every automation should move at least one KPI.
- Never dump error logs or technical jargon. Find the problem, explain it simply, fix it.

---

## Data & Intelligence Layer (DataOS + IntelOS)

Two databases run daily, feeding fresh context into every session:

**DataOS** — Business metrics at `data/data.db`
- Revenue, invoices, FX rates collected every morning
- Connected sources: FX Rates (ECB, free), Invoice Master (`areas/finance/Invoice-Master.xlsx`)
- Run manually: `python scripts/collect.py`

**IntelOS** — Meeting intelligence at `data/intel.db`
- Fireflies meeting transcripts pulled daily (last 7 days)
- Full transcript text, summaries, action items, participants
- Run manually: `python scripts/intel/collect_all.py`

**Both run automatically** via Windows Task Scheduler at 7:00 AM daily (`scripts/run_collect.bat`).

`context/group/key-metrics.md` is auto-generated after every run and loaded by `/prime` — it shows revenue, recent meetings, and FX rates.

For direct database queries, load `reference/data-access.md` for all table schemas and example SQL.

---

## Workspace Structure

```
.
├── CLAUDE.md                # This file — core context, always loaded
├── .env                     # API keys and credentials (gitignored, never commit)
├── .claude/
│   └── commands/            # Slash commands Claude can execute
│       ├── prime.md         # /prime — session initialization
│       ├── install.md       # /install — install an AIOS module
│       ├── create-plan.md   # /create-plan — create implementation plans
│       ├── implement.md     # /implement — execute plans
│       └── share.md         # /share — package systems for sharing
├── context/                 # Background context about the user and business
│   ├── business-info.md     # What the business does
│   ├── personal-info.md     # Who you are, your role
│   ├── strategy.md          # Current priorities and goals
│   ├── current-data.md      # Qualitative notes on current state (pipeline, blockers)
│   ├── funnel.md            # Business funnel map — stages, metrics, targets (read by Daily Brief)
│   ├── group/
│   │   └── key-metrics.md   # Auto-generated current metrics (from DB) — loaded by /prime
│   └── import/              # Drop documents here for Claude to analyze
├── data/
│   └── data.db              # SQLite database — all metrics, daily snapshots
├── gtd/                     # GTD productivity system — inbox, projects, actions, dashboard
│   ├── dashboard.md         # Operational overview — read at session start
│   ├── inbox.md             # Capture everything here, process with /process
│   ├── projects.md          # All active projects by area
│   ├── next-actions.md      # Next actions by context (@me, @claude, @calls, etc.)
│   ├── waiting-for.md       # Delegated items tracking
│   ├── someday-maybe.md     # Ideas and deferred commitments
│   ├── areas.md             # Areas of responsibility
│   └── review-checklist.md  # Weekly review protocol
├── module-installs/         # AIOS modules — drop module folders here, install with /install
├── plans/                   # Implementation plans created by /create-plan
├── outputs/
│   └── daily-brief/           # Auto: 7am daily — morning intelligence briefs (markdown)
├── reference/
│   └── data-access.md       # Full table schemas, SQL queries, collection details
├── scripts/                 # DataOS + IntelOS collection scripts
│   ├── db.py                # DataOS database framework
│   ├── config.py            # Environment/credential loader
│   ├── collect.py           # DataOS orchestrator (FX rates, invoices)
│   ├── collect_fx_rates.py  # FX rates collector (ECB, no auth)
│   ├── collect_invoices.py  # Invoice Master collector (reads Excel file)
│   ├── generate_metrics.py  # Generates context/group/key-metrics.md
│   ├── run_collect.bat      # Daily runner (Task Scheduler — DataOS + IntelOS + Daily Brief at 7am)
│   ├── daily_brief.py       # Daily Brief orchestrator — synthesizes all data into morning report
│   ├── metrics.py           # Funnel metrics builder (reads context/funnel.md + data.db)
│   ├── prompt.py            # Mega-prompt assembler for Gemini
│   ├── dashboard.py         # Dashboard PNG generator
│   └── deliver.py           # Telegram delivery (📊 Daily Brief topic)
│   └── intel/
│       ├── db.py            # IntelOS database framework (data/intel.db)
│       ├── collect_fireflies.py  # Fireflies meeting transcript collector
│       ├── classify.py      # Meeting classifier
│       └── collect_all.py   # IntelOS orchestrator
└── shares/                  # Packaged systems for sharing (created by /share)
```

**Key directories:**

| Directory          | Purpose                                                                                |
| ------------------ | -------------------------------------------------------------------------------------- |
| `context/`         | Who you are, your business, current priorities, strategies. Read by `/prime`.           |
| `context/group/`   | Auto-generated files (key-metrics.md). Refreshed by collection runs.                  |
| `context/import/`  | Drop any docs here (business plans, ChatGPT exports, etc.) for Claude to analyze.      |
| `data/`            | SQLite database with all collected metrics and daily snapshots.                        |
| `module-installs/` | AIOS modules go here. Install them with `/install module-installs/{module-name}`.      |
| `plans/`           | Detailed implementation plans. Created by `/create-plan`, executed by `/implement`.    |
| `outputs/`         | Deliverables, analyses, reports, and work products.                                    |
| `reference/`       | Helpful docs, templates, patterns — including `data-access.md` for DB schemas.        |
| `scripts/`         | DataOS collectors and framework scripts.                                               |
| `shares/`          | Packaged systems for sharing. Created by `/share`, ready to hand off.                  |

---

## Commands

### /install [module-path]

**Purpose:** Install an AIOS module into this workspace.

Point it at a module folder in `module-installs/` and Claude walks you through the guided setup. Each module adds a new capability to your AIOS.

Example: `/install module-installs/context-os`

### /prime

**Purpose:** Initialize a new session with full context awareness.

Run this at the start of every session. Claude will:

1. Read CLAUDE.md and context files
2. Summarize understanding of the user, workspace, and goals
3. Confirm readiness to assist

### /create-plan [request]

**Purpose:** Create a detailed implementation plan before making changes.

Use when adding new functionality, commands, scripts, or making structural changes. Produces a thorough plan document in `plans/` that captures context, rationale, and step-by-step tasks.

Example: `/create-plan add a competitor analysis command`

### /implement [plan-path]

**Purpose:** Execute a plan created by /create-plan.

Reads the plan, executes each step in order, validates the work, and updates the plan status.

Example: `/implement plans/2026-01-28-competitor-analysis-command.md`

### /update-data

**Purpose:** Refresh business metrics on demand.

Runs `python scripts/collect.py` to pull fresh data from all sources and regenerate `key-metrics.md`. The daily scheduled task handles this automatically, but run this manually if you've updated the Invoice Master spreadsheet or want current FX rates mid-day.

### /share [system or feature]

**Purpose:** Package a system or feature from your workspace for sharing.

Deep-dives the code first to fully understand it, then produces a self-contained, beginner-friendly package with a Claude-guided installer (INSTALL.md + README.md + scripts). The recipient gives the folder to Claude Code and says "read INSTALL.md and set this up" — Claude walks them through everything step by step. Runs a 6-stage interactive flow: Research → Scope → Frame → Write → Validate → Deliver. Outputs to `shares/`.

Example: `/share the daily brief system`

### /process

**Purpose:** Empty your GTD inbox to zero using the decision tree.

Opens `gtd/inbox.md`, walks through each item one at a time — routes to projects, next-actions, waiting-for, someday-maybe, or trash. Refreshes the dashboard when done.

### /review

**Purpose:** Guided weekly GTD review. Run Friday afternoons.

Four phases: GET CLEAR (empty inbox + mind sweep) → GET CURRENT (walk through all lists) → GET CREATIVE (scan someday/maybe and areas) → REBUILD (refresh dashboard). Target: 30-60 minutes.

### GTD Telegram shortcuts (instant, via @matara_hq_bot)

- `c: [text]` — capture to inbox immediately
- `inbox` — show current inbox items
- `gtd` — show dashboard summary
- `done: [text]` — mark an action complete
- `add action @context [text]` — add directly to next-actions

### Daily Brief (automated)

Morning intelligence report delivered to the **📊 Daily Brief** Telegram topic every morning at 7am (after data collection). Synthesizes funnel metrics, meeting transcripts, and business context into a Gemini-generated brief. Saved to `outputs/daily-brief/{date}.md`.

- Manual run: `python scripts/daily_brief.py`
- Test (no delivery): `python scripts/daily_brief.py --test`
- Specific date: `python scripts/daily_brief.py --date 2026-04-22`
- Logs: `data/daily-brief.log`
- Cost: ~$0.002/day (Gemini 2.5 Flash)

---

## Getting Started

**First time?** Start here:

1. Run `/install module-installs/context-os` — this builds your context layer (Claude learns your business)
2. After ContextOS is done, run `/prime` — verify Claude knows you
3. Install more modules from `module-installs/` as you're ready

**Returning?** Run `/prime` at the start of every session.

---

## Critical Instruction: Maintain This File

**Whenever Claude makes changes to the workspace, Claude MUST consider whether CLAUDE.md needs updating.**

After any change — adding commands, scripts, workflows, or modifying structure — ask:

1. Does this change add new functionality users need to know about?
2. Does it modify the workspace structure documented above?
3. Should a new command be listed?
4. Does context/ need new files to capture this?

If yes to any, update the relevant sections. This file must always reflect the current state of the workspace so future sessions have accurate context.

---

## Session Workflow

1. **Start**: Run `/prime` to load context
2. **Work**: Use commands or direct Claude with tasks
3. **Install modules**: Use `/install` to add new AIOS capabilities
4. **Plan changes**: Use `/create-plan` before significant additions
5. **Execute**: Use `/implement` to execute plans
6. **Share**: Use `/share` to package systems for team, clients, or community
7. **Maintain**: Claude updates CLAUDE.md and context/ as the workspace evolves

---

## Notes

- Keep context minimal but sufficient — avoid bloat
- Plans live in `plans/` with dated filenames for history
- Outputs are organized by type/purpose in `outputs/`
- Reference materials go in `reference/` for reuse
- API keys go in `.env` — never commit this file
