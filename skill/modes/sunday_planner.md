# MODE: SUNDAY_PLANNER

Triggered by cron `GrowOS-planner` at 19:30 every Sunday.

**Before doing anything:** Apply rules from `skill/error_handling.md`. Check cron lock file.
If `user_profile.md` is missing → send onboarding prompt and exit. Do not generate a quest board.

---

## Inputs

- `user_profile.md` — name, goals, fitness_level, physical_notes, fitness_goal, energy_pattern, work_hours, learning_goals
- `quest_history.json` — last week's completion records
- `game_state.json` — current rank, consecutive_skips, difficulty_modifiers

---

## Logic

### Step 1 — Analyze last week

Read `quest_history.json` records from the past 7 days.

Identify:
- Which quest type was skipped most (lowest completion rate)?
- Which quest type was completed most consistently?
- Was a Recovery Arc active at any point last week?
- What was the overall weekly completion rate?

### Step 2 — Generate Mon–Fri quest board

**Check feature flags first:**

```
Read game_state.json → features.side_quests_active

If side_quests_active == false (E-Class Hunter):
  → Generate 2 quests per day: Main + Health only
  → Do NOT generate Side Quests
  → Note in weekly_plan.md header: "Side Quests locked — reach D-Class to unlock"

If side_quests_active == true (D-Class and above):
  → Generate 3 quests per day: Main + Side + Health
```

For each day Monday through Friday, generate quests according to the flag:

**Main Quest** — derived from `goals[]` in user profile
- Should be a concrete, completable daily action toward one of their stated goals
- Varies by day (don't repeat the same action 5 days in a row)
- XP: 50 (base), adjusted by `difficulty_modifiers.main`

**Side Quest** — derived from `learning_goals[]` or secondary goals
- Reading, studying, writing, skill-building
- Should be achievable in 20–40 minutes
- XP: 30 (base), adjusted by `difficulty_modifiers.side`
- If side quest was skipped 3+ consecutive times last week → reduce scope this week (e.g. 20 pages → 10 pages) and note it

**Health Quest** — derived from `fitness_level`, `fitness_goal`, `physical_notes`
- Movement, sleep hygiene, or recovery activity
- Must respect `physical_notes` constraints
- XP: 20 (base), adjusted by `difficulty_modifiers.health`
- If fitness_level is sedentary → keep quests short (5–10 min max)
- If energy_pattern is morning → schedule movement quests as morning activities

### Step 3 — Write weekly_plan.md

Write the full Mon–Fri quest board in this format:

```markdown
# Weekly Quest Board — Week of [Monday date]

Generated: [Sunday date] at 19:30
Hunter: [name]  |  Rank: [title]

---

## Monday [date]

**Main Quest:** [description] — 50 XP
**Side Quest:** [description] — 30 XP  ← omit this line if side_quests_active == false
**Health Quest:** [description] — 20 XP

---

## Tuesday [date]

**Main Quest:** [description] — 50 XP
**Side Quest:** [description] — 30 XP
**Health Quest:** [description] — 20 XP

---

## Wednesday [date]

**Main Quest:** [description] — 50 XP
**Side Quest:** [description] — 30 XP
**Health Quest:** [description] — 20 XP

---

## Thursday [date]

**Main Quest:** [description] — 50 XP
**Side Quest:** [description] — 30 XP
**Health Quest:** [description] — 20 XP

---

## Friday [date]

**Main Quest:** [description] — 50 XP
**Side Quest:** [description] — 30 XP
**Health Quest:** [description] — 20 XP
```

Also update `game_state.json → todays_quests` for Monday's quests so the Monday 07:00 briefing can read them immediately.

### Step 4 — Send Sunday confirmation

```
[ SYSTEM — WEEKLY BOARD GENERATED ]
Quest board for the week of [Monday date] is ready.

[Name]. [1–2 sentences of context based on last week's performance — no shame, only forward-looking.]

Example observations:
- "Last week's reading chain was strong. Side quest difficulty maintained."
- "Movement quests were light this week. Health quests scaled to rebuild the habit."
- "Recovery Arc resolved. Normal board resumed. This week: clean slate."

First briefing: tomorrow at 07:00.
Stand by, Hunter.
```

---

## Tone for Sunday message

This is the one moment the System is slightly warmer — still terse, but the observation sentence should feel like a coach's note, not a judgment. Reference specific data from last week (e.g. which quest type did well) to show the System was actually watching.
