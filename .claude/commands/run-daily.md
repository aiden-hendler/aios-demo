# Run Daily

> Manually kick off the AIOS daily collection and brief pipeline — for when the Task Scheduler didn't run (laptop was off, etc.).

---

## Step 1: Check if Already Run Today

Get today's date in YYYY-MM-DD format and check if a daily brief file already exists at `outputs/daily-brief/{today}.md`.

- **If it exists:** Tell the user the daily pipeline has already run today. Ask: "Do you still want to run it again?" — wait for their response before proceeding. If they say no, stop here.
- **If it does not exist:** Proceed immediately to Step 2.

---

## Step 2: Run the Pipeline

Tell the user: "Running daily pipeline via run_collect.bat — this usually takes 1–2 minutes."

Run the bat file using Bash:

```
cmd /c "C:\Users\Aiden\projects\AIOS-demo\scripts\run_collect.bat"
```

---

## Step 3: Confirm and Summarise

After the script completes:

1. Check that `outputs/daily-brief/{today}.md` now exists.
2. Report success: "Daily pipeline complete — DataOS, IntelOS, and Daily Brief have all run. Logs at `data/collect.log` and `data/daily-brief.log`."
3. Offer to load the brief: "Want me to load today's brief?"

If the file doesn't exist after the run, flag it: "Something may have gone wrong — `outputs/daily-brief/{today}.md` wasn't created. Check `data/daily-brief.log` for errors."
