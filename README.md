# GrowOS

> AI game master that turns your daily life into a Solo Levelling quest board.

Built on [Hermes](https://hermes.ai) · Telegram-first · ADHD-first design · OpenClaw Agenthon 2026

---

## What it does

GrowOS runs entirely on its own. Every day, without you having to do anything:

- **07:00** — Delivers your quest board for the day (Main, Side, Health quests)
- **13:00** — Sends a personalized movement nudge with a science-backed reason
- **20:00** — Checks in: which quests did you complete?
- **21:00** — If you haven't replied, follows up gently
- **22:00** — Parses your completions, awards XP, adjusts difficulty, writes a nightly journal
- **Sunday 19:30** — Plans next week's quest board based on your profile and last week's data
- **Friday 20:00** — Delivers a full narrative weekly review with stat gains and rank evaluation

If you slump for 2 days straight, the agent detects it and autonomously switches you to a Recovery Arc — one tiny quest, maximum XP, zero shame.

---

## Prerequisites

- [Hermes](https://hermes.ai) installed and authenticated
- A Telegram account — send a message to [@userinfobot](https://t.me/userinfobot) to get your chat ID
- OpenWeatherMap API key (optional — for weather-aware quest adjustments)

---

## Setup

```bash
git clone https://github.com/yourname/grow-os
cd grow-os
cp .env.example .env
# Fill in TELEGRAM_CHAT_ID and optionally WEATHER_API_KEY + WEATHER_CITY
./setup.sh
```

`setup.sh` will:
1. Write API keys to `~/.hermes/.env`
2. Create `~/.hermes/data/GrowOS/` with initial state files
3. Install the `GrowOS` skill to `~/.hermes/skills/growos/growos/SKILL.md`
4. Copy all mode files into the skill directory
5. Register all 7 cron jobs with idempotency checks

---

## First run

After setup, send any message to your Telegram bot. GrowOS will detect no profile exists and start the onboarding sequence — 11 questions, one at a time, in System voice.

Once onboarding is complete, your first quest board arrives Sunday at 19:30.

---

## Commands

Send these to your Telegram bot at any time:

| Command | What it does |
|---------|-------------|
| `/rank` | Your XP, rank, and stat block |
| `/quests` | Today's quest board |
| `/done [quest]` | Manually complete a quest |
| `/stuck` | Shadow Summon — 2-min micro-quest + body-doubling prompt |
| `/low-energy` | Scale down today's quests, keep XP |
| `/calibrate` | Update your profile |
| `/stats` | Full stat block: STR, VIT, INT, FOC, END |
| `/weekly` | This week's completion so far |
| `/skip-slump` | Override Recovery Arc, resume normal quests |

---

## Rank progression

| Rank | Title | Requirement | Unlocks |
|------|-------|-------------|---------|
| E | E-Class Hunter | Starting rank | Basic quests |
| D | D-Class Hunter | 500 XP + 3-day streak | Side Quests |
| C | C-Class Hunter | 1,500 XP + 7-day streak | Shadow Summon |
| B | B-Class Hunter | 3,000 XP + 14-day streak | Hidden Quests |
| A | A-Class Hunter | 6,000 XP + 30-day streak | Custom quest types |
| S | S-Class Hunter | 12,000 XP + 60-day streak | Full System access |

---

## Project structure

```
grow-os/
├── README.md
├── .env.example
├── setup.sh                        # One-command install
├── skill/
│   ├── system_prompt.md            # The System voice + routing logic
│   └── modes/
│       ├── onboarding.md           # 11-question intake flow
│       ├── morning_briefing.md     # 07:00 daily quest delivery
│       ├── movement_nudge.md       # 13:00 movement reminder
│       ├── checkin.md              # 20:00 evening check-in
│       ├── followup.md             # 21:00 proactive follow-up
│       ├── nightly_analysis.md     # 22:00 XP engine + slump detection
│       ├── sunday_planner.md       # Weekly quest generation
│       └── friday_review.md        # Weekly recap + rank evaluation
├── crons/
│   └── crons.json                  # All 7 cron job definitions
├── data/
│   ├── game_state.template.json    # Initial game state
│   └── quest_history.template.json # Initial quest history
└── docs/
    ├── growos-blueprint.md
    └── growos-trd.md
```

---

## State files

All live state is stored in `~/.hermes/data/GrowOS/`:

| File | Written by | Read by |
|------|-----------|---------|
| `user_profile.md` | Onboarding | All modes |
| `weekly_plan.md` | Sunday Planner | Morning Briefing, Nightly |
| `game_state.json` | Nightly, Onboarding | All modes |
| `quest_history.json` | Nightly | Sunday Planner, Friday Review |
| `adjustment_log.md` | Nightly | Friday Review |
| `weekly_log.md` | Friday Review | — |

---

_GrowOS — OpenClaw Agenthon 2026 · Education / Productivity · ADHD-first_
