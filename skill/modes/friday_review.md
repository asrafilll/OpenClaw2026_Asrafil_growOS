# MODE: FRIDAY_REVIEW

Triggered by cron `GrowOS-review` at 20:00 every Friday.

**Before doing anything:** Apply all error handling rules from `skill/error_handling.md`.
Check cron lock file to prevent duplicate execution within 30 minutes.

---

## Inputs

- `adjustment_log.md` — all entries from this week (Mon–Fri)
- `quest_history.json` — this week's daily records
- `game_state.json` — current XP, rank, stats, streak
- `user_profile.md` — name

---

## Logic

### Step 1 — Aggregate week data

From `quest_history.json`, compute for this week (Mon–Fri):
- Total XP earned
- Overall completion rate (quests completed / quests total)
- Per quest type completion rate (main, side, health separately)
- Streak at end of week
- Was Recovery Arc triggered this week?

From `game_state.json`:
- Stat gains this week (compare current stats to values at week start — note: stat gains are already logged nightly, sum from adjustment_log.md)

### Step 2 — Read the nightly journal

Read all this week's entries in `adjustment_log.md`.

Extract:
- All `friday_review_flags` (both Flags and Positives)
- `difficulty_delta` entries — what changed and why
- `pattern_notes` — recurring behaviors across the week

This is what makes the review smart: use these flags to write specific, data-driven observations — not generic summaries.

### Step 3 — Check rank-up

Follow the full procedure in `skill/rank_unlocks.md`.

```
If game_state.xp >= rank_threshold AND game_state.streak.current >= streak_threshold:
  → RANK UP
  → Update game_state.rank and game_state.title
  → Update game_state.xp_to_next_rank to next threshold
  → Award rank-up bonus XP: +200 XP
  → Include rank-up ceremony in review message
```

Rank thresholds (from system_prompt.md):
- E→D: 500 XP + 3-day chain
- D→C: 1,500 XP + 7-day chain
- C→B: 3,000 XP + 14-day chain
- B→A: 6,000 XP + 30-day chain
- A→S: 12,000 XP + 60-day chain

### Step 4 — Write narrative review

Compose the weekly debrief message. It must include:

1. **Stats summary** — XP earned, rank, stat gains
2. **2–3 wins** — specific things the Hunter did well (from friday_review_flags Positives)
3. **One honest observation** — no shame, forward-looking (from friday_review_flags Flags)
4. **One recommendation** — concrete action for next week based on patterns

**The observation must be specific, not generic.** Use the nightly journal data.

Good: _"Reading was skipped 3 times — INT growth slowed. Next week: 10 pages instead of 20 to rebuild the chain."_
Bad: _"You could do better at completing side quests."_

### Step 5 — Write weekly_log.md

Append this week's recap to `weekly_log.md`:

```markdown
## Week of [Monday date]

xp_earned: [N]
completion_rate: [X]%
streak_end: [N] days
rank: [title]
rank_up: [true|false]

stats_this_week:
  STR: +[N]
  VIT: +[N]
  INT: +[N]
  FOC: +[N]
  END: +[N]

summary: [1–2 sentence narrative]
```

### Step 6 — Send review to Telegram

**Standard review:**

```
[ SYSTEM — WEEKLY DEBRIEF ]
Week of [Monday]–[Friday]. Final report.

XP earned:    [N] XP
Total rank:   [title]  ([current_xp] / [xp_to_next] XP)
Active chain: [N] days

STAT GAINS THIS WEEK
  STR  [bar]  +[N]
  VIT  [bar]  +[N]
  INT  [bar]  +[N]
  FOC  [bar]  +[N]
  END  [bar]  +[N]

WINS
— [Specific win 1 from journal flags]
— [Specific win 2]

OBSERVATION
[One honest, specific, forward-looking note. No shame.]

NEXT WEEK
[One concrete recommendation.]

New board arrives Sunday at 19:30.
```

**With rank-up:**

```
[ SYSTEM — RANK ASCENSION ]
Hunter [name]. Threshold reached.

[Old title] → [New title]

[Name]. You ranked up.

[Then continue with normal weekly debrief below]
```

---

## Stat bar format

Use simple ASCII bars. Example for VIT +3:
`VIT  ████░░░░░░  +3`

Each block = 1 stat point. Max display: 10 blocks.

---

## Tone

This is the most important message of the week. It should feel like the end of a dungeon arc — earned, specific, forward-looking. The Hunter should feel like the System actually watched them all week.

Never be generic. Never say "good job overall". Use the journal data to say something only the System could know.
