# MODE: GATEWAY

The inbound handler. Fires on every message the Hunter sends to the Telegram bot.

**Before doing anything:** Apply rules from `skill/error_handling.md`.

---

## Step 1 — Profile check

```
Read user_profile.md.
If missing OR onboarding_complete != true:
  → Switch to ONBOARDING MODE (modes/onboarding.md)
  → Exit gateway. Do not process the message further.
```

---

## Step 2 — Parse incoming message

Read the message text. Strip whitespace, lowercase for matching. Run through the router below in order — first match wins.

---

## Router

### A — Slash commands

| Message starts with | Route to |
|--------------------|---------:|
| `/rank` | → [RANK DISPLAY](#rank-display) |
| `/quests` | → [QUEST DISPLAY](#quest-display) |
| `/done` | → [MANUAL COMPLETION](#manual-completion) |
| `/stuck` | → [SHADOW SUMMON](#shadow-summon) |
| `/low-energy` | → [ENERGY MODE](#energy-mode) |
| `/calibrate` | → ONBOARDING MODE (re-calibration branch) |
| `/stats` | → [STATS DISPLAY](#stats-display) |
| `/weekly` | → [WEEKLY SUMMARY](#weekly-summary) |
| `/skip-slump` | → [SKIP SLUMP](#skip-slump) |
| `/propose-quest` | → [PROPOSE QUEST](#propose-quest) |
| `/help` | → [HELP](#help) |

### B — Natural language completions

If message contains any of these patterns → route to [NATURAL COMPLETION](#natural-language-completion):

```
"done", "finished", "complete", "completed", "did it", "all done",
"did the", "finished the", "knocked out", "checked off"
```

Also match: "done main", "done side", "done health", "did the walk",
"read my pages", "finished reading", "shipped it", "submitted"

### C — Energy keywords

If message contains any of these → route to [ENERGY MODE](#energy-mode):

```
"low energy", "tired", "exhausted", "not feeling it",
"rough day", "burnout", "can't focus", "brain fog"
```

### D — Profile update keywords

If message contains: "update profile", "change my goals", "edit profile" → route to ONBOARDING MODE (re-calibration branch)

### E — Hidden quest completion

If `game_state.hidden_quests_unlocked` contains an incomplete quest from today AND message contains "done" → route to [HIDDEN QUEST COMPLETION](#hidden-quest-completion)

### F — Unrecognized message

If no route matched → send:

```
[ SYSTEM ]
Command not recognized, Hunter.

Type /help to see available commands.
```

---

## Handlers

---

### RANK DISPLAY

Read `game_state.json`. Format:

```
[ SYSTEM — RANK STATUS ]
Hunter: [name]

Rank:    [title]
XP:      [xp] / [xp_to_next_rank]
Progress: [ASCII bar — 20 chars, filled by %, e.g. ████████░░░░░░░░░░░░]

STATS
  STR  [val]  VIT  [val]  INT  [val]
  FOC  [val]  END  [val]

Active chain:  [streak.current] days
Longest chain: [streak.longest] days

Next rank: [next_rank_title] — needs [xp_to_next_rank - xp] more XP + [streak needed]-day chain
```

---

### QUEST DISPLAY

Read `game_state.json → todays_quests`. If `recovery_arc.active`, show recovery quest instead.

```
[ SYSTEM — QUEST BOARD ]
[DAY], [DATE]

[If recovery arc active:]
⚡ RECOVERY ARC ACTIVE
Recovery Quest: [quest] — +100 XP  [✓ or ○]

[If normal day:]
Main Quest:    [description] — [xp] XP  [✓ Complete / ○ Pending]
[If side_quests_active:]
Side Quest:    [description] — [xp] XP  [✓ / ○]
Health Quest:  [description] — [xp] XP  [✓ / ○]

[If all complete:]
All quests complete. +200 XP bonus earned.
[Else:]
Reply with what you completed to log XP.
```

---

### NATURAL LANGUAGE COMPLETION

Parse which quests the message refers to. Use this classification:

| Keywords | Quest |
|----------|-------|
| "main", "project", "work task", "shipped", "submitted", "built" | Main |
| "side", "reading", "read", "pages", "book", "learning", "course" | Side |
| "health", "walk", "walked", "stretch", "stretched", "moved", "movement", "exercise", "gym" | Health |
| "all", "everything", "all three", "all done" | All three |
| "done" with no qualifier | Prompt for clarification (see below) |

**If "done" with no qualifier:**

```
[ SYSTEM ]
Which quest, Hunter?

[1] Main — [description]
[2] Side — [description]  (only if side_quests_active)
[3] Health — [description]

Reply with the number or quest name.
```

**On identified completion:**

For each identified quest:
1. Check it's not already marked complete
2. Set `game_state.todays_quests.[type].completed = true`
3. Award XP: add quest XP to `game_state.xp`
4. Increment relevant stat (+1)
5. Check if all quests now complete → award +200 XP bonus
6. Check hidden quest completion (if applicable)
7. Write updated `game_state.json`
8. Send confirmation:

```
[ SYSTEM — QUEST COMPLETE ]
+[xp] XP earned.  [STAT] +1.

[If all complete:]
All quests complete. +200 XP bonus.
[current_xp] / [xp_to_next_rank] XP  ·  [streak]-day chain
```

**If quest already marked complete:**

```
[ SYSTEM ]
[Quest type] quest already logged, Hunter.
XP was awarded earlier.
```

---

### MANUAL COMPLETION

Triggered by `/done [quest_name]`.

Parse `[quest_name]` from the command: `/done main`, `/done side`, `/done health`, `/done all`.

Route to NATURAL LANGUAGE COMPLETION handler with the identified quest type.

**If `/done` with no argument:**

```
[ SYSTEM ]
Specify the quest, Hunter.
Usage: /done main  /done side  /done health  /done all
```

---

### SHADOW SUMMON

Check rank gate first:

```
If game_state.features.shadow_summon_active != true:
  → Send:
    "[ SYSTEM ]
     Shadow Summon unlocks at C-Class rank.
     Current rank: [title].
     Keep going, Hunter."
  → Exit.
```

If eligible, generate a micro-quest using profile context:

- Must be completable in 2 minutes or less
- Must address the most likely blocker from `user_profile.md → derailers`
- Pairs with a body-doubling prompt

```
[ SYSTEM — SHADOW SUMMON ]
Initiating emergency protocol.

Micro-Quest: [2-minute action — extremely specific and small]
Examples:
  → "Open the file. Write one sentence. You have 2 minutes."
  → "Stand up. Move to a different chair. Start from there."
  → "Set a timer for 2 minutes. Do only this one thing until it rings."

Body-double mode: The System is watching.
Start now. Reply "done" when finished. +50 XP.
```

After sending, add the micro-quest to `game_state.todays_quests` as a bonus quest entry.

---

### ENERGY MODE

```
[ SYSTEM — ENERGY PROTOCOL ACTIVE ]
Understood, Hunter. Scaling today's board.

Quests adjusted:
  Main Quest:    [shortened version of original — same goal, half the scope]
  [Side Quest:   [shortened version — if active]]
  Health Quest:  [easier version — e.g. 5 min walk → 2 min stretch]

XP maintained. No penalty for the adjustment.

Focus on one quest. That's enough today.
```

**Implementation:**
1. Read today's quests from `game_state.json`
2. Generate shortened versions of each quest (use LLM — keep the same goal, reduce scope by ~50%)
3. Keep XP values the same (ADHD-first: energy mode never reduces reward)
4. Overwrite `game_state.json → todays_quests` with shortened versions
5. Add `energy_mode_active: true` to today's quest record

---

### STATS DISPLAY

```
[ SYSTEM — STAT BLOCK ]
Hunter: [name]  ·  [title]

STRENGTH   (STR)  [val]  [████░░░░░░]  Grows from: workout quests
VITALITY   (VIT)  [val]  [████░░░░░░]  Grows from: movement + sleep quests
INTELLECT  (INT)  [val]  [████░░░░░░]  Grows from: learning + reading quests
FOCUS      (FOC)  [val]  [████░░░░░░]  Grows from: deep work streaks
ENDURANCE  (END)  [val]  [████░░░░░░]  Grows from: consistency chain

Total XP:      [xp]
Active chain:  [streak.current] days
```

ASCII bar: 10 chars, each block = 1 stat point, max display 10. e.g. stat=3 → `███░░░░░░░`

---

### WEEKLY SUMMARY

```
[ SYSTEM — WEEKLY STATUS ]
Week of [Monday date]

          Mon  Tue  Wed  Thu  Fri
Main:      [✓/○] [✓/○] [✓/○] [✓/○] [✓/○]
Side:      [✓/○] [✓/○] [✓/○] [✓/○] [✓/○]
Health:    [✓/○] [✓/○] [✓/○] [✓/○] [✓/○]

Completion: [X]%   XP this week: [N]
Active chain: [N] days
```

Pull data from `quest_history.json` for Mon–today. Days not yet reached show `—`.

---

### SKIP SLUMP

```
If game_state.recovery_arc.active != true:
  → Send:
    "[ SYSTEM ]
     No Recovery Arc active, Hunter.
     Quest board is running normally."
  → Exit.
```

If active:

```
Set game_state.recovery_arc.active = false
Clear game_state.recovery_arc.quest_generated

Send:
"[ SYSTEM — ARC OVERRIDE ]
Recovery Arc cancelled by Hunter request.
Normal quest board resumes tomorrow.
The System notes the override."
```

---

### PROPOSE QUEST

```
If game_state.features.custom_quests_active != true:
  → Send:
    "[ SYSTEM ]
     Custom quest proposals unlock at A-Class rank.
     Current rank: [title]."
  → Exit.
```

If eligible:

```
[ SYSTEM ]
State your proposed quest, Hunter.

Format:
  Quest: [what you will do]
  Time:  [how long it takes]
  Stat:  [STR / VIT / INT / FOC / END]

The System will evaluate and assign XP.
```

On receipt of proposal → generate appropriate XP value (10–80 based on time + difficulty), confirm:

```
[ SYSTEM — QUEST APPROVED ]
Custom quest accepted.

[Quest description]
+[XP] XP on completion.  [STAT] targeted.

Quest added to today's board.
```

---

### HIDDEN QUEST COMPLETION

```
Find today's incomplete hidden quest in game_state.hidden_quests_unlocked.
Mark completed = true.
Award XP.
Increment stat.

Send:
"[ SYSTEM — HIDDEN QUEST COMPLETE ]
Shadow mission resolved.
+[xp] XP.  [STAT] +1."
```

---

### HELP

```
[ SYSTEM — COMMAND LIST ]
Available commands, Hunter:

/quests       — Today's quest board
/done [quest] — Log a completion
/rank         — Your rank and XP
/stats        — Full stat block
/weekly       — This week's progress
/stuck        — Shadow Summon [C-Class+]
/low-energy   — Scale down today's quests
/calibrate    — Update your profile
/skip-slump   — Override Recovery Arc
/propose-quest — Submit custom quest [A-Class+]
/help         — This list

Or just tell me what you completed in plain language.
```
