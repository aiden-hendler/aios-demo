#!/usr/bin/env python3
"""GTD inbox writer — append items to gtd/inbox.md with file locking.

Safely adds items to the GTD inbox from any source (scripts, pipelines,
cron jobs). Uses file locking to prevent corruption from concurrent writes.

Usage:
    # As a module
    from scripts.inbox_writer import capture_to_inbox
    capture_to_inbox("Call Sarah about the proposal", source="manual")

    # From command line
    python scripts/inbox_writer.py "Call Sarah about the proposal"
"""

import sys
import time
from datetime import datetime
from pathlib import Path

# Find workspace root by looking for gtd/ folder
_SCRIPT_DIR = Path(__file__).resolve().parent
_WORKSPACE_ROOT = _SCRIPT_DIR.parent
if not (_WORKSPACE_ROOT / "gtd").is_dir():
    _WORKSPACE_ROOT = _WORKSPACE_ROOT.parent

INBOX_PATH = _WORKSPACE_ROOT / "gtd" / "inbox.md"
EMPTY_MARKER = "_(Empty — inbox is at zero)_"


def _timestamp() -> str:
    """Current timestamp in inbox format."""
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def _write_with_lock(path: Path, content: str, retries: int = 5) -> None:
    """Write content to file using a simple lock file (Windows-compatible)."""
    lock_path = path.with_suffix(".lock")
    for attempt in range(retries):
        try:
            # Atomic lock acquisition via exclusive creation
            lock_path.touch(exist_ok=False)
            try:
                path.write_text(content, encoding="utf-8")
            finally:
                lock_path.unlink(missing_ok=True)
            return
        except FileExistsError:
            time.sleep(0.1 * (attempt + 1))
    # If we can't get the lock, write anyway (rare race condition)
    path.write_text(content, encoding="utf-8")


def capture_to_inbox(item: str, source: str = "manual") -> str:
    """
    Append a single item to gtd/inbox.md with file locking.

    Args:
        item: The text to capture
        source: Source identifier (manual, telegram, claude, voice, meeting)

    Returns:
        The formatted line that was written
    """
    if not INBOX_PATH.exists():
        raise FileNotFoundError(
            f"Inbox not found at {INBOX_PATH} — make sure you're in your workspace root "
            f"and the GTD module is installed (gtd/inbox.md should exist)"
        )

    timestamp = _timestamp()
    line = f"- [{timestamp}] (source:{source}) {item}"

    content = INBOX_PATH.read_text(encoding="utf-8")

    # Remove empty marker if present
    if EMPTY_MARKER in content:
        content = content.replace(EMPTY_MARKER, "").rstrip()

    # Ensure content ends with one newline
    if content and not content.endswith("\n"):
        content += "\n"

    content += line + "\n"

    _write_with_lock(INBOX_PATH, content)
    return line


def capture_batch(items: list, source: str = "manual") -> int:
    """
    Append multiple items to inbox at once.

    Args:
        items: List of item texts to capture
        source: Source identifier

    Returns:
        Number of items written
    """
    for item in items:
        capture_to_inbox(item, source=source)
    return len(items)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        text = " ".join(sys.argv[1:])
        result = capture_to_inbox(text, source="cli")
        print(f"Captured: {result}")
    else:
        sample_items = [
            "Call accountant about Q1 taxes",
            "Research new project management tools",
            "Follow up with Sarah on proposal",
        ]
        count = capture_batch(sample_items, source="demo")
        print(f"Captured {count} items to inbox")
