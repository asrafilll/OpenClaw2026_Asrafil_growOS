#!/usr/bin/env python3
"""
GrowOS — Demo Seed Data Script

Writes a realistic 5-day history to the GrowOS data directory so the
dashboard and Friday Review have compelling data for the demo video.

Story arc:
  Monday    May 11  — Strong start. 3/3 quests. 300 XP.
  Tuesday   May 12  — Slump begins. 1/3 quests. 20 XP.
  Wednesday May 13  — Slump deepens. 0/3 quests. 0 XP. Recovery Arc triggers at 22:00.
  Thursday  May 14  — Recovery Arc. 1 micro-quest completed. 100 XP. Arc resolves.
  Friday    May 15  — Normal board resumes. Friday Review fires tonight.

Run: python scripts/seed_demo_data.py
Run with --force to overwrite existing data.
"""

import json
import os
import sys
import argparse
from pathlib import Path
from datetime import datetime, date, timedelta

# ─────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────

DATA_DIR = Path(os.environ.get("GROWOS_DATA_DIR", Path.home() / ".hermes/data/GrowOS"))

HUNTER_NAME = "Arya"

# Pin dates to the demo week (adjust if needed)
MONDAY    = date(2026, 5, 11)
TUESDAY   = date(2026, 5, 12)
WEDNESDAY = date(2026, 5, 13)
THURSDAY  = date(2026, 5, 14)
FRIDAY    = date(2026, 5, 15)

# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

def fmt(d: date) -> str:
    return d.strftime("%Y-%m-%d")

def dayname(d: date) -> str:
    return d.strftime("%A")

def write_file(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    print(f"  ✓ {path.relative_to(DATA_DIR.parent.parent) if DATA_DIR.parent.parent in path.parents else path}")

def write_json(path: Path, data: dict):
    write_file(path, json.dumps(data, indent=2))

# ─────────────────────────────────────────────
# Data
# ─────────────────────────────────────────────

def user_profile() -> str:
    return f"""# Hunter Profile

name: {HUNTER_NAME}
goals:
  - Ship GrowOS hackathon demo by Friday
  - Read 20 pages per day (3x per week)
  - Sleep before 23:00
work_hours: "09:00–18:00"
wake_time: "07:00"
sleep_time: "23:00"
energy_pattern: morning
adhd_mode: true
fitness_level: sedentary
fitness_goal: move_more
physical_notes: "lower back stiffness — avoid forward bends"
derailers:
  - social media rabbit holes
  - perfectionism on starting tasks
  - context switching mid-session
learning_goals:
  - finish the book on systems thinking
onboarding_complete: true
created_at: "{fmt(MONDAY)}"
updated_at: "{fmt(MONDAY)}"
"""


def weekly_plan() -> str:
    return f"""# Weekly Quest Board — Week of {fmt(MONDAY)}

Generated: {fmt(MONDAY - timedelta(days=1))} at 19:30
Hunter: {HUNTER_NAME}  |  Rank: E-Class Hunter

---

## Monday {fmt(MONDAY)}

**Main Quest:** Set up the GrowOS project scaffold and get the first cron job firing — 50 XP
**Health Quest:** Morning stretch — 10 min before opening laptop — 20 XP

---

## Tuesday {fmt(TUESDAY)}

**Main Quest:** Build the Onboarding Agent — profile intake + user_profile.md writer — 50 XP
**Health Quest:** Walk outside for 5 minutes after lunch — 20 XP

---

## Wednesday {fmt(WEDNESDAY)}

**Main Quest:** Build the Nudge Agent — all 3 cron jobs (07:00 / 13:00 / 20:00) — 50 XP
**Health Quest:** Morning stretch — 10 min before opening laptop — 20 XP

---

## Thursday {fmt(THURSDAY)}

**Main Quest:** Build Quest Tracker + nightly analysis loop — 50 XP
**Health Quest:** 5-minute walk after lunch — 20 XP

---

## Friday {fmt(FRIDAY)}

**Main Quest:** Seed demo data, record video, write README — 50 XP
**Health Quest:** Morning stretch — 10 min before opening laptop — 20 XP
"""


def quest_history() -> dict:
    return {
        "records": [
            {
                "date": fmt(MONDAY),
                "quests_completed": 2,
                "quests_total": 2,
                "completion_rate": 1.0,
                "xp_earned": 70,
                "details": {
                    "main":   {"completed": True,  "time": "17:45"},
                    "side":   {"completed": False, "time": None},
                    "health": {"completed": True,  "time": "07:20"}
                },
                "recovery_arc_day": False,
                "streak_after": 1,
                "notes": "Strong start. Scaffold + smoke test working. Health quest done before laptop."
            },
            {
                "date": fmt(TUESDAY),
                "quests_completed": 1,
                "quests_total": 2,
                "completion_rate": 0.5,
                "xp_earned": 20,
                "details": {
                    "main":   {"completed": False, "time": None},
                    "side":   {"completed": False, "time": None},
                    "health": {"completed": True,  "time": "13:15"}
                },
                "recovery_arc_day": False,
                "streak_after": 2,
                "notes": "Main quest skipped — got stuck on profile validation logic. Health quest done."
            },
            {
                "date": fmt(WEDNESDAY),
                "quests_completed": 0,
                "quests_total": 2,
                "completion_rate": 0.0,
                "xp_earned": 0,
                "details": {
                    "main":   {"completed": False, "time": None},
                    "side":   {"completed": False, "time": None},
                    "health": {"completed": False, "time": None}
                },
                "recovery_arc_day": False,
                "streak_after": 2,
                "notes": "Zero completions. 2-day average: 25% < 40%. Recovery Arc triggered at 22:00."
            },
            {
                "date": fmt(THURSDAY),
                "quests_completed": 1,
                "quests_total": 1,
                "completion_rate": 1.0,
                "xp_earned": 100,
                "details": {
                    "main":   {"completed": False, "time": None},
                    "side":   {"completed": False, "time": None},
                    "health": {"completed": False, "time": None},
                    "recovery": {"completed": True, "time": "15:30", "description": "Open the project. Write one function. Close it."}
                },
                "recovery_arc_day": True,
                "streak_after": 3,
                "notes": "Recovery Arc quest completed at 15:30. Arc resolved. Normal board resumes Friday."
            }
        ]
    }


def game_state() -> dict:
    return {
        "rank": "E",
        "title": "E-Class Hunter",
        "xp": 190,
        "xp_to_next_rank": 500,
        "stats": {
            "STR": 0,
            "VIT": 3,
            "INT": 0,
            "FOC": 1,
            "END": 2
        },
        "streak": {
            "current": 3,
            "longest": 3,
            "last_active_date": fmt(THURSDAY)
        },
        "recovery_arc": {
            "active": False,
            "started_date": fmt(WEDNESDAY),
            "trigger_reason": "2-day completion rate below 40% (Mon: 50%, Wed: 0% → avg 25%)",
            "quest_generated": None
        },
        "todays_quests": {
            "date": fmt(FRIDAY),
            "main":   {"description": "Seed demo data, record video, write README", "xp": 50, "completed": False},
            "side":   {"description": None, "xp": 30, "completed": False},
            "health": {"description": "Morning stretch — 10 min before opening laptop", "xp": 20, "completed": False}
        },
        "hidden_quests_unlocked": [],
        "bonus_xp_available": 0,
        "last_checkin_reply": None,
        "difficulty_modifiers": {
            "main":   1.0,
            "side":   1.0,
            "health": 1.0
        },
        "consecutive_skips": {
            "main":   2,
            "side":   0,
            "health": 1
        },
        "features": {
            "side_quests_active":    False,
            "shadow_summon_active":  False,
            "hidden_quests_active":  False,
            "custom_quests_active":  False,
            "full_access":           False
        }
    }


def adjustment_log() -> str:
    return f"""## {fmt(MONDAY)} (Monday)

completion_rate: 2/2 quests (100%)
slump_state: false
recovery_arc_active: false
streak: 1 days active

pattern_notes:
- Main quest completed on time (17:45) — good pace for Day 1
- Health quest done before laptop — strong VIT habit forming
- No side quests yet (E-Class — unlocks at D-Class)

difficulty_delta:
- main: no change
- health: no change

friday_review_flags:
- Positive: First day complete. 100% completion rate. Clean start.
- Positive: Health quest before screens — habit to reinforce.

parse_notes: clean


---

## {fmt(TUESDAY)} (Tuesday)

completion_rate: 1/2 quests (50%)
slump_state: false
recovery_arc_active: false
streak: 2 days active

pattern_notes:
- Main quest skipped — logged "got stuck on validation logic"
- Health quest completed at 13:15 after movement nudge
- Main quest skip pattern starting (1x this week)

difficulty_delta:
- main: no change (1 skip — threshold is 3 consecutive)
- health: no change

friday_review_flags:
- Flag: Main quest skipped — task initiation may be the blocker, not motivation
- Positive: Health quest completed both days — VIT chain holding

parse_notes: clean


---

## {fmt(WEDNESDAY)} (Wednesday)

completion_rate: 0/2 quests (0%)
slump_state: true
recovery_arc_active: true
streak: 2 days active

pattern_notes:
- Zero completions today
- 2-day average (Tue + Wed): (50% + 0%) / 2 = 25% — below 40% threshold
- SLUMP DETECTED at 22:00
- Recovery Arc generated: "Open the project. Write one function. Close it."
- Normal quest board suspended for Thursday

difficulty_delta:
- main: consecutive skips now at 2 (one more = XP increase)
- health: consecutive skips now at 1

friday_review_flags:
- Flag: Two-day slump. Main quest skipped both days — pattern is task initiation, not lack of time
- Flag: Health quest broke on Day 3 — energy or motivation drop
- Positive: Streak preserved per ADHD-first rules — no chain broken

parse_notes: no reply received after 20:00 check-in or 21:00 follow-up


---

## {fmt(THURSDAY)} (Thursday)

completion_rate: 1/1 quests (100%)
slump_state: false
recovery_arc_active: false
streak: 3 days active

pattern_notes:
- Recovery Arc quest completed at 15:30: "Open the project. Write one function. Close it."
- Arc resolved. Normal board resumes Friday.
- +100 XP awarded. FOC +1.
- Hunter self-reported: "did it, felt easier than expected"

difficulty_delta:
- No standard quests today (Recovery Arc day)
- Main quest XP flagged for +10 increase next week (3 consecutive skips across Tue/Wed + arc day)

friday_review_flags:
- Positive: Recovery Arc COMPLETED. Hunter broke the slump.
- Positive: Self-initiated completion at 15:30 — no nudge needed
- Recommendation: Lower main quest scope next week to rebuild momentum

parse_notes: clean — "done" reply received at 15:31
"""


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Seed GrowOS demo data")
    parser.add_argument("--force", action="store_true",
                        help="Overwrite existing data files")
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR,
                        help=f"GrowOS data directory (default: {DATA_DIR})")
    args = parser.parse_args()

    data_dir = args.data_dir
    data_dir.mkdir(parents=True, exist_ok=True)

    print()
    print("GrowOS — Seeding Demo Data")
    print(f"Directory: {data_dir}")
    print()

    files = {
        data_dir / "user_profile.md":      user_profile(),
        data_dir / "weekly_plan.md":        weekly_plan(),
        data_dir / "adjustment_log.md":     adjustment_log(),
    }
    json_files = {
        data_dir / "quest_history.json":    quest_history(),
        data_dir / "game_state.json":       game_state(),
    }

    skipped = 0
    for path, content in files.items():
        if path.exists() and not args.force:
            print(f"  ⚠ {path.name} already exists — use --force to overwrite")
            skipped += 1
        else:
            write_file(path, content)

    for path, data in json_files.items():
        if path.exists() and not args.force:
            print(f"  ⚠ {path.name} already exists — use --force to overwrite")
            skipped += 1
        else:
            write_json(path, data)

    # Ensure lock dir exists
    lock_dir = data_dir / ".cron_locks"
    lock_dir.mkdir(exist_ok=True)
    print(f"  ✓ .cron_locks/")

    print()
    if skipped:
        print(f"  {skipped} file(s) skipped. Run with --force to overwrite.")
    else:
        print("All files written.")

    print()
    print("Demo story arc:")
    print(f"  {fmt(MONDAY)}  Monday    — 2/2 quests  100%  70 XP   ← strong start")
    print(f"  {fmt(TUESDAY)}  Tuesday   — 1/2 quests   50%  20 XP   ← slump begins")
    print(f"  {fmt(WEDNESDAY)}  Wednesday — 0/2 quests    0%   0 XP   ← Recovery Arc triggers")
    print(f"  {fmt(THURSDAY)}  Thursday  — Recovery Arc  ✓  100 XP  ← arc resolved")
    print(f"  {fmt(FRIDAY)}  Friday    — Board resumes      0 XP   ← Friday Review fires tonight")
    print()
    print(f"Hunter: {HUNTER_NAME}  |  Total XP: 190  |  Streak: 3 days  |  Rank: E-Class Hunter")
    print()
    print("Run the dashboard:")
    print("  cd dashboard && streamlit run app.py")
    print()


if __name__ == "__main__":
    main()
