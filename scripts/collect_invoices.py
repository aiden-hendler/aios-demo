"""
DataOS — Invoice Master Collector

Reads the local Invoice-Master.xlsx file and loads all invoices into the database.
Also writes a daily financial summary snapshot (total invoiced, paid, outstanding).

No API key needed — reads directly from the local Excel file.

Tables created:
    invoices         — one row per invoice (upserts on invoice number)
    finance_summary  — daily snapshot of financial totals
"""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

try:
    import openpyxl
except ImportError:
    raise ImportError("Missing 'openpyxl' — run: pip install openpyxl")

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
# XLSX_PATH = WORKSPACE_ROOT / "areas" / "finance" / "Invoice-Master.xlsx"
XLSX_PATH = Path(r"C:\Users\Aiden\projects\AAA\Admin\Invoicing\Invoice-Master.xlsx")


def collect():
    """Read Invoice-Master.xlsx and return all invoice data."""
    if not XLSX_PATH.exists():
        return {
            "source": "invoices",
            "status": "skipped",
            "reason": f"Invoice-Master.xlsx not found at {XLSX_PATH}"
        }

    try:
        wb = openpyxl.load_workbook(str(XLSX_PATH), data_only=True)
        ws = wb["Invoices"]

        invoices = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            # Skip empty rows
            if not row[0]:
                continue

            invoice_num, date, due_date, client, email, description, amount, status, paid_date, file_path = row

            invoices.append({
                "invoice_num": str(invoice_num) if invoice_num else None,
                "date": date.strftime("%Y-%m-%d") if hasattr(date, "strftime") else str(date) if date else None,
                "due_date": due_date.strftime("%Y-%m-%d") if hasattr(due_date, "strftime") else str(due_date) if due_date else None,
                "client": str(client) if client else None,
                "email": str(email) if email else None,
                "description": str(description) if description else None,
                "amount_zar": float(amount) if amount is not None else 0.0,
                "status": str(status) if status else "Unknown",
                "paid_date": paid_date.strftime("%Y-%m-%d") if hasattr(paid_date, "strftime") else str(paid_date) if paid_date else None,
            })

        return {
            "source": "invoices",
            "status": "success",
            "data": {"invoices": invoices}
        }

    except Exception as e:
        return {"source": "invoices", "status": "error", "reason": str(e)}


def write(conn, result, date):
    """Write invoices and financial summary to database. Returns records written."""
    # Invoice detail table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            invoice_num TEXT PRIMARY KEY,
            date TEXT,
            due_date TEXT,
            client TEXT,
            email TEXT,
            description TEXT,
            amount_zar REAL,
            status TEXT,
            paid_date TEXT,
            last_seen TEXT
        )
    """)

    # Daily financial summary table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS finance_summary (
            date TEXT PRIMARY KEY,
            total_invoiced_zar REAL,
            total_paid_zar REAL,
            total_outstanding_zar REAL,
            invoice_count INTEGER,
            paid_count INTEGER,
            outstanding_count INTEGER,
            collected_at TEXT
        )
    """)

    if result.get("status") != "success":
        conn.commit()
        return 0

    invoices = result["data"]["invoices"]
    collected_at = datetime.now(timezone.utc).isoformat()
    records = 0

    for inv in invoices:
        conn.execute("""
            INSERT OR REPLACE INTO invoices
            (invoice_num, date, due_date, client, email, description,
             amount_zar, status, paid_date, last_seen)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            inv["invoice_num"], inv["date"], inv["due_date"],
            inv["client"], inv["email"], inv["description"],
            inv["amount_zar"], inv["status"], inv["paid_date"],
            collected_at
        ))
        records += 1

    # Compute and write daily summary
    total_invoiced = sum(i["amount_zar"] for i in invoices)
    total_paid = sum(i["amount_zar"] for i in invoices if i["status"] == "Paid")
    total_outstanding = sum(i["amount_zar"] for i in invoices if i["status"] not in ("Paid", "Cancelled"))
    paid_count = sum(1 for i in invoices if i["status"] == "Paid")
    outstanding_count = sum(1 for i in invoices if i["status"] not in ("Paid", "Cancelled"))

    conn.execute("""
        INSERT OR REPLACE INTO finance_summary
        (date, total_invoiced_zar, total_paid_zar, total_outstanding_zar,
         invoice_count, paid_count, outstanding_count, collected_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        date, total_invoiced, total_paid, total_outstanding,
        len(invoices), paid_count, outstanding_count, collected_at
    ))
    records += 1

    conn.commit()
    return records


if __name__ == "__main__":
    result = collect()
    if result["status"] == "success":
        invoices = result["data"]["invoices"]
        total_paid = sum(i["amount_zar"] for i in invoices if i["status"] == "Paid")
        total_outstanding = sum(i["amount_zar"] for i in invoices if i["status"] not in ("Paid", "Cancelled"))
        print(f"Invoices loaded: {len(invoices)}")
        for inv in invoices:
            print(f"  {inv['invoice_num']} | {inv['client']} | R{inv['amount_zar']:,.0f} | {inv['status']}")
        print(f"\nTotal paid:        R{total_paid:,.0f}")
        print(f"Total outstanding: R{total_outstanding:,.0f}")
    else:
        print(f"{result['status']}: {result.get('reason', '')}")
