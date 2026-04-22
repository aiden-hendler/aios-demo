"""
DataOS — Key Metrics Generator

Reads the database and generates a human-readable key-metrics.md file.
This file is loaded by /prime so Claude always has fresh business data.

Usage:
    python scripts/generate_metrics.py
"""

import sqlite3
from datetime import datetime
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = WORKSPACE_ROOT / "data" / "data.db"
INTEL_DB_PATH = WORKSPACE_ROOT / "data" / "intel.db"
OUTPUT_PATH = WORKSPACE_ROOT / "context" / "group" / "key-metrics.md"


# --- Formatting helpers ---

def fmt_number(value, prefix="", suffix=""):
    if value is None:
        return "No data"
    if isinstance(value, float):
        return f"{prefix}{value:,.0f}{suffix}"
    return f"{prefix}{value:,}{suffix}"


def fmt_currency_zar(value):
    if value is None:
        return "No data"
    return f"R{value:,.0f}"


def fmt_pct(value):
    if value is None:
        return "No data"
    return f"{value:.1f}%"


def query_one(conn, sql):
    try:
        row = conn.execute(sql).fetchone()
        return dict(row) if row else None
    except Exception:
        return None


def query_all(conn, sql):
    try:
        return [dict(r) for r in conn.execute(sql).fetchall()]
    except Exception:
        return []


def table_exists(conn, name):
    r = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (name,)
    ).fetchone()
    return r is not None


# ============================================================
# SECTION GENERATORS
# ============================================================


def section_fx_rates(conn):
    """FX rates — USD to key currencies for Matara Cloud."""
    if not table_exists(conn, "fx_rates"):
        return []
    lines = ["## Exchange Rates (from USD)"]
    lines.append("| Currency | Rate | As Of |")
    lines.append("|----------|------|-------|")
    rows = query_all(conn, """
        SELECT date, currency, rate FROM fx_rates
        WHERE date = (SELECT MAX(date) FROM fx_rates)
        ORDER BY currency
    """)
    for r in rows:
        lines.append(f"| {r['currency']} | {r['rate']:.4f} | {r['date']} |")

    # ZAR callout — most relevant rate for Matara Cloud
    zar = next((r for r in rows if r["currency"] == "ZAR"), None)
    gbp = next((r for r in rows if r["currency"] == "GBP"), None)
    if zar:
        lines.append(f"\n> 1 USD = R{zar['rate']:.2f} ZAR today")
    if zar and gbp:
        zar_per_gbp = zar["rate"] / gbp["rate"]
        lines.append(f"> 1 GBP = R{zar_per_gbp:.2f} ZAR today")

    lines.append("")
    return lines


def section_invoices(conn):
    """Invoice and revenue summary for Matara Cloud."""
    if not table_exists(conn, "invoices") or not table_exists(conn, "finance_summary"):
        return []

    lines = ["## Revenue & Invoices"]

    # Latest summary
    summary = query_one(conn, """
        SELECT * FROM finance_summary ORDER BY date DESC LIMIT 1
    """)
    if summary:
        lines.append(f"| Metric | Value | As Of |")
        lines.append(f"|--------|-------|-------|")
        lines.append(f"| Total invoiced | {fmt_currency_zar(summary['total_invoiced_zar'])} | {summary['date']} |")
        lines.append(f"| Total paid | {fmt_currency_zar(summary['total_paid_zar'])} | {summary['date']} |")
        lines.append(f"| Outstanding | {fmt_currency_zar(summary['total_outstanding_zar'])} | {summary['date']} |")
        lines.append(f"| Invoices raised | {summary['invoice_count']} | {summary['date']} |")
        lines.append(f"| Paid invoices | {summary['paid_count']} | {summary['date']} |")

    lines.append("")

    # Invoice detail
    invoices = query_all(conn, """
        SELECT invoice_num, date, client, description, amount_zar, status, paid_date
        FROM invoices ORDER BY date DESC
    """)
    if invoices:
        lines.append("### Invoice Detail")
        lines.append("| Invoice | Date | Client | Description | Amount | Status |")
        lines.append("|---------|------|--------|-------------|--------|--------|")
        for inv in invoices:
            lines.append(
                f"| {inv['invoice_num']} | {inv['date']} | {inv['client']} "
                f"| {inv['description']} | {fmt_currency_zar(inv['amount_zar'])} | {inv['status']} |"
            )

    lines.append("")
    return lines


def section_meetings(conn):
    """Recent meetings from IntelOS (data/intel.db)."""
    if not INTEL_DB_PATH.exists():
        return []
    try:
        import json as _json
        iconn = sqlite3.connect(str(INTEL_DB_PATH))
        iconn.row_factory = sqlite3.Row
        rows = iconn.execute(
            "SELECT title, date, duration_minutes, call_type, participants, summary "
            "FROM meetings ORDER BY date DESC LIMIT 10"
        ).fetchall()
        total = iconn.execute("SELECT COUNT(*) FROM meetings").fetchone()[0]
        iconn.close()
    except Exception:
        return []

    if not rows:
        return []

    lines = [f"## Recent Meetings (IntelOS — {total} total)"]
    lines.append("| Date | Meeting | Duration | With |")
    lines.append("|------|---------|----------|------|")
    for r in rows:
        title = r["title"] or "Untitled"
        date = r["date"] or "—"
        duration = f"{r['duration_minutes']} min" if r["duration_minutes"] else "—"
        try:
            parts = _json.loads(r["participants"] or "[]")
            names = [p.get("name") or p.get("email", "?") for p in parts
                     if not (p.get("email", "").endswith("gmail.com") and p.get("name", "").lower().startswith("aiden"))]
            who = ", ".join(names[:3]) if names else "—"
        except Exception:
            who = "—"
        lines.append(f"| {date} | {title} | {duration} | {who} |")

    lines.append("")
    return lines


# ============================================================
# MAIN GENERATOR
# ============================================================

SECTIONS = [
    section_invoices,
    section_meetings,
    section_fx_rates,
]


def generate(conn):
    today = datetime.now().strftime("%Y-%m-%d")
    lines = [
        "# Key Metrics",
        "",
        f"> Auto-generated from database. Last updated: {today}",
        f"> Source: `data/data.db` | Regenerate: `python scripts/generate_metrics.py`",
        "",
    ]

    for section_fn in SECTIONS:
        try:
            section_lines = section_fn(conn)
            if section_lines:
                lines.extend(section_lines)
        except Exception as e:
            lines.append(f"<!-- Error in {section_fn.__name__}: {e} -->")
            lines.append("")

    # Data freshness
    lines.append("## Data Freshness")
    lines.append("| Source | Latest Record | Status |")
    lines.append("|--------|---------------|--------|")

    tables = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' "
        "AND name != 'collection_log' AND name NOT LIKE 'sqlite_%' "
        "ORDER BY name"
    ).fetchall()

    for t in tables:
        name = t["name"]
        try:
            row = conn.execute(f"SELECT MAX(date) as d FROM {name}").fetchone()
            if row and row["d"]:
                lines.append(f"| {name} | {row['d']} | Connected |")
            else:
                lines.append(f"| {name} | — | Empty |")
        except Exception:
            lines.append(f"| {name} | — | No date column |")

    lines.append("")
    return "\n".join(lines)


def main():
    if not DB_PATH.exists():
        print(f"Database not found at {DB_PATH}")
        print("Run collection first: python scripts/collect.py")
        return

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    content = generate(conn)
    conn.close()

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(content, encoding="utf-8")
    print(f"Key metrics written to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
