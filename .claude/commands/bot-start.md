# Bot Start

> Start the Telegram bot (@matara_hq_bot) as a detached background process.

## Instructions

Start the Telegram bot using the workspace's virtual environment. The bot runs detached — it keeps running after Claude Code closes.

### Step 1: Check if already running

Run this to see if a bot process is already active:

```bash
tail -5 data/command/bot.log 2>/dev/null
```

If the last line says `Online — polling for messages`, the bot is already running. Tell the user and stop.

### Step 2: Start the bot

```python
import subprocess, os
subprocess.Popen(
    [r'.venv\Scripts\python.exe', '-m', 'apps.command.main'],
    stdout=open('data/command/bot.log', 'w'),
    stderr=subprocess.STDOUT,
    cwd=os.getcwd(),
    creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
)
print('Bot started')
```

Run this from the workspace root (`C:\Users\Aiden\projects\AIOS-demo`).

### Step 3: Verify

Wait 3 seconds, then check the log:

```bash
tail -10 data/command/bot.log
```

Expected: last line should contain `Online — polling for messages`.

If it failed, check the full log for errors and report them clearly.

### Step 4: Confirm

Tell the user: "@matara_hq_bot is online. You can message it now."
