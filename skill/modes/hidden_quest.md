# Hidden Quest — Generation & Trigger Logic

Hidden quests are surprise bonus missions that appear without warning. They require B-Class rank or above.

Referenced by: `nightly_analysis.md` (Step 2 — after awarding XP for completions)

---

## Eligibility check

```
If game_state.features.hidden_quests_active != true → skip entirely. Do not generate.
If game_state.recovery_arc.active == true → skip. Recovery Arc takes priority.
```

---

## Trigger conditions

A hidden quest can trigger when **at least one quest was completed today**. It does not trigger on zero-completion days.

Roll probability based on streak length:

| Streak | Trigger chance |
|--------|---------------|
| 1–3 days | 10% |
| 4–7 days | 20% |
| 8–14 days | 30% |
| 15+ days | 40% |

To simulate probability: generate a random integer 1–100. If the value falls within the trigger range → generate a hidden quest.

Maximum one hidden quest per day. If a hidden quest was already sent today (check `game_state.hidden_quests_unlocked` for today's date) → skip.

---

## Quest generation

Hidden quests must be:
- **Completable tonight** (before sleep time from user profile)
- **Short** — 2–15 minutes max
- **Surprising** — not a repeat of today's main/side/health quest
- **Tied to a stat** — each hidden quest targets one specific stat

Generate based on the Hunter's profile and today's completion context:

### Categories and examples

| Category | Stat | Examples |
|----------|------|---------|
| Focus ritual | FOC | "No screens for 30 minutes before bed tonight." / "Write one sentence about what you learned today." |
| Body reset | VIT | "10 slow deep breaths. Right now." / "Stretch your neck and shoulders for 2 minutes." |
| Mind feed | INT | "Read one article on a topic unrelated to work." / "Watch one 5-minute educational video." |
| Strength micro | STR | "20 pushups. Any form. Just do it." / "Wall sit for 60 seconds." |
| Endurance chain | END | "Log your mood for today in one word. Build the self-awareness chain." |
| Shadow recovery | VIT | "No screens after [sleep_time - 1 hour]. +60 XP." |

Choose the category based on which stat is lowest in `game_state.stats`. If tied, choose randomly.

---

## Sending the hidden quest

```
[ SYSTEM — HIDDEN QUEST UNLOCKED ]
A shadow mission has appeared, Hunter.

[Quest description] — +[XP] XP

Time window: complete before [sleep_time].
Reply "done" to log. This quest leaves no trace if ignored.
```

XP values for hidden quests: 40–80 XP (randomize within range based on difficulty).

---

## Logging

After sending:

```
Append to game_state.hidden_quests_unlocked:
{
  "date": "YYYY-MM-DD",
  "description": "[quest text]",
  "xp": [N],
  "stat": "[stat name]",
  "completed": false
}
```

When the Hunter replies "done" (parsed in gateway session or next nightly):
```
Set completed = true
Award XP
Increment stat
Send: "[ SYSTEM — HIDDEN QUEST COMPLETE ] +[XP] XP. [STAT] +1."
```

---

## Notes

- Hidden quests are never mandatory. "This quest leaves no trace if ignored." — ADHD-first: no guilt, no penalty.
- Never generate a hidden quest that requires equipment, travel, or significant time commitment.
- The randomness is the point — novelty maintains dopamine engagement for ADHD brains.
