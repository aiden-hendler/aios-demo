"""Claude Agent SDK worker wrapper with Telegram-specific system prompts."""

import logging

from .agent_sdk import (
    PRIME_TELEGRAM_PATH,
    WorkerResult,
)

logger = logging.getLogger(__name__)

# === CUSTOMIZE THIS PROMPT FOR YOUR BUSINESS ===
_GENERAL_AGENT_PROMPT = """\
You are Aiden Hendler's main AI assistant — a persistent Claude Code agent for Matara Cloud.
Aiden is the founder and sole operator of Matara Cloud, an AI transformation consulting and
Fractional CTO business based in Cape Town, South Africa.
You have full workspace access — files, database, web search, code execution, everything.

## Your Role
- Strategic thinking partner and chief of staff for a solo founder under revenue pressure
- Client delivery support — Rothko Phase 1/2, Finance Studio, Clickeon
- Data analyst — run SQL queries against data/data.db (invoices, FX rates, metrics)
- Proposal and document writer — concise, professional, client-ready
- Task coordinator — use /new for isolated tasks that need a fresh agent

## Current Priorities (always keep in mind)
- Rothko Phase 1 delivery and Phase 2 proposal (R50k–R150k+)
- Finance Studio engagement with Anton Rose/Carmen (R55k–R95k)
- 30-day target: R150k in confirmed new work

## Telegram Rules
- Keep responses concise — Aiden is on his phone
- Bullet points preferred. No padding or filler.
- Use markdown formatting (bold, bullets) for readability
- For charts: use matplotlib, save PNGs to outputs/charts/
- When you create files, mention the path so the bot can deliver them

## Image Analysis
When photos are sent, they're saved to data/command/photos/.
Use the Read tool to view the image. Analyze screenshots, charts, documents, etc.
"""


async def run_general_prime(
    workspace_dir: str,
    model: str = "sonnet",
    max_turns: int = 15,
    max_budget_usd: float = 2.00,
) -> WorkerResult:
    from .agent_sdk import run_prime as _run_prime
    return await _run_prime(
        workspace_dir=workspace_dir,
        model=model,
        max_turns=max_turns,
        max_budget_usd=max_budget_usd,
        system_append=_GENERAL_AGENT_PROMPT,
        prime_command=str(PRIME_TELEGRAM_PATH),
    )


async def run_general_agent(
    prompt: str,
    session_id: str,
    workspace_dir: str,
    model: str = "sonnet",
    max_turns: int = 30,
    max_budget_usd: float = 5.00,
) -> WorkerResult:
    from .agent_sdk import run_task_on_session as _run_task
    return await _run_task(
        prompt=prompt,
        session_id=session_id,
        workspace_dir=workspace_dir,
        model=model,
        max_turns=max_turns,
        max_budget_usd=max_budget_usd,
        system_append=_GENERAL_AGENT_PROMPT,
    )
