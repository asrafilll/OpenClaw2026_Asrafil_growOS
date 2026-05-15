# GrowOS — Agent Blueprint

> **OpenClaw Agenthon 2026** · Education / Productivity · ADHD-first · Multi-agent · Telegram-first · OpenClaw / Hermes

**One sentence:** GrowOS membantu anak muda produktif yang struggle konsisten menyelesaikan masalah decision fatigue dan kurang struktur harian dengan AI agent otonom yang jadi game master personal layaknya System di Solo Levelling.

---

## 01 — Agent Architecture

Five specialized agents form one continuous autonomous loop. **Agents 03 and 04** are the critical differentiators — they are what makes this a true agent, not a scheduler.

---

### AGENT 01 — Onboarding Agent

**Trigger:** First launch, one-time

Conducts a structured intake: name, weekly goals, work hours, wake/sleep schedule, physical condition (fitness level, injuries, sedentary job, etc.), and ADHD/focus notes. Checks on every first interaction whether `user_profile.md` exists and is complete — if not, runs onboarding automatically before anything else.

**Writes:** `user_profile.md` — the memory file all other agents read from. Updates allowed any time via `"update profile"` command.

**Tools:** `form_intake` · `profile_writer` · `memory_store` · `profile_validator`

---

### AGENT 02 — Sunday Planner Agent

**Trigger:** Every Sunday 19:00

Reads user profile + last week's completion log. Generates Mon–Fri quest board: **3 daily quests each** (Main, Side, Health). Assigns XP values proportional to difficulty. Writes `weekly_plan.md`. Delivers Monday morning briefing at 07:00.

**Tools:** `goal_decomposer` · `calendar_write` · `memory_read` · `telegram_send`

---

### AGENT 03 ★ CORE — Nudge Agent

**Trigger:** Fixed daily schedule (07:00 / 13:00 / 20:00)

Fires 3 times daily with context-aware, personalized messages. Reads user profile to tailor the "why" for every nudge.

| Time  | Message                                                                           |
| ----- | --------------------------------------------------------------------------------- |
| 07:00 | Today's quests + weather-aware adjustments + System-tone opener                   |
| 13:00 | Post-lunch movement reminder with science-backed reason personalized from profile |
| 20:00 | Evening check-in prompt                                                           |

**Tools:** `scheduler_cron` · `weather_api` · `profile_reader` · `llm_writer` · `telegram_send`

---

### AGENT 04 ★ CORE — Quest Tracker + Adaptation Agent

**Trigger:** User reply + nightly 21:00 + nightly 22:00

Listens for quest completions via natural language. Awards XP, updates streaks.

- **21:00** — if no check-in reply detected, fires a gentle proactive follow-up autonomously
- **22:00** — nightly loop: (1) analyzes 2-day completion pattern → triggers Recovery Arc if rate < 40%; (2) writes structured `adjustment_log.md` entry for Friday Review

**Tools:** `completion_listener` · `xp_engine` · `pattern_analyzer` · `slump_detector` · `recovery_arc_generator` · `difficulty_adjuster` · `memory_write` · `telegram_send`

---

### AGENT 05 — Friday Review Agent

**Trigger:** Every Friday 20:00

Pulls `adjustment_log.md` + full week log → generates narrative recap: XP earned, streaks, stat gains, wins, one honest observation (no harsh language), and a recommendation for next week. Grants rank-up if thresholds are met. Writes `weekly_log.md`.

**Tools:** `log_reader` · `report_generator` · `rank_evaluator` · `memory_write` · `telegram_send`

---

## 02 — Onboarding Flow

Runs automatically when `user_profile.md` is missing or incomplete. The agent validates the profile on every first interaction — no manual trigger needed.

### Validation logic

```
on_message_received():
  if not exists(user_profile.md) or profile_incomplete():
    → run onboarding flow
  else:
    → normal agent loop
```

### Onboarding questions (in order)

```
[ SYSTEM — INITIALIZING ]
Hunter detected. No profile found.
Beginning registration sequence.

1. IDENTITY
   "What's your name, Hunter?"

2. WEEKLY GOALS
   "What are your top 1–3 goals this week?
    (e.g. finish project, read 3x, sleep by 23:00)"

3. FITNESS LEVEL
   "How would you rate your current fitness level?
    [1] Sedentary — mostly desk work, rarely exercise
    [2] Light — walk occasionally, some movement
    [3] Moderate — exercise 2–3x a week
    [4] Active — regular training, consistent routine"

4. PHYSICAL CONDITION
   "Any physical notes I should know?
    (e.g. bad back, knee injury, recovering from illness — or type 'none')"

5. FITNESS GOAL
   "What's your body goal?
    [1] Just move more — break sedentary habits
    [2] Lose weight / get leaner
    [3] Build strength / muscle
    [4] Improve endurance / cardio
    [5] Recover / rehabilitate"

6. WORK SCHEDULE
   "What are your usual working hours?
    (e.g. 09:00–17:00, or flexible)"

7. WAKE / SLEEP
   "What time do you usually wake up and sleep?
    (e.g. wake 07:00, sleep 23:00)"

8. ENERGY PATTERN
   "When do you feel most focused during the day?
    [1] Morning person — peak energy before noon
    [2] Afternoon — hit my stride after lunch
    [3] Night owl — best focus after 20:00
    [4] Unpredictable — varies day to day"

9. ADHD / FOCUS
   "Do you struggle with focus, task-switching, or getting started?
    [1] Yes, significantly
    [2] Sometimes
    [3] Not really"

[ SYSTEM ]
Profile registered. Welcome, Hunter.
Your first quest board will be ready Sunday evening.
Type 'help' any time to summon assistance.
```

### Profile written to `user_profile.md`

```markdown
# Hunter Profile

name: Arya
weekly_goals:

- Ship hackathon demo by Friday
- Morning stretch 3x
- Sleep before 23:00
  fitness_level: sedentary
  physical_notes: lower back stiffness
  fitness_goal: move_more
  work_hours: 09:00–18:00
  wake_time: 07:00
  sleep_time: 23:00
  energy_pattern: morning
  adhd_mode: true
  onboarding_complete: true
  created_at: 2026-05-15
```

---

## 03 — Autonomous Daily Loop

What the agent does every single day, entirely unprompted.

| Time                | Behaviour                                                       | Type                    |
| ------------------- | --------------------------------------------------------------- | ----------------------- |
| 07:00               | Morning briefing — today's quests, weather check, System opener | Scheduled               |
| 13:00               | Post-lunch movement reminder — personalized why from profile    | Scheduled               |
| 20:00               | Evening check-in — which quests did you complete?               | Scheduled               |
| 21:00 _(if silent)_ | Proactive gentle follow-up — no reply detected                  | **Autonomous**          |
| 22:00               | Nightly adaptation — difficulty adjust + journal write          | **Autonomous**          |
| 22:00+ _(if slump)_ | Recovery Arc unlocked — normal board suspended                  | **Autonomous decision** |

---

## 04 — Autonomy Deep Dive

### 4a — Recovery Arc (Autonomous Decision)

The agent detects a slump and invents a new quest type on its own — without the user asking. This is emergent, context-driven decision-making.

```
nightly_loop() @ 22:00:
  if completion_rate(last_2_days) < 40%:
    → classify state: SLUMP
    → generate Recovery Arc quest: 1 task, max 5 min, +100 XP
    → set recovery_arc_active = true in memory
    → suspend normal quest board for tomorrow
    → send message:

[ SYSTEM — RECOVERY ARC UNLOCKED ]
Two days below threshold detected. Normal quests suspended.
Tomorrow: one quest. One win. That's the mission.
+100 XP on completion. The arc begins now.
```

> **Why this matters for judges:** The agent makes a classification decision (normal vs. slump), generates content that wasn't pre-planned, and autonomously overrides its own schedule. That is genuine agent reasoning.

---

### 4b — Nightly Adjustment Journal (Memory Chain)

Every night at 22:00, Agent 04 writes a structured journal entry to `adjustment_log.md`. The Friday Review Agent reads this file — making the weekly recap genuinely data-driven.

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
- Health quest: difficulty increase eligible next week

friday_review_flags:

- Flag: reading consistency needs attention
- Flag: late-night main quest pattern — suggest time-blocking
- Positive: 3-day movement streak — acknowledge in review
```

> The Friday Review Agent reads this and produces: _"You skipped reading 3x — your INT growth slowed. Next week I'm dropping it to 10 pages to rebuild the habit."_ That's a smart review, not a number summary.

---

## 05 — The System Voice

Every message is written in-character as **The System** from Solo Levelling — terse, purposeful, game-like.

```
[ SYSTEM — MON 07:00 ]
New week. New quests. Welcome back, Hunter.

Main Quest:    Ship the hackathon demo — deadline Friday 23:00
Side Quest:    Read 20 pages of your current book (3x this week)
Health Quest:  Morning stretch — 10 min before screens

Complete all three today for +200 XP bonus.
Current rank: D-Class Hunter  |  Weekly XP: 0 / 500
```

```
[ SYSTEM — 13:00  MOVEMENT ALERT ]
Hunter. Time to move.

Stand up. Walk for 5 minutes.

Why now: Post-meal movement reduces glucose spike by ~30%
and prevents the afternoon energy crash. Your profile notes
a sedentary work pattern. This is your antidote.

+40 XP on completion. Reply "done" to log.
```

```
[ SYSTEM — QUEST COMPLETE ]
+40 XP earned.  VIT +1.  4-day movement streak active.

Hidden quest unlocked: Shadow Recovery
No screens after 22:00 tonight.  +60 XP.
```

---

## 06 — ADHD-First Design

Built for brains that need a different kind of system.

| Principle                   | How it works                                                                      |
| --------------------------- | --------------------------------------------------------------------------------- |
| **No penalties, ever**      | Skipped quests logged as observations, not failures                               |
| **Energy-based adaptation** | "low energy today" → agent scales down all quests + boosts XP                     |
| **Shadow Summon**           | "help, I'm stuck" → immediate micro-quest (2 min max) + body-doubling prompt      |
| **Auto difficulty scaling** | 3 consecutive skips → quest shortened + XP increased, not punished                |
| **Variable rewards**        | Hidden quests unlock randomly — novelty maintains dopamine engagement             |
| **Fitness-aware quests**    | Movement quests adapt to user's fitness level and physical condition from profile |

---

## 07 — Gamification & Progression

### Character Stats

| Stat    | Full name    | Grows from                |
| ------- | ------------ | ------------------------- |
| **STR** | Strength     | Workout quests            |
| **VIT** | Vitality     | Movement + sleep quests   |
| **INT** | Intelligence | Learning + reading quests |
| **FOC** | Focus        | Deep work streaks         |
| **END** | Endurance    | Consistency streaks       |

### Rank System

| Rank | Title          | Requirement               | Unlock             |
| ---- | -------------- | ------------------------- | ------------------ |
| E    | E-Class Hunter | 0 XP — starting rank      | Basic quests       |
| D    | D-Class Hunter | 500 XP + 3-day streak     | Side Quests        |
| C    | C-Class Hunter | 1,500 XP + 7-day streak   | Shadow Summon      |
| B    | B-Class Hunter | 3,000 XP + 14-day streak  | Hidden Quests      |
| A    | A-Class Hunter | 6,000 XP + 30-day streak  | Custom quest types |
| S    | S-Class Hunter | 12,000 XP + 60-day streak | Full System access |

---

## 08 — Tech Stack

| Component       | Choice                                                                                     | Why                                                                                                   |
| --------------- | ------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------- |
| Agent framework | OpenClaw / Hermes                                                                          | Native scheduling, persistent memory, autonomous loops                                                |
| Interface       | Telegram Bot API                                                                           | Real push notifications, easiest bot API, clean demo                                                  |
| Memory          | Markdown files (`user_profile.md`, `weekly_plan.md`, `adjustment_log.md`, `weekly_log.md`) | Simple, inspectable, demo-friendly — the agent's field journal                                        |
| LLM             | Claude Sonnet (`claude-sonnet-4-20250514`)                                                 | All message generation, adaptation logic, quest writing. System prompt locks the Solo Levelling voice |
| External tools  | OpenWeatherMap API                                                                         | Outdoor quest adjustment if raining                                                                   |
| Dashboard       | Streamlit                                                                                  | Level bar, XP chart, stat radar — for demo and pitch                                                  |

---

## 09 — 12-Hour Build Plan

| Hours      | Task                                | Notes                                                                            |
| ---------- | ----------------------------------- | -------------------------------------------------------------------------------- |
| 0–1h       | Scaffold + Onboarding Agent ★       | Repo, Telegram bot, `user_profile.md` schema, intake flow with profile validator |
| 1–3h       | Core scheduler + Nudge Agent ★      | Cron for 07:00 / 13:00 / 20:00. **Verify scheduling works first**                |
| 3–5h       | Quest Tracker + Adaptation logic ★  | Completion listener, XP engine, 21:00 proactive follow-up, difficulty adjuster   |
| 5–6h       | Recovery Arc + Nightly Journal ★    | Slump detector, Recovery Arc generator, `adjustment_log.md` writer               |
| 6–7h       | Shadow Summon + energy mode         | "help, I'm stuck" micro-quest. "low energy" quest scaling                        |
| 7–7.5h     | Weather API + gamification          | XP system, stat tracking, rank evaluator, hidden quest unlock                    |
| 7.5–8.5h   | Sunday Planner + Friday Review      | Weekly generation, reads `adjustment_log.md` for smart recap                     |
| 8.5–9.5h   | Streamlit dashboard                 | Level bar, XP chart, stat radar, completion rate                                 |
| 9.5–10.5h  | Pre-seed demo data + record video ★ | 4-day history: Sunday setup → slump on day 2 → Recovery Arc → Friday review      |
| 10.5–11.5h | README + pitch deck                 | 5 slides: Problem → Solution → Architecture → Features+Stack → Impact            |
| 11.5–12h   | Buffer: polish, test, submit        | Devpost, GitHub public verify, README check                                      |

> ★ = critical path. If anything slips, protect these four first.

---

## 10 — Success Metrics

| Dimension               | Measure                                                                       |
| ----------------------- | ----------------------------------------------------------------------------- |
| ⏱ Time saved            | Zero daily planning decisions — agent handles Mon–Fri structure automatically |
| 📈 Completion rate      | Weekly quest % logged and trended — agent shows improvement over time         |
| 🧘 Peace of mind        | User never wonders "what should I do today?" — The System always knows        |
| 💪 Physical consistency | Movement reminder at 13:00 daily — builds habit without willpower             |

---

## 11 — One-Sentence Pitch

> _"GrowOS membantu anak muda produktif yang struggle konsisten menyelesaikan masalah decision fatigue dan kurang struktur harian dengan AI agent otonom yang jadi game master personal layaknya System di Solo Levelling."_

---

_GrowOS — OpenClaw Agenthon 2026 · Education / Productivity · ADHD-first · Multi-agent_
