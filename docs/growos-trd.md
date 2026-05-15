# GrowOS — Technical Requirements Document

> **Hermes Agent Edition**
>
> OpenClaw Agenthon 2026 | Education / Productivity | ADHD-first | Multi-agent

---

## 0. Revision History

| Date       | Version | Author             | Notes                               |
| ---------- | ------- | ------------------ | ----------------------------------- |
| 2026-05-15 | 0.1     | Hermes (asrafilll) | Initial TRD from blueprint analysis |

---

## 1. Product Summary

**GrowOS** is an AI game master that turns daily life into a Solo Levelling-style quest board. It delivers adaptive daily quests, contextual movement nudges, and a full progression system — built from first principles for ADHD brains.

**Core promise:** The user never wonders "what should I do today?" The System always knows. The System always shows up.

**Tone:** Terse, purposeful, game-like. Every message is written in-character as _The System_ from Solo Levelling.

### Key Differentiators (for judging)

| Differentiator             | Category       | Why it matters                                                                                               |
| -------------------------- | -------------- | ------------------------------------------------------------------------------------------------------------ |
| Recovery Arc               | Autonomy (30%) | Agent autonomously detects slump, generates new quest type, overrides its own schedule — no user input       |
| Nightly Adjustment Journal | Autonomy (30%) | Structured reasoning data written nightly, consumed by Friday Review for genuinely intelligent recaps        |
| ADHD-first design          | Impact (20%)   | No penalties. Adaptive difficulty. Shadow Summon. Energy-based scaling. Built for the brain, not against it. |
| Solo Levelling voice       | Polish (15%)   | Distinctive, memorable tone. Not a generic productivity bot — a character.                                   |

---

## 2. Architecture Overview

### 2.1 Runtime Model

```
┌──────────────────────────────────────────────────────┐
│                    HERMES AGENT                       │
│                                                      │
│  ┌────────────┐   ┌────────────┐   ┌────────────┐   │
│  │  Gateway   │   │ Cron Jobs  │   │  Skills    │   │
│  │  Session   │   │ (6 jobs)   │   │ (1 skill)  │   │
│  │            │   │            │   │            │   │
│  │ Real-time  │   │ Fire on    │   │ GrowOS    │   │
│  │ onboarding │   │ schedule   │   │ skill with │   │
│  │ + commands │   │ + deliver  │   │ multiple   │   │
│  │ + replies  │   │ to Telegram│   │ modes      │   │
│  └─────┬──────┘   └─────┬──────┘   └─────┬──────┘   │
│        │                │                │          │
│        └────────────────┼────────────────┘          │
│                         │                           │
│              ┌──────────┴──────────┐                │
│              │   Shared State      │                │
│              │   (Files + Memory)  │                │
│              └─────────────────────┘                │
└──────────────────────────────────────────────────────┘
                         │
                         ▼
              ┌─────────────────────┐
              │   Telegram User     │
              │   (primary channel) │
              └─────────────────────┘
```

### 2.2 Agent Mapping

The blueprint's "five agents" map to **1 skill + 6 cron jobs** on Hermes:

| Blueprint Agent           | Hermes Implementation            | Trigger                         | Runs As         |
| ------------------------- | -------------------------------- | ------------------------------- | --------------- |
| AGENT 01 — Onboarding     | `GrowOS` skill → onboarding mode | First message / missing profile | Gateway session |
| AGENT 02 — Sunday Planner | Cron job + `GrowOS` skill        | Sunday 19:00                    | Cron            |
| AGENT 03 — Nudge          | 3 cron jobs + `GrowOS` skill     | 07:00 / 13:00 / 20:00 daily     | Cron            |
| AGENT 04 — Quest Tracker  | 2 cron jobs + `GrowOS` skill     | 21:00 / 22:00 daily             | Cron            |
| AGENT 05 — Friday Review  | Cron job + `GrowOS` skill        | Friday 20:00                    | Cron            |

### 2.3 Gateway Session vs Cron Jobs — Division of Labor

| Concern                                | Gateway Session               | Cron Jobs                        |
| -------------------------------------- | ----------------------------- | -------------------------------- |
| Onboarding conversation                | ✅ Handles interactive intake | ❌ Only checks if profile exists |
| User commands (/rank, /quests, /stuck) | ✅ Real-time handling         | ❌                               |
| Quest completion parsing               | ✅ Real-time "done" detection | ✅ Batch parsing at 22:00        |
| Scheduled messages (briefings, nudges) | ❌                            | ✅ Cron fires on schedule        |
| Nightly analysis + journal             | ❌                            | ✅ Cron at 22:00                 |
| Weekly planning + review               | ❌                            | ✅ Cron on Sunday / Friday       |

---

## 3. Data Model

### 3.1 Shared State Files

All state lives under `~/.hermes/data/GrowOS/`. This is the persistent "brain" shared between gateway and cron runs.

```
~/.hermes/data/GrowOS/
├── user_profile.md          # Human-readable profile (Agent 01 writes, all read)
├── weekly_plan.md           # Current week's quest board (Agent 02 writes, 03 reads)
├── adjustment_log.md        # Nightly journal — appended daily (Agent 04 writes, 05 reads)
├── weekly_log.md            # Weekly recap (Agent 05 writes)
├── game_state.json          # Active game state (XP, rank, streaks, quest status)
└── quest_history.json       # Completion records for pattern analysis
```

### 3.2 `game_state.json` Schema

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
    "date": "2026-05-15",
    "main": { "description": "...", "xp": 50, "completed": false },
    "side": { "description": "...", "xp": 30, "completed": false },
    "health": { "description": "...", "xp": 20, "completed": false }
  },
  "hidden_quests_unlocked": [],
  "bonus_xp_available": 0
}
```

### 3.3 `quest_history.json` Schema

```json
{
  "records": [
    {
      "date": "2026-05-15",
      "quests_completed": 2,
      "quests_total": 3,
      "completion_rate": 0.67,
      "xp_earned": 100,
      "details": {
        "main": { "completed": true, "time": "18:30" },
        "side": { "completed": false },
        "health": { "completed": true, "time": "13:10" }
      },
      "recovery_arc_day": false,
      "notes": "Side quest skipped. Main quest completed late."
    }
  ]
}
```

### 3.4 `adjustment_log.md` Format (appended nightly)

```markdown
## 2026-05-15 (Thursday)

completion_rate: 2/3 quests (67%)
slump_state: false
streak: 3 days active

pattern_notes:

- Side quest (reading) skipped 2x this week
- Health quest completed every day — strong VIT trend
- Main quest completed but delayed (submitted 22:30 vs target 18:00)

difficulty_delta:

- Side quest XP: +10 (50 → 60) to reinforce habit
- Main quest: no change
- Health quest: difficulty increase eligible (next week)

friday_review_flags:

- Flag: reading consistency needs attention
- Flag: late-night main quest pattern — suggest time-blocking
- Positive: 3-day movement streak — acknowledge in review
```

---

## 4. Feature Specifications

### 4.1 Onboarding (Agent 01)

**Mode:** Gateway session — real-time conversation.

**Trigger:** First message from user OR `user_profile.md` missing.

**Validation pattern (every skill entry point):**

```
Load skill → Check user_profile.md → Missing? → ONBOARDING MODE → Exists? → NORMAL MODE
```

**Conversation flow (adaptive, one question at a time):**

| #   | Question                               | Stores As                 | Powers                                 |
| --- | -------------------------------------- | ------------------------- | -------------------------------------- |
| 1   | "Hunter. State your name."             | `name`                    | All message personalization            |
| 2   | "What are your top 3 weekly goals?"    | `goals[]`                 | Quest generation pool                  |
| 3   | "Your work hours? (e.g., 09:00–18:00)" | `work_hours`              | Nudge timing, don't interrupt meetings |
| 4   | "When do you wake up? Sleep?"          | `wake_time`, `sleep_time` | Briefing timing, wrap-up before bed    |
| 5   | "Current fitness level?"               | `fitness_level`           | Health quest difficulty                |
| 6   | "Fitness goal?" (follow-up)            | `fitness_goal`            | Progress tracking                      |
| 7   | "Any physical notes? (bad back, etc.)" | `physical_notes`          | Movement quest personalization         |
| 8   | "When do you feel most focused? [1] Morning [2] Afternoon [3] Night owl [4] Unpredictable" | `energy_pattern` | Nudge timing, quest scheduling |
| 9   | "Do you struggle with focus, task-switching, or getting started? [1] Yes, significantly [2] Sometimes [3] Not really" | `adhd_mode` | ADHD-first design activation, Shadow Summon |
| 10  | "What tends to derail you?"            | `derailers[]`             | Recovery Arc triggers, Shadow Summon   |
| 11  | "Learning goals? (optional)"           | `learning_goals[]`        | INT stat quests                        |

**Completion:** Writes `user_profile.md` + initializes `game_state.json` as E-Class Hunter. Sends: _"Calibration complete. Your first quest board arrives Sunday at 19:00."_

**`user_profile.md` output schema (stable contract — all cron jobs read this):**

```markdown
# Hunter Profile

name: Arya
goals:
  - Ship hackathon demo by Friday
  - Read 3x per week
  - Sleep by 23:00
work_hours: "09:00–18:00"
wake_time: "07:00"
sleep_time: "23:00"
energy_pattern: morning          # morning | afternoon | night_owl | unpredictable
adhd_mode: true                  # true | false (drives ADHD-first feature activation)
fitness_level: sedentary         # sedentary | light | moderate | active
fitness_goal: move_more          # move_more | lose_weight | build_strength | endurance | recover
physical_notes: "lower back stiffness"
derailers:
  - "social media rabbit holes"
  - "perfectionism on starting tasks"
learning_goals:
  - "finish the book on systems thinking"
onboarding_complete: true
created_at: "2026-05-15"
updated_at: "2026-05-15"
```

**Re-onboarding:** User says "update profile" or "/calibrate" → agent re-asks any subset of questions.

### 4.2 Sunday Planner (Agent 02)

**Mode:** Cron job — Sunday 19:00.

**Inputs:** `user_profile.md`, last week's `quest_history.json`.

**Logic:**

1. Read profile → extract goals, fitness level, work schedule
2. Read last week's completion history → note which quest types were skipped
3. Generate Mon–Fri quest board (3 daily: Main / Side / Health)
4. Assign XP proportional to difficulty:
   - Main: 50 XP
   - Side: 30 XP
   - Health: 20 XP
5. Write `weekly_plan.md`
6. **Do not send now.** Cron pauses. A separate 07:00 Monday cron sends the briefing.

**Output:** `weekly_plan.md` with one table per day. Each day has 3 quests with descriptions and XP values.

### 4.3 Nudge Agent (Agent 03)

**Mode:** 3 cron jobs — 07:00, 13:00, 20:00 daily.

#### 07:00 — Morning Briefing

**Cron:** `0 7 * * *`  
**Inputs:** `weekly_plan.md`, `game_state.json`, `user_profile.md`  
**Logic:**

1. Read today's quests from `weekly_plan.md`
2. Check weather API (optional). If raining → replace any outdoor quest.
3. Format as System message: _"[ SYSTEM — MON 07:00 ] ... Main Quest: ... Side Quest: ... Health Quest: ... Rank: D-Class Hunter | Weekly XP: 0/500"_
4. Send to Telegram.

**Pitfall:** If it's Sunday or `weekly_plan.md` is missing → skip with a message: "No quest board found. Your Sunday Planner generates it tonight."

#### 13:00 — Movement Nudge

**Cron:** `0 13 * * *`  
**Logic:**

1. Read `user_profile.md` for physical notes → personalize movement quest.
2. Generate: _"[ SYSTEM — 13:00 MOVEMENT ALERT ] Hunter. Time to move. [personalized 5-min quest]. Why now: [science-backed reason]. +40 XP on completion. Reply 'done' to log."_
3. Send to Telegram.
4. Pre-log the movement quest in `game_state.json` as "pending" so the 22:00 tracker can detect completion.

#### 20:00 — Evening Check-in

**Cron:** `0 20 * * *`  
**Logic:**

1. Ask: _"Hunter. Report. Which quests did you complete today?"_
2. That's it. The 21:00 and 22:00 trackers handle the follow-up.

### 4.4 Quest Tracker + Adaptation (Agent 04)

**Mode:** 2 cron jobs — 21:00, 22:00 daily.

#### 21:00 — Proactive Follow-up (conditional)

**Cron:** `0 21 * * *`  
**Logic:**

1. Search today's session data via `session_search` for any user reply after 20:00 check-in.
2. If reply found → skip. User responded. ✅
3. If NO reply found → send: _"Hunter. No response detected. The System will check again at 22:00. Your quests remain open."_

**Note:** This fires 1 hour after the check-in. In the demo video, frame it as "end-of-day follow-up" — honest and clear.

#### 22:00 — Nightly Analysis + Journal

**Cron:** `0 22 * * *`  
**Inputs:** Everything. Full state read.  
**Logic (sequential):**

```
 1. PARSE REPLIES
    → Search today's session for user replies after 20:00
    → Natural language parse: "done main quest" / "finished reading" / "did the walk"
    → Mark completed quests in game_state.json

 2. AWARD XP
    → Add XP for each completed quest
    → Check bonus: all 3 quests? → +200 XP bonus
    → Increment relevant stats (STR/VIT/INT/FOC/END)
    → Update streak counter

 3. DETECT SLUMP
    → Read quest_history.json for last 2 days
    → If completion_rate < 40%:
       → Set recovery_arc.active = true
       → Generate 1 micro-quest (5 min max, +100 XP)  ★ AUTONOMOUS
       → Suspend tomorrow's quest board
       → Send Recovery Arc message to Telegram:
         "[ SYSTEM — RECOVERY ARC UNLOCKED ]
          Two days below threshold. Normal quests suspended.
          Tomorrow: one quest. One win. That's the mission.
          +100 XP on completion. The arc begins now."

 4. ADJUST DIFFICULTY
    → If a quest type skipped 3+ consecutive days → increase XP (carrot, not stick)
    → If a quest type completed every day → eligible for difficulty increase next week

 5. WRITE JOURNAL
    → Append tonight's entry to adjustment_log.md
    → Include: completion rate, slump state, pattern notes, difficulty deltas, friday_review_flags

 6. PERSIST STATE
    → Write updated game_state.json
    → Append to quest_history.json
```

**This is the most complex cron job. It's the heart of the agent.**

### 4.5 Friday Review (Agent 05)

**Mode:** Cron job — Friday 20:00.

**Inputs:** `adjustment_log.md` (all week's entries), `quest_history.json`, `game_state.json`

**Logic:**

1. Read the full week's adjustment log
2. Generate narrative recap:
   - Total XP earned
   - Current rank + progress toward next rank
   - Stat gains (STR +2, VIT +3, etc.)
   - Current streak
   - Wins (2–3 highlights)
   - One honest observation (no harsh language — ADHD-first)
   - Recommendation for next week
3. Evaluate rank-up: if XP and streak thresholds are met → promote
4. If rank-up: ceremony message with new title + unlocked features
5. Write `weekly_log.md`
6. Award rank-up bonus XP if applicable
7. Send full recap to Telegram

**The review is smarter than a stats dump because it reads `adjustment_log.md`.** It says things like: _"You skipped reading 3 times — INT growth slowed. Next week: 10 pages instead of 20 to rebuild the habit."_

---

## 5. Autonomous Behaviors (Judging Category: 30%)

### 5.1 Recovery Arc ★ Critical for Autonomy Score

| Attribute              | Implementation                                               |
| ---------------------- | ------------------------------------------------------------ |
| **Trigger**            | Automatic — 2-day completion rate < 40%, no user input       |
| **Classification**     | Agent decides: normal vs. slump                              |
| **Content generation** | Agent invents a recovery quest that didn't exist in the plan |
| **Schedule override**  | Agent suspends its own quest board for next day              |
| **Messaging**          | Agent proactively notifies user with narrative framing       |
| **Exit — completed**   | Recovery Arc quest marked done → set `recovery_arc.active = false` → normal quest board resumes next morning from `weekly_plan.md` |
| **Exit — not completed** | Recovery Arc stays active. 22:00 job regenerates a new micro-quest for the following day. No shame message — System just says "Arc continues." |
| **User override**      | `/skip-slump` → immediately sets `recovery_arc.active = false`, resumes normal board |

### 5.2 Nightly Adjustment Journal

| Attribute       | Implementation                                                |
| --------------- | ------------------------------------------------------------- |
| **Writing**     | Fully autonomous — fires every 22:00 without prompt           |
| **Structure**   | Fixed format: completion rate, slump, patterns, deltas, flags |
| **Purpose**     | Creates data chain for Friday Review to reason over           |
| **Persistence** | Appended nightly, never overwritten                           |

### 5.3 Proactive Follow-up (21:00)

| Attribute     | Implementation                                        |
| ------------- | ----------------------------------------------------- |
| **Detection** | Agent checks if user replied to 20:00 check-in        |
| **Decision**  | If silent → send follow-up. If replied → skip.        |
| **Autonomy**  | Conditional action based on environmental observation |

### 5.4 Adaptive Difficulty Scaling

| Attribute     | Implementation                                                |
| ------------- | ------------------------------------------------------------- |
| **Detection** | Quest type skipped 3+ consecutive times                       |
| **Response**  | Reduces quest scope + increases XP reward (carrot, not stick) |
| **Direction** | Always easier + more rewarding — never harder                 |

---

## 6. ADHD-First Design Constraints

These are **non-negotiable** — every feature must satisfy them.

| Principle                   | Implementation                                                                             |
| --------------------------- | ------------------------------------------------------------------------------------------ |
| **No penalties**            | Never lose XP, never lose rank, never shamed. Skipped quests = observations, not failures. |
| **Energy-based adaptation** | User says "low energy today" → all quests scale down, XP stays same or increases           |
| **Shadow Summon**           | User says "help, I'm stuck" → immediate 2-min micro-quest + body-doubling prompt           |
| **Auto difficulty scaling** | Quests get EASIER when skipped, not harder. Carrot, not stick.                             |
| **Variable rewards**        | Hidden quests unlock randomly. Novelty for dopamine without addiction loops.               |
| **Micro-wins**              | Every interaction returns XP, even small ones. Momentum over perfection.                   |

---

## 7. The System Voice — Tone Specification

Every message from the agent must conform to this voice. Loaded via the skill's system prompt.

### Rules

- **Terse.** No filler words. No "Hey there!" or "I hope you're doing well."
- **In-character.** Speak as _The System_, the game interface from Solo Levelling.
- **Bracketed headers.** `[ SYSTEM — DAY TIME ]` or `[ SYSTEM — QUEST COMPLETE ]`
- **Game terminology.** "Hunter", "quest", "rank", "XP", "stat", "unlocked". Never "task", "todo", "habit", "streak" (use "chain" or "active days").
- **No shame.** "Quest pending" not "you failed". "Two days below threshold" not "you're slacking".
- **Occasional _ding_.** Quest completion → immediate stat-up acknowledgment. Feels rewarding.

### Examples

**Good:**

```
[ SYSTEM — MON 07:00 ]
New week. New quests. Welcome back, Hunter.

Main Quest:    Ship the hackathon demo — deadline Friday 23:00
Side Quest:    Read 20 pages of your current book (3x this week)
Health Quest:  Morning stretch — 10 min before screens

Complete all three today for +200 XP bonus.
Current rank: D-Class Hunter  |  Weekly XP: 0 / 500
```

**Bad:**

```
Good morning! Here are your tasks for today:
1. Work on the demo
2. Read a book
3. Do some stretches

Have a great day! 🌟
```

### Message Types

| Type             | Header Pattern                       | When Used                |
| ---------------- | ------------------------------------ | ------------------------ |
| Morning briefing | `[ SYSTEM — DAY HH:MM ]`             | 07:00 daily              |
| Movement nudge   | `[ SYSTEM — HH:MM MOVEMENT ALERT ]`  | 13:00 daily              |
| Evening check-in | `[ SYSTEM — HH:MM CHECK-IN ]`        | 20:00 daily              |
| Quest complete   | `[ SYSTEM — QUEST COMPLETE ]`        | On "done" reply          |
| Stat gain        | `[ SYSTEM — STAT INCREASE ]`         | On XP threshold for stat |
| Rank-up          | `[ SYSTEM — RANK ASCENSION ]`        | On rank promotion        |
| Recovery Arc     | `[ SYSTEM — RECOVERY ARC UNLOCKED ]` | Slump detected           |
| Hidden quest     | `[ SYSTEM — HIDDEN QUEST UNLOCKED ]` | Random unlock            |
| Friday Review    | `[ SYSTEM — WEEKLY DEBRIEF ]`        | Friday 20:00             |

---

## 8. Telegram Commands (Gateway Session)

Optional but valuable for demo interactivity. Handled by the `GrowOS` skill in the gateway session.

| Command         | Function                                                   |
| --------------- | ---------------------------------------------------------- |
| `/rank`         | Show current XP, rank, stat breakdown, progress bar        |
| `/quests`       | Show today's quest board                                   |
| `/done [quest]` | Manually complete a quest (fallback when parsing fails)    |
| `/stuck`        | Trigger Shadow Summon — micro-quest + body-doubling prompt |
| `/low-energy`   | Scale down all quests for today, maintain XP               |
| `/calibrate`    | Re-run onboarding (update profile)                         |
| `/stats`        | Full stat block: STR, VIT, INT, FOC, END + streak          |
| `/weekly`       | Show this week's completion so far                         |
| `/skip-slump`   | User override: "I'm fine, resume normal quests"            |

---

## 9. Cron Job Schedule

All jobs use the `GrowOS` skill and deliver to Telegram.

| ID                | Schedule      | Prompt                                                                  | Notes                             |
| ----------------- | ------------- | ----------------------------------------------------------------------- | --------------------------------- |
| `GrowOS-morning`  | `0 7 * * *`   | Send today's quest briefing with System voice                           | Skips if Sunday or no plan        |
| `GrowOS-move`     | `0 13 * * *`  | Send personalized movement nudge                                        | Reads physical notes from profile |
| `GrowOS-checkin`  | `0 20 * * *`  | Send evening check-in question                                          | Simple — tracker handles rest     |
| `GrowOS-followup` | `0 21 * * *`  | If no reply to 20:00 check-in, send gentle follow-up                    | Conditional                       |
| `GrowOS-nightly`  | `0 22 * * *`  | Parse replies, award XP, detect slump, adjust difficulty, write journal | Most complex job                  |
| `GrowOS-planner`  | `30 19 * * 0` | Generate next week's quest board                                        | Reads completion history          |
| `GrowOS-review`   | `0 20 * * 5`  | Generate weekly recap + rank evaluation                                 | Reads adjustment_log.md           |

---

## 10. External Dependencies

| Dependency          | Purpose                   | Required?   | Fallback                          |
| ------------------- | ------------------------- | ----------- | --------------------------------- |
| Telegram Bot API    | Primary delivery          | ✅ Yes      | None — this is the channel        |
| OpenWeatherMap API  | Outdoor quest adjustment  | ❌ Optional | Skip outdoor quest, use generic   |
| Google Calendar API | Time-blocking suggestions | ❌ Optional | Skip, use work_hours from profile |
| Streamlit           | Demo dashboard            | ❌ Optional | Show screenshots in pitch deck    |

---

## 11. Build Plan (Estimated: 5–6 hours)

| Phase                   | Duration | Deliverable                                                                                                     |
| ----------------------- | -------- | --------------------------------------------------------------------------------------------------------------- |
| **0. Scaffold**         | 30 min   | Project dir, `game_state.json` + `quest_history.json` schemas, `GrowOS` skill skeleton, first cron job as proof |
| **1. Onboarding**       | 45 min   | Adaptive intake conversation, `user_profile.md` writer, validation pattern on every entry point                 |
| **2. Quest Generation** | 30 min   | Sunday Planner — reads profile + history → generates weekly board → writes `weekly_plan.md`                     |
| **3. Nudge Agent**      | 30 min   | Morning briefing, movement nudge, evening check-in — all 3 cron jobs with System voice formatting               |
| **4. Quest Tracker**    | 60 min   | Reply parsing (natural language), XP engine, streak counter, `game_state.json` updates                          |
| **5. Recovery Arc**     | 30 min   | Slump detection (< 40% 2-day), Recovery quest generation, board override, proactive message                     |
| **6. Nightly Journal**  | 20 min   | `adjustment_log.md` writer — structured entry with patterns, deltas, flags                                      |
| **7. Friday Review**    | 30 min   | Reads journal → narrative recap → rank evaluation → `weekly_log.md`                                             |
| **8. Slack Commands**   | 30 min   | `/rank`, `/quests`, `/done`, `/stuck`, `/low-energy` in gateway session                                         |
| **9. Test + Demo Data** | 30 min   | Seed 4-day history including slump on Day 2 → Recovery Arc on Day 3 → Friday Review on Day 5                    |
| **10. Dashboard**       | 45 min   | Streamlit — XP bar, stat radar, weekly chart. Demo-ready.                                                       |
| **11. Polish + Submit** | 30 min   | README, pitch deck (5 slides), Devpost, GitHub public                                                           |

---

## 12. Success Metrics

| Metric                          | Target                                       | Measurement                                                   |
| ------------------------------- | -------------------------------------------- | ------------------------------------------------------------- |
| Zero daily planning             | User never manually plans tasks              | Agent handles 100% of quest generation                        |
| Completion rate tracked         | Weekly % visible in review                   | `quest_history.json` trend                                    |
| Always present                  | System never misses a scheduled message      | Cron uptime = 100% of scheduled ticks                         |
| No shame                        | Zero penalty messages in logs                | Audit all agent messages for compliance with ADHD-first rules |
| Recovery Arc fires autonomously | Triggers on 2-day slump without user request | Test with seeded history                                      |

---

## 13. Risks & Mitigations

| Risk                                          | Severity   | Mitigation                                                                                                           |
| --------------------------------------------- | ---------- | -------------------------------------------------------------------------------------------------------------------- |
| Reply parsing is brittle                      | **High**   | Accept structured format: "done main" / "done side" / "done health". Fallback: `/done` command.                      |
| `session_search` from cron can't find replies | **Medium** | Test first. If unreliable, store reply check log in a JSON file that gateway session writes to. Cron reads the file. |
| Recovery Arc false positives                  | **Medium** | 2-day window. Add "/skip-slump" user override. Consider 3-day window if false positives in testing.                  |
| Weather API failure blocks briefing           | **Low**    | Make weather optional. On API failure → skip outdoor adjustment, deliver briefing as-is.                             |
| Cron timezone mismatch                        | **Low**    | Verify system timezone matches user's. Document in setup.                                                            |
| Judges evaluating on OpenClaw features        | **Medium** | Manually created to share. Focus judging narrative on autonomy + ADHD design, not framework specifics.               |
