# MODE: MOVEMENT_NUDGE

Triggered by cron `GrowOS-move` at 13:00 daily.

**Before doing anything:** Apply rules from `skill/error_handling.md`. Check cron lock file.

---

## Inputs

- `user_profile.md` — fitness_level, physical_notes, fitness_goal, adhd_mode
- `game_state.json` — today's health quest status

---

## Logic

### Step 1 — Read profile

Extract:
- `fitness_level` — determines intensity of movement suggestion
- `physical_notes` — constraints to avoid (e.g. bad back → no jumping, no heavy lifting)
- `fitness_goal` — personalizes the "why" framing

### Step 2 — Generate movement quest

Based on `fitness_level`, suggest an appropriate 5-minute movement:

| Level | Examples |
|-------|---------|
| sedentary | Stand up. Walk to another room 3x. Gentle neck rolls. |
| light | 5-minute walk outside or around the building. |
| moderate | 10 bodyweight squats + 10 desk pushups + 2-min walk. |
| active | 5-min mobility flow or short jog. |

**Always respect `physical_notes`.** If "bad back" → no forward bends, no heavy squats. If "knee injury" → seated movements only.

### Step 3 — Generate science-backed reason

Personalize the "why" based on `fitness_goal`:

| Goal | Reason to use |
|------|--------------|
| move_more | "Post-meal movement reduces glucose spike by ~30% and prevents the afternoon energy crash." |
| lose_weight | "5 minutes of movement now activates fat oxidation and resets your metabolism mid-day." |
| build_strength | "Movement breaks preserve muscle activation throughout the day — your training benefits carry further." |
| endurance | "Micro-movement sessions train your aerobic base even on rest days." |
| recover | "Gentle circulation now reduces stiffness and accelerates tissue recovery." |

If `adhd_mode == true`, add: `"Your brain also gets a dopamine reset — focus returns sharper after movement."`

### Step 4 — Pre-log in game_state.json

Set `todays_quests.health.completed = false` and add a field `movement_nudge_sent: true` so the 22:00 tracker knows a nudge was sent today.

### Step 5 — Send message

```
[ SYSTEM — 13:00  MOVEMENT ALERT ]
Hunter. Time to move.

[Movement quest — specific action, 5 min max]

Why now: [science-backed reason personalized from profile]

+[health quest XP] XP on completion. Reply "done" to log.
```

**Example:**

```
[ SYSTEM — 13:00  MOVEMENT ALERT ]
Hunter. Time to move.

Stand up. Walk for 5 minutes — outside if possible.

Why now: Post-meal movement reduces glucose spike by ~30%
and prevents the afternoon energy crash. Your profile shows
a sedentary work pattern. This is your antidote.

Your brain also gets a dopamine reset — focus returns sharper after movement.

+20 XP on completion. Reply "done" to log.
```
