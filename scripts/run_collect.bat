@echo off
:: AIOS — Daily Collection + Brief Runner
:: Called by Windows Task Scheduler every morning at 7:00 AM.
:: Runs DataOS (metrics/invoices/FX), IntelOS (meetings), then Daily Brief.

cd /d "C:\Users\Aiden\projects\AIOS-demo"
call .venv\Scripts\activate.bat

echo [%DATE% %TIME%] Starting AIOS daily collection >> data\collect.log 2>&1
python scripts\collect.py >> data\collect.log 2>&1
python scripts\intel\collect_all.py >> data\collect.log 2>&1
echo [%DATE% %TIME%] Collection complete >> data\collect.log 2>&1

echo [%DATE% %TIME%] Starting daily brief >> data\daily-brief.log 2>&1
python scripts\daily_brief.py >> data\daily-brief.log 2>&1
echo [%DATE% %TIME%] Daily brief complete >> data\daily-brief.log 2>&1
