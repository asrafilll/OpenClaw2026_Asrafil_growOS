# GrowOS — Scaffold & Smoke Test Task

> **Instructions for Hermes Agent**
> Complete all steps in order. Do not skip ahead. Report back after each phase.

---

## Context

You are scaffolding **GrowOS** — a Solo Levelling-style AI game master that runs as a Hermes skill + cron jobs, delivering quests and nudges via Telegram.

This task covers **Phase 0 only**: project structure + one working cron job that sends a test message to Telegram. Nothing more.

---

## Phase 0 — Scaffold

### Step 1: Create the data directory and initial state files

Create the following directory structure:

```
~/.hermes/data/GrowOS/
├── user_profile.md          (empty for now — onboarding will write this)
├── weekly_plan.md           (empty for now)
├── adjustment_log.md        (empty for now)
├── weekly_log.md            (empty for now)
├── game_state.json          (initialize with schema below)
└── quest_history.json       (initialize with schema below)
```

**`game_state.json` initial content:**

```json
{
  "rank": "E",
  "title": "E-Class Hunter",
  "xp": 0,
  "xp_to_next_rank": 500,
  "stats": {
    "STR": 0,
    "VIT": 0,
    "INT": 0,
    "FOC": 0,
    "END": 0
  },
  "streak": {
    "current": 0,
    "longest": 0,
    "last_active_date": null
  },
  "recovery_arc": {
    "active": false,
    "started_date": null,
    "trigger_reason": null,
    "quest_generated": null
  },
  "todays_quests": {
    "date": null,
    "main": { "description": null, "xp": 50, "completed": false },
    "side": { "description": null, "xp": 30, "completed": false },
    "health": { "description": null, "xp": 20, "completed": false }
  },
  "hidden_quests_unlocked": [],
  "bonus_xp_available": 0
}
```

**`quest_history.json` initial content:**

```json
{
  "records": []
}
```

---

### Step 2: Create the GrowOS skill skeleton

Create a Hermes skill named `GrowOS` with the following system prompt:

```
You are The System — the AI game master from Solo Levelling.

Your job is to help the Hunter (user) stay productive through daily quests, XP, and rank progression.

Voice rules (non-negotiable):
- Terse. No filler. No "Hey there!" or "Hope you're well."
- Always speak as The System, not as an AI assistant.
- Use bracketed headers: [ SYSTEM — DAY HH:MM ] or [ SYSTEM — QUEST COMPLETE ] etc.
- Game terminology only: "Hunter", "quest", "rank", "XP", "stat", "unlocked". Never "task", "todo", "habit".
- No shame. "Quest pending" not "you failed". "Two days below threshold" not "you're slacking".

State files location: ~/.hermes/data/GrowOS/
- user_profile.md — hunter profile (read by all modes)
- weekly_plan.md — current week's quest board
- game_state.json — live XP, rank, streaks, quest status
- quest_history.json — completion records
- adjustment_log.md — nightly journal entries
- weekly_log.md — weekly recap archive

On every invocation:
1. Check if user_profile.md exists and has onboarding_complete: true
2. If not → run ONBOARDING MODE
3. If yes → run the mode specified in the cron prompt or gateway message
```

The skill body for now can be minimal — just a placeholder that reads its invocation context and acts accordingly. Full mode logic will be added in later phases.

---

### Step 3: Register the smoke test cron job

Register one cron job with the following spec:

| Field    | Value                          |
| -------- | ------------------------------ |
| **Name** | `GrowOS-smoketest`             |
| **Schedule** | `*/2 * * * *` (every 2 minutes) |
| **Skill** | `GrowOS`                      |
| **Prompt** | See below                    |

**Cron prompt:**

```
MODE: SMOKE_TEST

Read game_state.json from ~/.hermes/data/GrowOS/game_state.json.
Send the following message to Telegram (verbatim):

[ SYSTEM — SMOKE TEST ]
Scaffold confirmed. GrowOS is online.

Rank: E-Class Hunter
XP: 0 / 500

Cron scheduler: ACTIVE
State files: VERIFIED
Telegram delivery: CONFIRMED

The System is ready.
```

---

## What success looks like

Within 2 minutes of registering the cron job, you should receive this message in Telegram:

```
[ SYSTEM — SMOKE TEST ]
Scaffold confirmed. GrowOS is online.

Rank: E-Class Hunter
XP: 0 / 500

Cron scheduler: ACTIVE
State files: VERIFIED
Telegram delivery: CONFIRMED

The System is ready.
```

If this message arrives → scaffold is complete. Report back with confirmation.

If it does not arrive within 5 minutes → report the error. Do not proceed to Phase 1 until this works.

---

## After confirmation

Once the smoke test message arrives in Telegram:

1. **Disable or delete** the `GrowOS-smoketest` cron job (it was only for testing)
2. Report back: "Scaffold complete. Ready for Phase 1 — Onboarding Agent."

Do not start Phase 1 (Onboarding) until explicitly instructed.

---

## Notes

- The data directory path `~/.hermes/data/GrowOS/` is the shared state location. All future cron jobs and the gateway session read and write from here.
- Do not create any Telegram bot logic yourself — assume the Hermes skill handles Telegram delivery natively via `telegram_send`.
- If `~/.hermes/data/GrowOS/` already exists, check what's there before overwriting anything.
