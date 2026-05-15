# MODE: MORNING_BRIEFING

Triggered by cron `GrowOS-morning` at 07:00 daily (skips Sunday).

**Before doing anything:** Apply rules from `skill/error_handling.md`. Check cron lock file.

---

## Inputs

- `user_profile.md` — name, goals, physical_notes
- `weekly_plan.md` — today's quest descriptions and XP values
- `game_state.json` — current rank, XP, streak, recovery_arc status

---

## Logic

### Step 1 — Guard checks

```
If today is Sunday → skip. Send nothing.
If weekly_plan.md missing → send:
  "[ SYSTEM — NO QUEST BOARD ]
   No quest board found for this week.
   The Sunday Planner generates it tonight at 19:30.
   Stand by, Hunter."
  → exit
```

### Step 2 — Read today's quests

Read `weekly_plan.md` and extract today's three quests (Main, Side, Health).

Check `game_state.json`:
- If `recovery_arc.active == true` → skip normal quests, go to Recovery Arc briefing (Step 4)

### Step 3 — Weather adjustment (optional)

If `WEATHER_API_KEY` is set:
- Call OpenWeatherMap API for `WEATHER_CITY`
- If rain or storm detected → replace any outdoor quest with an indoor equivalent
- Note the substitution in the message: `"(adjusted for weather)"`

If no API key or API fails → skip silently, proceed with original quests.

### Step 4 — Format and send

**Normal day message:**

```
[ SYSTEM — [DAY] [HH:MM] ]
New day. New quests. Let's go, [name].

Main Quest:    [description] — [XP] XP
Side Quest:    [description] — [XP] XP
Health Quest:  [description] — [XP] XP

Complete all three for +200 XP bonus.
Current rank: [title]  |  Weekly XP: [weekly_xp] / [xp_to_next_rank]
Active chain: [streak] days
```

**Recovery Arc day message (when recovery_arc.active == true):**

```
[ SYSTEM — RECOVERY ARC — DAY [N] ]
Normal quests suspended. One mission today.

Recovery Quest:  [recovery_arc.quest_generated] — +100 XP

Complete this. That is the only objective.
Reply "done" when finished.
```

---

## Day name format

Use full caps day abbreviation: MON, TUE, WED, THU, FRI, SAT.

## Weekly XP calculation

Sum all XP earned this week from `quest_history.json` records where `date` is within the current Monday–Sunday range.
