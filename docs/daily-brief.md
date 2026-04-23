# System: Daily Brief

> AI-generated morning intelligence report delivered to Telegram every day at 7am.

## Architecture

```
data.db + intel.db + context files
        ↓
  metrics.py  prompt.py
        ↓
  daily_brief.py  →  Gemini 2.5 Flash  →  brief text
        ↓                                       ↓
  dashboard.py (PNG)              deliver.py (Telegram)
        ↓                                       ↓
  outputs/daily-brief/{date}.md     📊 Daily Brief topic
```

## Key Files

| File | Purpose |
|------|---------|
| `scripts/daily_brief.py` | Main orchestrator — runs the full pipeline |
| `scripts/metrics.py` | Reads `context/funnel.md`, queries DB for metric values + 7-day averages |
| `scripts/prompt.py` | Assembles mega-prompt: context + metrics + meetings + Slack |
| `scripts/dashboard.py` | Generates dark-theme funnel dashboard PNG via matplotlib |
| `scripts/deliver.py` | Sends image + messages to Telegram forum topic via aiogram |
| `context/funnel.md` | Business funnel map — stages, DB table mappings, monthly targets |
| `data/daily-brief-topic.json` | Cached Telegram topic ID (auto-created on first delivery) |

## How It Works

1. `daily_brief.py` connects to `data/data.db` and reads `context/funnel.md`
2. `metrics.py` queries each funnel metric — today's value + 7-day average
3. `prompt.py` loads business context files + meeting transcripts from `data/intel.db`
4. Assembles a mega-prompt (~7-8k tokens) and calls Gemini 2.5 Flash
5. `dashboard.py` renders a dark-theme PNG showing funnel metrics vs averages
6. Brief saved to `outputs/daily-brief/{date}.md`
7. `deliver.py` sends image + 2 HTML messages to the 📊 Daily Brief Telegram topic

## Configuration

| Variable | Purpose | Required |
|----------|---------|----------|
| `GEMINI_API_KEY` | Gemini API for brief synthesis | Yes |
| `TELEGRAM_BOT_TOKEN` | Bot token from CommandOS | Yes |
| `TELEGRAM_GROUP_ID` | Telegram group to deliver to | Yes |
| `TELEGRAM_DAILY_BRIEF_TOPIC_ID` | Cached topic ID (30) | Auto-set |
| `BRIEF_PRESET` | Report style: `solo`, `small_team`, `agency` | Yes (solo) |
| `BRIEF_MODEL` | Gemini model override | No (gemini-2.5-flash) |

## Common Operations

**Manual run (full delivery):**
```bash
cd C:\Users\Aiden\projects\AIOS-demo
.venv\Scripts\python scripts\daily_brief.py
```

**Test run (no Telegram delivery):**
```bash
.venv\Scripts\python scripts\daily_brief.py --test
```

**Specific date:**
```bash
.venv\Scripts\python scripts\daily_brief.py --date 2026-04-22
```

**Check logs:**
```
data\daily-brief.log
```

**Update funnel stages:** Edit `context/funnel.md` — changes take effect on next run.

**Common issues:**
- Brief not arriving → check `data/daily-brief.log` and verify Telegram bot is group admin
- Empty dashboard → no `finance_summary` data for target date; script falls back to latest available
- Windows encoding error → fixed in install (cp1252 + emoji handling)

## Dependencies

- **Depends on:** DataOS (`data/data.db`, `scripts/db.py`), IntelOS (`data/intel.db`), CommandOS (Telegram bot + group)
- **Used by:** Nothing yet — standalone daily delivery

## History

| Date | Change |
|------|--------|
| 2026-04-23 | Initial installation — solo preset, Pipeline + Revenue funnel stages |
