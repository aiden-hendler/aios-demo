# System: ProductivityOS (GTD)

> Getting Things Done system — markdown-based task, project, and inbox management.

## Architecture

```
Inbox capture (Claude Code / Telegram bot)
        ↓
  gtd/inbox.md
        ↓
  /process (decision tree)
        ↓
  ┌─────────────────────────────────────┐
  │  gtd/projects.md  (2+ step outcomes) │
  │  gtd/next-actions.md (by context)    │
  │  gtd/waiting-for.md (delegated)      │
  │  gtd/someday-maybe.md (deferred)     │
  └─────────────────────────────────────┘
        ↓
  scripts/refresh_dashboard.py
        ↓
  gtd/dashboard.md (operational overview)
```

## Key Files

| File | Purpose |
|------|---------|
| `gtd/dashboard.md` | Operational hub — project counts, flagged items, waiting-for |
| `gtd/inbox.md` | Raw capture bucket — everything goes here first |
| `gtd/projects.md` | All active projects by area (Main Business / Side Projects / Personal) |
| `gtd/next-actions.md` | Next actions by context (@me, @claude, @calls, @team, @errands, @think, @record) |
| `gtd/waiting-for.md` | Delegated items tracking with age calculation |
| `gtd/someday-maybe.md` | Deferred ideas and backlog |
| `gtd/areas.md` | Areas of responsibility — standards to maintain |
| `gtd/review-checklist.md` | Weekly review protocol and trigger lists |
| `scripts/refresh_dashboard.py` | Recomputes dashboard counts from source files |
| `scripts/inbox_writer.py` | Appends items to inbox safely (Windows-compatible locking) |
| `apps/command/gtd_handler.py` | Telegram fast-path GTD shortcuts (no agent needed) |
| `reference/gtd-methodology.md` | GTD methodology deep-dive reference |

## Commands

| Command    | Purpose                                                                  |
| ---------- | ------------------------------------------------------------------------ |
| `/process` | Empty inbox to zero using decision tree — routes each item interactively |
| `/review`  | Guided weekly review — GET CLEAR → GET CURRENT → GET CREATIVE → REBUILD  |

## Telegram Shortcuts (instant, no agent spin-up)

| Message                  | Action                                     |
| ------------------------ | ------------------------------------------ |
| `c: [text]`              | Capture to inbox immediately               |
| `inbox`                  | Show current inbox items                   |
| `gtd`                    | Show dashboard summary                     |
| `done: [text fragment]`  | Mark matching action complete              |
| `add action @ctx [text]` | Add directly to next-actions under context |

## How It Works

1. **Capture** — anything on your mind goes to `gtd/inbox.md` (Claude Code, Telegram, or directly)
2. **Process** — run `/process` to walk the decision tree for each item
3. **Act** — open `gtd/next-actions.md`, pick your context, start working
4. **Review** — run `/review` weekly (Friday) to keep everything current

## Context Tags

- `@me` — decisions, approvals, creative work only you can do
- `@claude` — work to do in Claude Code
- `@calls` — phone/video calls
- `@team` — items for specific people (note who)
- `@errands` — physical, in-person
- `@think` — brainstorming, strategy, reflection
- `@record` — things to write up or document

## Common Operations

**Run the dashboard refresh manually:**
```bash
.venv\Scripts\python scripts\refresh_dashboard.py
```

**Capture via command line:**
```bash
.venv\Scripts\python scripts\inbox_writer.py "Your item text"
```

**Mark an action done (from Telegram):**
```
done: Oliver bank transfer
```

## Dependencies

- **Depends on:** Nothing (standalone markdown system)
- **Used by:** Daily Brief (future — GTD status in morning report), CommandOS (Telegram shortcuts)

## History

| Date | Change |
|------|--------|
| 2026-04-23 | Initial installation — Recommended preset, first brain dump processed (4 projects, 6 actions, 1 waiting-for) |
