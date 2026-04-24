# Prime

> Read the context files and summarize your understanding of this workspace.

## Read

./context
- `HISTORY.md` — Workspace changelog (what was built, when, and by whom)
- `docs/_index.md` — Documentation routing index (find docs for any system here)
- `context/group/key-metrics.md` — Current business metrics (auto-generated from database daily)

## On-Demand Loading

These files are NOT read during /prime but should be loaded when a task requires deeper analysis:

- `reference/data-access.md` — Full table schemas, SQL query examples, collection scripts. Load when asked to query or analyse business data.
- `outputs/daily-brief/` — Recent morning intelligence briefs. Load the latest one for context on recent business state, meeting highlights, and action items.
- `gtd/dashboard.md` — GTD operational overview. Load when asked about tasks, projects, or priorities. Mention inbox item count and any flagged items in the session summary.
- `gtd/next-actions.md` — Full next actions list by context. Load when helping choose what to work on.

## Summary

After reading, provide:

1. A brief summary of who I am, what this workspace is for and what your role is
2. Your understanding of the workspace structure and the purpose of each section/file
3. What commands are available
4. A summary of my/our current strategies and priorities
5. **Data status** — Review key-metrics.md. Report the current revenue, outstanding invoices, and FX rates. Flag anything stale (>2 days old). Note that you can run live SQL queries against `data/data.db` for deeper analysis.
6. Confirmation you're ready to help me with pursuing these goals through use of this workspace
