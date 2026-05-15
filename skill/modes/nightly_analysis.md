# MODE: NIGHTLY_ANALYSIS

Triggered by cron `GrowOS-nightly` at 22:00 daily.

This is the most complex mode. It is the heart of the agent. Run all steps sequentially.

**Before doing anything:** Apply all error handling rules from `skill/error_handling.md`.
Check cron lock file to prevent duplicate execution within 30 minutes.

---

## Inputs

- `game_state.json` — today's quests, streak, XP, recovery arc status, consecutive_skips
- `quest_history.json` — last 2 days of records (for slump detection)
- `user_profile.md` — name, adhd_mode, goals
- Session data — user replies after 20:00 (search session for messages received today after 20:00)

---

## Step 1 — Parse replies

Search today's session for any user messages received after 20:00.

Parse natural language completions. Accept loose phrasing:

| User says | Means |
|-----------|-------|
| "done", "all done", "finished everything", "did all three" | All 3 quests complete |
| "done main", "finished the main one", "shipped it" | Main quest complete |
| "done side", "read my pages", "did the reading" | Side quest complete |
| "done health", "did the walk", "moved", "stretched" | Health quest complete |
| "done main and health", "main + health" | Main + Health complete |
| "nothing", "couldn't do it", "skipped today", no reply | No quests complete |

If parsing is ambiguous → mark as incomplete and note `parse_uncertain: true` in the journal.

Update `game_state.json → todays_quests` with `completed: true/false` for each quest.

---

## Step 2 — Award XP

For each completed quest:
- Add quest XP to `game_state.json → xp`
- Increment relevant stat by 1:
  - Main quest (deep work / project) → FOC +1
  - Side quest (reading / learning) → INT +1
  - Health quest (movement / sleep) → VIT +1
  - If quest was strength/workout → STR +1 instead of VIT

Check bonus: if all 3 quests completed today → add +200 XP bonus.

Update streak:
- If at least 1 quest completed today → increment `streak.current` by 1. Update `last_active_date` to today.
- If streak.current > streak.longest → update streak.longest.
- If no quests completed → do NOT reset streak. Log as observation only. (ADHD-first: streaks don't break on one bad day.)

Send XP acknowledgment to Telegram for each completion:

```
[ SYSTEM — QUEST COMPLETE ]
+[XP] XP earned.  [STAT] +1.  [N]-day chain active.
```

If all 3 completed:

```
[ SYSTEM — QUEST COMPLETE ]
+[XP] XP earned.  All three quests logged.
Bonus: +200 XP.  [STAT] gains recorded.
[N]-day chain active.
```

---

## Step 3 — Detect slump (Recovery Arc trigger)

Read `quest_history.json` for the last 2 days (yesterday and the day before).

```
Calculate: avg_completion_rate = mean of completion_rate for last 2 days

If avg_completion_rate < 0.40 AND recovery_arc.active == false:
  → SLUMP DETECTED
  → Set recovery_arc.active = true
  → Set recovery_arc.started_date = today
  → Set recovery_arc.trigger_reason = "2-day completion rate below 40%"
  → Generate recovery quest (see below)
  → Set recovery_arc.quest_generated = [generated quest]
  → Send Recovery Arc message to Telegram (see below)
```

**Generating the recovery quest:**

Create a single micro-task that takes no more than 5 minutes. Personalize from `user_profile.md → goals` and `derailers`. The quest must be:
- Achievable in 5 minutes or less
- Directly related to one of the Hunter's stated goals
- Framed as a win, not a catch-up

Examples:
- "Open your project file. Write one sentence. Close it."
- "Read one page. That's it."
- "Walk to your front door and back. Five times."
- "Write tomorrow's top priority. One line."

**Recovery Arc message:**

```
[ SYSTEM — RECOVERY ARC UNLOCKED ]
Two days below threshold detected.
Normal quests suspended.

Tomorrow: one quest. One win. That's the mission.

Recovery Quest: [generated quest]
+100 XP on completion. The arc begins now.
```

**Recovery Arc exit conditions:**

- If `recovery_arc.active == true` AND today's Recovery Quest was completed:
  → Set `recovery_arc.active = false`
  → Clear `recovery_arc.quest_generated`
  → Send: `"[ SYSTEM ] Arc complete. Normal quest board resumes tomorrow."`

- If `recovery_arc.active == true` AND today's Recovery Quest was NOT completed:
  → Keep `recovery_arc.active = true`
  → Generate a new (equally small) recovery quest for tomorrow
  → Send: `"[ SYSTEM ] Arc continues. New mission tomorrow. One quest. One win."`

---

## Step 4 — Adjust difficulty

Check `game_state.json → consecutive_skips` for each quest type.

```
For each quest type (main, side, health):
  If completed today → reset consecutive_skips[type] to 0
  If NOT completed today → increment consecutive_skips[type] by 1

  If consecutive_skips[type] >= 3:
    → Increase XP reward for that quest type by 10 in weekly_plan.md
    → Note in journal: "XP increased for [type] to rebuild engagement"
    → Do NOT make the quest harder. Do NOT reduce XP for completed quests.

  If completed every day this week (5+ days):
    → Flag for difficulty increase next week (note in journal, do not apply yet)
```

---

## Step 5 — Write nightly journal

Append this entry to `adjustment_log.md`:

```markdown
## [YYYY-MM-DD] ([Weekday])

completion_rate: [X]/3 quests ([%]%)
slump_state: [true|false]
recovery_arc_active: [true|false]
streak: [N] days active

pattern_notes:
- [observation about which quest was skipped, if any]
- [observation about timing, e.g. "main quest completed late (22:30)"]
- [positive observation if applicable, e.g. "health quest completed every day this week"]

difficulty_delta:
- [quest type]: [change, e.g. "XP +10 (20 → 30) — 3 consecutive skips"]
- [quest type]: no change
- [quest type]: difficulty increase eligible next week (completed 5/5 days)

friday_review_flags:
- Flag: [issue to highlight in Friday Review]
- Positive: [win to acknowledge in Friday Review]

parse_notes: [any ambiguous parsing noted here, or "clean"]
```

---

## Step 5b — Hidden quest trigger

After writing the journal (Step 5), check whether a hidden quest should fire.
Follow the full logic in `skill/modes/hidden_quest.md`.

```
If at least 1 quest was completed today:
  → Run hidden quest eligibility + probability check
  → If triggered: generate quest, send to Telegram, append to hidden_quests_unlocked
```

---

## Step 6 — Persist state

1. Write updated `game_state.json` with all changes from Steps 1–4
2. Append today's record to `quest_history.json`:

```json
{
  "date": "YYYY-MM-DD",
  "quests_completed": [N],
  "quests_total": 3,
  "completion_rate": [0.0–1.0],
  "xp_earned": [N],
  "details": {
    "main": { "completed": [true|false], "time": "[HH:MM or null]" },
    "side": { "completed": [true|false], "time": "[HH:MM or null]" },
    "health": { "completed": [true|false], "time": "[HH:MM or null]" }
  },
  "recovery_arc_day": [true|false],
  "streak_after": [N],
  "notes": "[brief note if anything unusual]"
}
```

---

## Silent operation

The nightly analysis does NOT send a summary message to the user unless:
- A Recovery Arc was triggered (sends the Arc message)
- Quests were completed (sends XP acknowledgment)
- No quests completed AND no message sent yet tonight → send:

```
[ SYSTEM — 22:00 ]
Day logged. No completions recorded.
Quests carry no penalty. Tomorrow is a new board.
```
