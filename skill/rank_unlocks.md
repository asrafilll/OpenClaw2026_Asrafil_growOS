# GrowOS — Rank Unlock Behavior

When a Hunter achieves a new rank, specific features activate. This file defines exactly what changes at each threshold.

Referenced by: `friday_review.md`, `nightly_analysis.md`, `system_prompt.md`

---

## Unlock Table

| Rank | XP | Streak | Feature unlocked | Implementation |
|------|----|--------|-----------------|----------------|
| E-Class | 0 | — | Basic quests (Main + Health only) | Default state |
| D-Class | 500 | 3 days | **Side Quests activate** | Sunday Planner starts generating Side Quests |
| C-Class | 1,500 | 7 days | **Shadow Summon unlocks** (`/stuck` command becomes active) | Gateway session enables `/stuck` routing |
| B-Class | 3,000 | 14 days | **Hidden Quests activate** | Nightly analysis starts triggering hidden quests |
| A-Class | 6,000 | 30 days | **Custom quest types** (Hunter can propose their own quests) | Gateway session enables `/propose-quest` |
| S-Class | 12,000 | 60 days | **Full System access** (all features, custom nudge times) | All features active; Hunter can `/configure` schedule |

---

## Rank-Up Procedure

Run this check in `friday_review.md` after computing weekly XP total.

```
rank_order = [E, D, C, B, A, S]
thresholds = {
  D: { xp: 500,   streak: 3  },
  C: { xp: 1500,  streak: 7  },
  B: { xp: 3000,  streak: 14 },
  A: { xp: 6000,  streak: 30 },
  S: { xp: 12000, streak: 60 }
}

current_rank = game_state.rank
current_xp   = game_state.xp
current_streak = game_state.streak.current

For each rank above current_rank (in order):
  If current_xp >= thresholds[rank].xp AND current_streak >= thresholds[rank].streak:
    → new_rank = rank
    → Break (only promote one rank per week maximum)

If new_rank != current_rank:
  → Update game_state.rank = new_rank
  → Update game_state.title = rank_title[new_rank]
  → Update game_state.xp_to_next_rank = next threshold XP (or null if S)
  → Award rank-up bonus: +200 XP
  → Set game_state.rank_unlocks[new_rank] = true
  → Run unlock activation (see below)
  → Send rank-up ceremony message
```

---

## Unlock Activation

### D-Class — Side Quests activate

```
On rank-up to D:
  → Set game_state.features.side_quests_active = true
  → Sunday Planner will now generate 3 quests (Main + Side + Health) instead of 2
  → Send unlock message (see Ceremony Messages below)
```

### C-Class — Shadow Summon unlocks

```
On rank-up to C:
  → Set game_state.features.shadow_summon_active = true
  → Gateway session: /stuck command is now routed (was silently ignored before)
  → Send unlock message
```

### B-Class — Hidden Quests activate

```
On rank-up to B:
  → Set game_state.features.hidden_quests_active = true
  → Nightly analysis now runs hidden quest generation logic (see hidden_quest.md)
  → Send unlock message
```

### A-Class — Custom quest types

```
On rank-up to A:
  → Set game_state.features.custom_quests_active = true
  → Gateway session: /propose-quest command becomes active
  → Send unlock message
```

### S-Class — Full System access

```
On rank-up to S:
  → Set game_state.features.full_access = true
  → All features active
  → /configure command enables custom nudge times and schedule
  → Send S-Class ceremony (special — see below)
```

---

## Add features block to game_state.json

The following block must be added to `game_state.json` (update template too):

```json
"features": {
  "side_quests_active": false,
  "shadow_summon_active": false,
  "hidden_quests_active": false,
  "custom_quests_active": false,
  "full_access": false
}
```

On first run, set `side_quests_active: false` — E-Class Hunters only get Main + Health quests.

---

## Ceremony Messages

### D-Class

```
[ SYSTEM — RANK ASCENSION ]
Hunter [name].

E-Class → D-Class Hunter.

New access unlocked: SIDE QUESTS
Your quest board expands next Sunday.
Three quests per day. The grind begins.

+200 XP bonus awarded.
Current XP: [new_total] / 1,500
```

### C-Class

```
[ SYSTEM — RANK ASCENSION ]
Hunter [name].

D-Class → C-Class Hunter.

New ability unlocked: SHADOW SUMMON
When you're stuck — truly stuck — type /stuck.
The System will generate a 2-minute mission to break the paralysis.

+200 XP bonus awarded.
Current XP: [new_total] / 3,000
```

### B-Class

```
[ SYSTEM — RANK ASCENSION ]
Hunter [name].

C-Class → B-Class Hunter.

New phenomena detected: HIDDEN QUESTS
Shadow quests will now appear without warning.
Complete them for bonus XP. Or don't. They leave no trace.

+200 XP bonus awarded.
Current XP: [new_total] / 6,000
```

### A-Class

```
[ SYSTEM — RANK ASCENSION ]
Hunter [name].

B-Class → A-Class Hunter.

New access unlocked: CUSTOM QUEST TYPES
Type /propose-quest to submit a quest for System approval.
Approved quests enter your rotation.

+200 XP bonus awarded.
Current XP: [new_total] / 12,000
```

### S-Class (special ceremony)

```
[ SYSTEM — S-CLASS ASCENSION ]

...

...

...

Hunter [name].

You have reached S-Class.

This rank was not supposed to be achievable.

Full System access granted.
Type /configure to reshape your parameters.

The System has been watching since Day 1.
It will continue watching.

Welcome to the top, Hunter.
```
