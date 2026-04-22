# System: CommandOS

> Telegram bot that puts a full Claude Code agent on your phone — message it from anywhere.

## Architecture

```
Telegram (phone) --> @matara_hq_bot --> aiogram dispatcher --> Orchestrator
                                                                    |
                                              ┌─────────────────────┼──────────────────────┐
                                         General agent         Spawned agents          Commands
                                      (persistent session)   (isolated per topic)   (/new /name /help)
                                              |                     |
                                       Claude Agent SDK --> Claude Code CLI --> Workspace files
```

## Key Files

| File | Purpose |
|------|---------|
| `apps/command/main.py` | Entry point — boot banner, startup checks, polling loop |
| `apps/command/bot.py` | aiogram message handlers (text, voice, photo, commands) |
| `apps/command/orchestrator.py` | Core routing — General vs spawned agents, session management |
| `apps/command/worker.py` | Agent system prompts + SDK wrappers (`_GENERAL_AGENT_PROMPT`) |
| `apps/command/agent_sdk.py` | Claude Agent SDK wrapper — prime, run task, resume session |
| `apps/command/session_manager.py` | Persists agent session IDs to `data/command/agent_sessions.json` |
| `apps/command/config.py` | Loads `.env` — bot token, group ID, model, budget |
| `apps/command/cost_tracker.py` | Appends cost entries to `data/command/costs.jsonl` |
| `apps/command/pdf_generator.py` | Markdown → PDF via xhtml2pdf (no system dependencies) |
| `apps/command/formatting.py` | Markdown → Telegram HTML formatting |
| `.claude/commands/prime-telegram.md` | Short prime for mobile agents (CLAUDE.md + strategy + metrics) |

## How It Works

1. **Message received** → aiogram dispatches to `bot.py` handler
2. **Routing** → General topic = persistent session; spawned topic = isolated session
3. **First message in session** → `run_prime()` reads `prime-telegram.md`, agent primes itself
4. **Subsequent messages** → `run_task_on_session()` resumes existing session ID
5. **Agent runs** → Claude Agent SDK spawns bundled Claude Code CLI subprocess
6. **Response delivered** → formatted as Telegram HTML, chunked if >4096 chars
7. **Cost logged** → appended to `costs.jsonl` for usage tracking

## Configuration

| Variable | Purpose | Required |
|----------|---------|----------|
| `TELEGRAM_BOT_TOKEN` | Bot auth token from @BotFather | Yes |
| `TELEGRAM_GROUP_ID` | Matara HQ group ID (`-1003590016791`) | Yes |
| `OPENAI_API_KEY` | Whisper voice transcription | Voice only |
| `COMMAND_GENERAL_MODEL` | Agent model (default: `sonnet`) | No |
| `COMMAND_GENERAL_MAX_TURNS` | Max turns per message (default: `30`) | No |
| `COMMAND_GENERAL_MAX_BUDGET` | Budget per message in USD (default: `5.00`) | No |

Note: No `ANTHROPIC_API_KEY` needed — Agent SDK uses Claude Code's subscription auth.

## Common Operations

**Start the bot:**
```python
# From workspace root — starts as a detached Windows process
python -c "
import subprocess, os
subprocess.Popen(
    [r'.venv\Scripts\python.exe', '-m', 'apps.command.main'],
    stdout=open('data/command/bot.log', 'w'),
    stderr=subprocess.STDOUT,
    cwd=os.getcwd(),
    creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
)
"
```

**Check if bot is running:**
```powershell
Get-Process python | Select-Object Id, CPU, StartTime
```

**View live logs:**
```bash
tail -f data/command/bot.log
```

**Stop the bot:**
```powershell
Get-Process python | Stop-Process -Force
```

**Telegram commands:**
- `/new` — Spawn a fresh Sonnet agent in a new topic
- `/new opus` — Spawn a fresh Opus agent
- `/name` — Rename topic based on conversation
- `/compact` — Compress context when agent starts forgetting
- `/reset` — Clear session and start fresh
- `/help` — Show command list
- `/reboot` — Restart the bot

**Debug issues:**
- Conflict error → another bot instance is running, kill with `Get-Process python | Stop-Process -Force`
- Agent not responding → check `data/command/bot.log` for SDK errors
- "Prime failed" → check that `prime-telegram.md` references files that exist

## Windows-Specific Notes

These fixes were applied during install (not in the upstream module):

- `fcntl` → `msvcrt` in `cost_tracker.py` and `session_manager.py` (file locking)
- UTF-8 stdout reconfigure in `main.py` (banner rendering)
- `weasyprint` → `xhtml2pdf` in `pdf_generator.py` (no GTK dependency)
- Bot started as `DETACHED_PROCESS` to survive shell exit

## Dependencies

- **Depends on:** ContextOS (CLAUDE.md), `.env` credentials
- **Used by:** Nothing — this is a UI layer over the whole workspace

## History

| Date | Change |
|------|--------|
| 2026-04-22 | Initial install — CommandOS v1, Windows-compatible |
