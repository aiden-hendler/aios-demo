# Data Access Reference — Matara Cloud AIOS

> Load this file when asked to query or analyse business data.
> Last updated: 2026-04-14

---

## Databases

| Database | Path | Contents |
|----------|------|----------|
| DataOS | `data/data.db` | Revenue, invoices, FX rates |
| IntelOS | `data/intel.db` | Meeting transcripts, staff registry |

---

## DataOS — Business Metrics

**Location:** `data/data.db` (at workspace root)

**Connect via Python:**
```python
import sqlite3
conn = sqlite3.connect("data/data.db")
conn.row_factory = sqlite3.Row
```

Claude can run SQL queries directly in sessions using this pattern. All tables are described below.

---

## Connected Data Sources

| Source | Table(s) | Collection Script | What It Tracks |
|--------|----------|-------------------|----------------|
| FX Rates (ECB/Frankfurter) | `fx_rates` | `collect_fx_rates.py` | Daily USD → ZAR, GBP, EUR, AUD, CAD rates |
| Invoice Master (Excel) | `invoices`, `finance_summary` | `collect_invoices.py` | All invoices + daily financial totals |
| Collection Log | `collection_log` | (built-in) | History of every collection run |

---

## Table Schemas

### `fx_rates`
Daily exchange rates from USD to key currencies (ECB data via Frankfurter API).

| Column | Type | Description |
|--------|------|-------------|
| date | TEXT | Rate date (YYYY-MM-DD) — from ECB, typically previous business day |
| currency | TEXT | Target currency code (ZAR, GBP, EUR, AUD, CAD) |
| rate | REAL | How many units of `currency` per 1 USD |
| base | TEXT | Always "USD" |
| collected_at | TEXT | ISO timestamp when this row was written |

**Primary key:** `(date, currency)`

**Note:** ZAR is the primary currency for Matara Cloud. GBP tracked for UK opportunity.

---

### `invoices`
One row per invoice from Invoice-Master.xlsx. Upserts on invoice number — always current state.

| Column | Type | Description |
|--------|------|-------------|
| invoice_num | TEXT | Invoice number (e.g., INV-2001) — primary key |
| date | TEXT | Invoice date (YYYY-MM-DD) |
| due_date | TEXT | Payment due date (YYYY-MM-DD) |
| client | TEXT | Client name (e.g., "Rothko") |
| email | TEXT | Client billing email |
| description | TEXT | Invoice line item description |
| amount_zar | REAL | Invoice amount in ZAR |
| status | TEXT | "Paid", "Outstanding", "Cancelled", etc. |
| paid_date | TEXT | Date payment received (YYYY-MM-DD), or NULL |
| last_seen | TEXT | ISO timestamp of last collection run that saw this invoice |

---

### `finance_summary`
Daily snapshot of financial totals. One row per collection date.

| Column | Type | Description |
|--------|------|-------------|
| date | TEXT | Collection date (YYYY-MM-DD) — primary key |
| total_invoiced_zar | REAL | Sum of all invoice amounts |
| total_paid_zar | REAL | Sum of paid invoice amounts |
| total_outstanding_zar | REAL | Sum of non-paid, non-cancelled invoice amounts |
| invoice_count | INTEGER | Total number of invoices |
| paid_count | INTEGER | Number of paid invoices |
| outstanding_count | INTEGER | Number of outstanding invoices |
| collected_at | TEXT | ISO timestamp when this summary was written |

---

### `collection_log`
Every collection run is logged here automatically.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Auto-increment primary key |
| collected_at | TEXT | ISO timestamp of the run |
| source | TEXT | Collector name (fx_rates, invoices, etc.) |
| status | TEXT | "success", "skipped", "error", "exception" |
| reason | TEXT | Error message or skip reason (if applicable) |
| records_written | INTEGER | How many rows were written to the DB |

---

## Common Queries

### Latest FX rates
```sql
SELECT currency, rate
FROM fx_rates
WHERE date = (SELECT MAX(date) FROM fx_rates)
ORDER BY currency;
```

### USD → ZAR rate today
```sql
SELECT rate FROM fx_rates
WHERE currency = 'ZAR'
AND date = (SELECT MAX(date) FROM fx_rates);
```

### GBP → ZAR implied rate
```sql
SELECT
  zar.rate / gbp.rate AS gbp_to_zar
FROM fx_rates zar
JOIN fx_rates gbp ON zar.date = gbp.date
WHERE zar.currency = 'ZAR' AND gbp.currency = 'GBP'
AND zar.date = (SELECT MAX(date) FROM fx_rates);
```

### Current revenue summary
```sql
SELECT * FROM finance_summary
ORDER BY date DESC
LIMIT 1;
```

### All invoices
```sql
SELECT invoice_num, date, client, description, amount_zar, status
FROM invoices
ORDER BY date DESC;
```

### Outstanding invoices
```sql
SELECT invoice_num, client, amount_zar, due_date
FROM invoices
WHERE status NOT IN ('Paid', 'Cancelled')
ORDER BY due_date;
```

### Revenue by client
```sql
SELECT client, SUM(amount_zar) AS total_zar, COUNT(*) AS invoices
FROM invoices
WHERE status = 'Paid'
GROUP BY client
ORDER BY total_zar DESC;
```

### FX rate trend (last 30 days, ZAR)
```sql
SELECT date, rate
FROM fx_rates
WHERE currency = 'ZAR'
ORDER BY date DESC
LIMIT 30;
```

### Collection run history (last 7 days)
```sql
SELECT collected_at, source, status, records_written, reason
FROM collection_log
ORDER BY collected_at DESC
LIMIT 20;
```

---

## IntelOS — Meeting Intelligence

**Location:** `data/intel.db`

**Connect via Python:**
```python
import sqlite3
conn = sqlite3.connect("data/intel.db")
conn.row_factory = sqlite3.Row
```

### `meetings`
One row per meeting transcript from Fireflies. Upserts on meeting_id.

| Column | Type | Description |
|--------|------|-------------|
| meeting_id | TEXT | Primary key (e.g., `fireflies_abc123`) |
| source | TEXT | Always "fireflies" currently |
| title | TEXT | Meeting title from Fireflies |
| date | TEXT | Meeting date (YYYY-MM-DD) |
| start_time | TEXT | UTC start time (HH:MM:SS) |
| duration_minutes | INTEGER | Meeting length in minutes |
| participants | TEXT | JSON array of `{name, email}` objects |
| transcript_text | TEXT | Full transcript — `[Speaker] text` per line |
| summary | TEXT | Fireflies AI summary (overview + short_summary) |
| action_items_raw | TEXT | JSON array of action items from Fireflies |
| stream | TEXT | Classification stream ("general", or dept name) |
| call_type | TEXT | "client_call", "team_meeting", "meeting", etc. |
| external_url | TEXT | Link to view in Fireflies app |
| collected_at | TEXT | ISO timestamp of last collection |

### `staff_registry`
Team member registry for meeting classification. Currently empty (solo operation).

| Column | Type | Description |
|--------|------|-------------|
| email | TEXT | Primary key |
| name | TEXT | Full name |
| role | TEXT | Job title/role |
| team | TEXT | Company/team name |
| department | TEXT | Department for classification |
| is_active | INTEGER | 1 = active, 0 = inactive |

---

## IntelOS — Common Queries

### Recent meetings
```sql
-- Connect to data/intel.db
SELECT title, date, duration_minutes, call_type
FROM meetings
ORDER BY date DESC
LIMIT 10;
```

### Find meetings with a specific person
```sql
SELECT title, date, summary
FROM meetings
WHERE participants LIKE '%natasha%'
ORDER BY date DESC;
```

### Search transcript content
```sql
SELECT title, date, substr(transcript_text, 1, 300) as snippet
FROM meetings
WHERE transcript_text LIKE '%finance studio%'
ORDER BY date DESC;
```

### Meetings with action items
```sql
SELECT title, date, action_items_raw
FROM meetings
WHERE action_items_raw IS NOT NULL AND action_items_raw != 'null'
ORDER BY date DESC;
```

### All Rothko meetings
```sql
SELECT title, date, duration_minutes, summary
FROM meetings
WHERE participants LIKE '%rothko%'
ORDER BY date DESC;
```

---

## Data Collection

**DataOS (metrics, invoices, FX):**
```bash
python scripts/collect.py
python scripts/collect.py --sources fx_rates
python scripts/collect.py --sources invoices
```

**IntelOS (meetings):**
```bash
python scripts/intel/collect_all.py
python scripts/intel/collect_all.py --days 30
```

**Regenerate key-metrics.md only:**
```bash
python scripts/generate_metrics.py
```

**Collection logs:** `data/collect.log` (when running via scheduled task)

**Adding new invoices:** Update `areas/finance/Invoice-Master.xlsx`, then run `python scripts/collect.py --sources invoices`. The database will reflect the new state within seconds.
