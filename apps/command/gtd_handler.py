"""GTD fast-path handler for the Telegram bot.

Handles common GTD actions directly (no CC agent needed) for instant responses:
  capture / c: [text]    → add to inbox
  inbox                  → show current inbox
  gtd / dashboard        → show GTD dashboard summary
  done: [action]         → mark action complete in next-actions.md
  add action @ctx [text] → add directly to next-actions.md

Falls back to None for anything that doesn't match a GTD pattern,
so the caller can route to the CC agent instead.
"""

import re
import sys
from datetime import datetime
from pathlib import Path

# Workspace root — two levels up from apps/command/
_HERE = Path(__file__).resolve().parent
WORKSPACE_ROOT = _HERE.parent.parent

GTD_DIR = WORKSPACE_ROOT / "gtd"
SCRIPTS_DIR = WORKSPACE_ROOT / "scripts"


# ── Pattern detection ────────────────────────────────────────────────────────

# Patterns that trigger fast-path GTD handling
_CAPTURE_RE = re.compile(r"^(?:capture|cap|c):\s*(.+)", re.IGNORECASE | re.DOTALL)
_INBOX_RE = re.compile(r"^inbox$", re.IGNORECASE)
_DASHBOARD_RE = re.compile(r"^(?:gtd|dashboard|plate|status)$", re.IGNORECASE)
_DONE_RE = re.compile(r"^done:\s*(.+)", re.IGNORECASE | re.DOTALL)
_ADD_ACTION_RE = re.compile(
    r"^add\s+action\s+(@\w+)\s+(.+)", re.IGNORECASE | re.DOTALL
)


def is_gtd_command(text: str) -> bool:
    """Return True if text looks like a GTD fast-path command."""
    t = text.strip()
    return bool(
        _CAPTURE_RE.match(t)
        or _INBOX_RE.match(t)
        or _DASHBOARD_RE.match(t)
        or _DONE_RE.match(t)
        or _ADD_ACTION_RE.match(t)
    )


# ── Handlers ─────────────────────────────────────────────────────────────────

def handle_gtd_command(text: str) -> str:
    """Process a GTD fast-path command and return the reply text.

    Returns a string to send back to the user.
    """
    t = text.strip()

    m = _CAPTURE_RE.match(t)
    if m:
        return _handle_capture(m.group(1).strip())

    if _INBOX_RE.match(t):
        return _handle_inbox()

    if _DASHBOARD_RE.match(t):
        return _handle_dashboard()

    m = _DONE_RE.match(t)
    if m:
        return _handle_done(m.group(1).strip())

    m = _ADD_ACTION_RE.match(t)
    if m:
        return _handle_add_action(m.group(1).strip(), m.group(2).strip())

    return "Unrecognized GTD command."


# ── Capture ──────────────────────────────────────────────────────────────────

def _handle_capture(item: str) -> str:
    """Add an item to gtd/inbox.md via inbox_writer."""
    try:
        # Add scripts dir to path so inbox_writer can find workspace root
        if str(SCRIPTS_DIR) not in sys.path:
            sys.path.insert(0, str(SCRIPTS_DIR))

        from inbox_writer import capture_to_inbox
        line = capture_to_inbox(item, source="telegram")
        return f"✅ Captured to inbox:\n_{item}_"
    except Exception as e:
        return f"⚠️ Capture failed: {e}"


# ── Inbox ─────────────────────────────────────────────────────────────────────

def _handle_inbox() -> str:
    """Show current inbox contents."""
    inbox_path = GTD_DIR / "inbox.md"
    if not inbox_path.exists():
        return "⚠️ GTD inbox not found. Is ProductivityOS installed?"

    content = inbox_path.read_text(encoding="utf-8")
    lines = [
        l for l in content.splitlines()
        if l.strip() and not l.startswith("#") and not l.startswith(">") and not l.startswith("_(")
    ]

    if not lines:
        return "📥 Inbox is at zero — nothing to process."

    items = "\n".join(f"• {l.lstrip('- ').strip()}" for l in lines)
    return f"📥 <b>Inbox ({len(lines)} items)</b>\n\n{items}\n\nRun /process in Claude Code to clear it."


# ── Dashboard ─────────────────────────────────────────────────────────────────

def _handle_dashboard() -> str:
    """Show a compact GTD dashboard summary."""
    dash_path = GTD_DIR / "dashboard.md"
    if not dash_path.exists():
        return "⚠️ GTD dashboard not found. Is ProductivityOS installed?"

    content = dash_path.read_text(encoding="utf-8")

    # Extract the header summary line
    summary = ""
    for line in content.splitlines():
        if "**Projects:**" in line:
            summary = line.strip().lstrip(">").strip()
            break

    # Extract flagged/urgent section
    flagged = _extract_section(content, "## Flagged / Urgent")

    # Extract active projects section
    projects = _extract_section(content, "## Active Projects by Area")

    # Extract waiting for
    waiting = _extract_section(content, "## Waiting For (Active)")

    # Build reply
    parts = [f"<b>📊 GTD Dashboard</b>\n{summary}"]

    if flagged and "Nothing flagged" not in flagged:
        parts.append(f"\n🚨 <b>Flagged</b>\n{_trim_section(flagged)}")

    if projects and "No active projects" not in projects:
        parts.append(f"\n📁 <b>Projects</b>\n{_trim_section(projects)}")

    if waiting and "Nothing delegated" not in waiting:
        parts.append(f"\n⏳ <b>Waiting For</b>\n{_trim_section(waiting)}")

    return "\n".join(parts)


def _extract_section(content: str, header: str) -> str:
    """Extract the text under a markdown ## header."""
    lines = content.splitlines()
    in_section = False
    result = []
    for line in lines:
        if line.strip() == header:
            in_section = True
            continue
        if in_section:
            if line.startswith("## ") or line.strip() == "---":
                break
            result.append(line)
    return "\n".join(result).strip()


def _trim_section(text: str, max_lines: int = 8) -> str:
    """Trim a section to max_lines, adding ellipsis if truncated."""
    lines = [l for l in text.splitlines() if l.strip()]
    if len(lines) <= max_lines:
        return "\n".join(lines)
    return "\n".join(lines[:max_lines]) + f"\n_...and {len(lines) - max_lines} more_"


# ── Done ─────────────────────────────────────────────────────────────────────

def _handle_done(action_fragment: str) -> str:
    """Mark an action as complete in next-actions.md.

    Searches for lines containing the fragment and marks the first match
    as done (- [ ] → - [x]).
    """
    actions_path = GTD_DIR / "next-actions.md"
    if not actions_path.exists():
        return "⚠️ next-actions.md not found."

    content = actions_path.read_text(encoding="utf-8")
    lines = content.splitlines()
    matched_idx = None
    matched_line = None

    fragment_lower = action_fragment.lower()
    for i, line in enumerate(lines):
        if "- [ ]" in line and fragment_lower in line.lower():
            matched_idx = i
            matched_line = line
            break

    if matched_idx is None:
        return (
            f"⚠️ No open action found matching: _{action_fragment}_\n\n"
            "Try a few words from the action text."
        )

    # Mark it done
    lines[matched_idx] = line.replace("- [ ]", "- [x]", 1)
    actions_path.write_text("\n".join(lines), encoding="utf-8")

    # Refresh dashboard
    _refresh_dashboard_silent()

    return f"✅ Marked done:\n~~{matched_line.strip().lstrip('- [ ]').strip()}~~"


# ── Add Action ────────────────────────────────────────────────────────────────

def _handle_add_action(context: str, action_text: str) -> str:
    """Add an action directly to next-actions.md under the given context."""
    actions_path = GTD_DIR / "next-actions.md"
    if not actions_path.exists():
        return "⚠️ next-actions.md not found."

    content = actions_path.read_text(encoding="utf-8")
    lines = content.splitlines()

    # Find the context section header
    ctx_normalized = context.lower()
    insert_after = None
    for i, line in enumerate(lines):
        if line.strip().lower() == f"### {ctx_normalized}":
            insert_after = i
            break

    if insert_after is None:
        return (
            f"⚠️ Context {context} not found.\n"
            "Valid contexts: @me, @claude, @calls, @team, @errands, @think, @record"
        )

    # Find the right place to insert (after context header, before next header or blank)
    insert_at = insert_after + 1
    while insert_at < len(lines):
        line = lines[insert_at]
        if line.startswith("### ") or line.startswith("---") or line.startswith("## "):
            break
        if line.strip().startswith("_(No actions"):
            # Replace the placeholder
            lines[insert_at] = f"- [ ] {action_text}"
            actions_path.write_text("\n".join(lines), encoding="utf-8")
            _refresh_dashboard_silent()
            return f"✅ Added to {context}:\n_{action_text}_"
        insert_at += 1

    # Insert before the next section
    lines.insert(insert_at, f"- [ ] {action_text}")
    actions_path.write_text("\n".join(lines), encoding="utf-8")
    _refresh_dashboard_silent()
    return f"✅ Added to {context}:\n_{action_text}_"


# ── Helpers ───────────────────────────────────────────────────────────────────

def _refresh_dashboard_silent() -> None:
    """Refresh dashboard without raising exceptions."""
    try:
        refresh_path = SCRIPTS_DIR / "refresh_dashboard.py"
        if refresh_path.exists():
            import importlib.util
            spec = importlib.util.spec_from_file_location("refresh_dashboard", refresh_path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            mod.refresh_dashboard(WORKSPACE_ROOT)
    except Exception:
        pass
