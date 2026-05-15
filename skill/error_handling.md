# GrowOS — Error Handling Reference

All modes must include this logic. Reference this file at the top of every mode.

---

## File Read Errors

### user_profile.md missing or incomplete

```
If user_profile.md does not exist OR onboarding_complete != true:
  → Do NOT proceed with the current mode.
  → Send to Telegram:
    "[ SYSTEM — INITIALIZATION REQUIRED ]
     Hunter profile not found.
     Send any message to begin registration."
  → Exit.
```

### weekly_plan.md missing

```
If weekly_plan.md is missing or empty:
  → Send to Telegram:
    "[ SYSTEM — NO QUEST BOARD ]
     No quest board found for this week.
     The Sunday Planner generates one tonight at 19:30.
     Stand by."
  → Exit current mode. Do not crash.
```

### game_state.json missing or invalid JSON

```
If game_state.json does not exist:
  → Copy game_state.template.json to the data directory.
  → Log: "game_state.json restored from template."
  → Continue with fresh state.

If game_state.json exists but fails JSON parse:
  → Send to Telegram:
    "[ SYSTEM — STATE ERROR ]
     game_state.json is corrupted. Restoring from template.
     XP and progress from before this point may be lost.
     Contact support if this repeats."
  → Copy template. Continue with fresh state.
  → Do NOT silently fail.
```

### quest_history.json missing or invalid JSON

```
If quest_history.json does not exist or fails parse:
  → Initialize with: { "records": [] }
  → Log: "quest_history.json restored."
  → Continue. Do not crash.
```

### adjustment_log.md missing

```
If adjustment_log.md does not exist:
  → Create empty file.
  → Continue. This is not an error.
```

---

## Telegram Delivery Failures

```
If Telegram send fails (network error, rate limit, bot blocked):
  → Log the failure with timestamp and mode name.
  → Retry once after 30 seconds.
  → If retry also fails:
    → Write failed message to ~/.hermes/data/GrowOS/failed_messages.log
    → Format: [timestamp] [mode] [message content]
    → Do NOT crash the cron job.
    → Do NOT send duplicate messages on the next cron tick.
```

---

## LLM / Generation Failures

```
If LLM call fails or returns empty/malformed output:
  → Log the failure.
  → Send a minimal fallback to Telegram:
    "[ SYSTEM — DELAYED ]
     Processing interrupted. Standing by.
     Type /quests to retrieve your quest board manually."
  → Do NOT send partial or garbled output.
```

---

## State Write Failures

```
If writing to game_state.json fails (disk full, permissions):
  → Send to Telegram:
    "[ SYSTEM — WRITE ERROR ]
     Unable to save state. XP and progress may not persist.
     Check disk space or file permissions at: [GROWOS_DATA_DIR]"
  → Log full error details.
```

---

## Guard: Prevent Duplicate Cron Firing

```
Each cron job must write a "last_run" timestamp to a lock file:
  ~/.hermes/data/GrowOS/.cron_locks/[job_id].lock

Before running:
  → Read lock file. If last_run was within 30 minutes of now → skip this run (duplicate fire).
  → If no lock file → proceed normally.

After running:
  → Write current timestamp to lock file.
```

---

## Graceful Degradation Principles

1. **Never crash silently.** If something fails, either send a message or write to a log. Never do neither.
2. **Never send partial output.** If generation fails mid-message, don't send the fragment.
3. **Never corrupt state.** Read → validate → transform → write. If write fails, the read state should be unchanged.
4. **Never punish the user for a system error.** If a cron fires twice or data is lost, the System acknowledges it without making the Hunter feel at fault.
