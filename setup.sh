#!/usr/bin/env bash
# GrowOS Setup Script
# Installs the GrowOS skill and registers all cron jobs with Hermes.
# Safe to re-run — all steps are idempotent.

set -euo pipefail

# ─────────────────────────────────────────────
# 0. Load environment
# ─────────────────────────────────────────────

if [ ! -f .env ]; then
  cp .env.example .env
fi

# shellcheck source=/dev/null
source .env

GROWOS_DATA_DIR="${GROWOS_DATA_DIR:-$HOME/.hermes/data/GrowOS}"
GROWOS_TIMEZONE="${GROWOS_TIMEZONE:-Asia/Jakarta}"
SKILL_DIR="$HOME/.hermes/skills/growos/growos"
HERMES_ENV="$HOME/.hermes/.env"

echo ""
echo "╔══════════════════════════════════════╗"
echo "║         GrowOS — Setup               ║"
echo "╚══════════════════════════════════════╝"
echo ""

# ─────────────────────────────────────────────
# 1. Get Telegram Chat ID
# ─────────────────────────────────────────────

if [ -z "${TELEGRAM_CHAT_ID:-}" ] || [ "${TELEGRAM_CHAT_ID}" = "your_telegram_chat_id_here" ]; then
  echo "  To get your Telegram Chat ID:"
  echo "  1. Open Telegram"
  echo "  2. Send any message to @userinfobot"
  echo "  3. It will reply with your chat ID (a number like 123456789)"
  echo ""
  read -r -p "  Enter your Telegram Chat ID: " TELEGRAM_CHAT_ID

  if [ -z "$TELEGRAM_CHAT_ID" ]; then
    echo "ERROR: Chat ID cannot be empty."
    exit 1
  fi

  # Save to .env
  sed -i.bak "s|TELEGRAM_CHAT_ID=.*|TELEGRAM_CHAT_ID=${TELEGRAM_CHAT_ID}|" .env && rm -f .env.bak
  echo "  ✓ Saved to .env"
fi

DELIVER="telegram:${TELEGRAM_CHAT_ID}"
echo ""

# ─────────────────────────────────────────────
# 2. Choose start mode
# ─────────────────────────────────────────────

echo "  How do you want to start?"
echo ""
echo "  [1] Fresh start — onboarding runs on your first Telegram message"
echo "  [2] Demo data   — loads 4-day history so you can explore the dashboard now"
echo ""
read -r -p "  Your choice [1/2]: " START_MODE

if [ "$START_MODE" != "1" ] && [ "$START_MODE" != "2" ]; then
  echo "  Invalid choice. Defaulting to fresh start."
  START_MODE="1"
fi

echo ""
echo "  Data dir:  $GROWOS_DATA_DIR"
echo "  Skill dir: $SKILL_DIR"
echo "  Deliver:   $DELIVER"
echo "  Timezone:  $GROWOS_TIMEZONE"
echo "  Mode:      $([ "$START_MODE" = "1" ] && echo "Fresh start" || echo "Demo data")"
echo ""

# ─────────────────────────────────────────────
# 3. Write API keys to ~/.hermes/.env
# ─────────────────────────────────────────────

echo "▶ Writing API keys to $HERMES_ENV..."
mkdir -p "$(dirname "$HERMES_ENV")"
touch "$HERMES_ENV"

# Write each key only if not already present
write_env_key() {
  local key=$1
  local value=$2
  if [ -n "$value" ]; then
    if grep -q "^${key}=" "$HERMES_ENV" 2>/dev/null; then
      sed -i.bak "s|^${key}=.*|${key}=${value}|" "$HERMES_ENV" && rm -f "${HERMES_ENV}.bak"
    else
      echo "${key}=${value}" >> "$HERMES_ENV"
    fi
    echo "  ✓ $key written"
  fi
}

write_env_key "GROWOS_DATA_DIR" "$GROWOS_DATA_DIR"
write_env_key "GROWOS_TIMEZONE" "$GROWOS_TIMEZONE"
[ -n "${WEATHER_API_KEY:-}" ] && write_env_key "WEATHER_API_KEY" "$WEATHER_API_KEY"
[ -n "${WEATHER_CITY:-}" ]    && write_env_key "WEATHER_CITY"    "$WEATHER_CITY"
echo ""

# ─────────────────────────────────────────────
# 4. Create data directory + state files
# ─────────────────────────────────────────────

echo "▶ Creating data directory..."
mkdir -p "$GROWOS_DATA_DIR"
mkdir -p "$GROWOS_DATA_DIR/.cron_locks"

if [ "$START_MODE" = "2" ]; then
  # Demo data — seed 4-day story arc
  echo "  Loading demo data..."
  python3 scripts/seed_demo_data.py --data-dir "$GROWOS_DATA_DIR" --force
else
  # Fresh start — empty state files, onboarding runs on first message
  copy_if_missing() {
    local src=$1 dest=$2 label=$3
    if [ ! -f "$dest" ]; then
      cp "$src" "$dest"
      echo "  ✓ $label initialized"
    else
      echo "  ⚠ $label already exists — skipped (live data preserved)"
    fi
  }

  copy_if_missing "data/game_state.template.json"    "$GROWOS_DATA_DIR/game_state.json"    "game_state.json"
  copy_if_missing "data/quest_history.template.json" "$GROWOS_DATA_DIR/quest_history.json" "quest_history.json"

  for file in user_profile.md weekly_plan.md adjustment_log.md weekly_log.md; do
    if [ ! -f "$GROWOS_DATA_DIR/$file" ]; then
      touch "$GROWOS_DATA_DIR/$file"
      echo "  ✓ $file created"
    else
      echo "  ⚠ $file already exists — skipped"
    fi
  done
fi

echo "  ✓ .cron_locks directory ready"
echo ""

# ─────────────────────────────────────────────
# 5. Install GrowOS skill (filesystem-based)
# ─────────────────────────────────────────────

echo "▶ Installing GrowOS skill..."

if [ ! -f "$SKILL_DIR/SKILL.md" ]; then
  mkdir -p "$SKILL_DIR"

  # Write SKILL.md — YAML frontmatter + full system prompt
  cat > "$SKILL_DIR/SKILL.md" << SKILLEOF
---
name: growos
description: "GrowOS — Solo Levelling-style AI game master. Delivers adaptive daily quests, XP, and rank progression via Telegram."
---
$(cat skill/system_prompt.md)

---

## Mode Files

All mode-specific logic lives in the modes/ directory alongside this file.
On every invocation, read the appropriate mode file and follow its instructions exactly.

Mode files location: $SKILL_DIR/modes/
Data files location: $GROWOS_DATA_DIR
SKILLEOF

  echo "  ✓ SKILL.md created"
else
  echo "  ⚠ SKILL.md already exists"
  read -r -p "  Overwrite skill with latest version? [y/N] " overwrite
  if [[ "$overwrite" =~ ^[Yy]$ ]]; then
    cat > "$SKILL_DIR/SKILL.md" << SKILLEOF
---
name: growos
description: "GrowOS — Solo Levelling-style AI game master. Delivers adaptive daily quests, XP, and rank progression via Telegram."
---
$(cat skill/system_prompt.md)

---

## Mode Files

All mode-specific logic lives in the modes/ directory alongside this file.
On every invocation, read the appropriate mode file and follow its instructions exactly.

Mode files location: $SKILL_DIR/modes/
Data files location: $GROWOS_DATA_DIR
SKILLEOF
    echo "  ✓ SKILL.md updated"
  fi
fi

# Copy all mode files and reference docs into the skill directory
mkdir -p "$SKILL_DIR/modes"
cp skill/modes/*.md "$SKILL_DIR/modes/"
cp skill/error_handling.md "$SKILL_DIR/"
cp skill/rank_unlocks.md   "$SKILL_DIR/"
echo "  ✓ Mode files copied to skill directory"
echo ""

# ─────────────────────────────────────────────
# 6. Register cron jobs (idempotent)
# ─────────────────────────────────────────────

echo "▶ Registering cron jobs..."

# Helper: register a cron only if it doesn't already exist by name
register_cron() {
  local name=$1
  local schedule=$2
  local mode_file=$3

  if hermes cron list --all 2>&1 | grep -q "$name"; then
    echo "  ⚠ $name already exists — skipped"
    return
  fi

  # Read the mode file for the full prompt, inject data dir
  local prompt
  prompt="Data directory: $GROWOS_DATA_DIR\nTimezone: $GROWOS_TIMEZONE\n\n$(cat "$SKILL_DIR/modes/$mode_file")"

  hermes cron --accept-hooks create "$schedule" "$prompt" \
    --name    "$name"    \
    --skill   growos     \
    --deliver "$DELIVER"

  echo "  ✓ $name  ($schedule)"
}

register_cron "GrowOS-morning"  "0 7 * * *"    "morning_briefing.md"
register_cron "GrowOS-move"     "0 13 * * *"   "movement_nudge.md"
register_cron "GrowOS-checkin"  "0 20 * * *"   "checkin.md"
register_cron "GrowOS-followup" "0 21 * * *"   "followup.md"
register_cron "GrowOS-nightly"  "0 22 * * *"   "nightly_analysis.md"
register_cron "GrowOS-planner"  "30 19 * * 0"  "sunday_planner.md"
register_cron "GrowOS-review"   "0 20 * * 5"   "friday_review.md"

echo ""

# ─────────────────────────────────────────────
# 7. Verify + Telegram smoke test
# ─────────────────────────────────────────────

echo "▶ Verifying installation..."
echo ""

if hermes skills list 2>&1 | grep -q "growos"; then
  echo "  ✓ growos skill detected"
else
  echo "  ✗ growos skill NOT found — check $SKILL_DIR/SKILL.md"
fi

CRON_NAMES=("GrowOS-morning" "GrowOS-move" "GrowOS-checkin" "GrowOS-followup" "GrowOS-nightly" "GrowOS-planner" "GrowOS-review")
CRON_LIST=$(hermes cron list --all 2>&1)
all_crons_ok=true
for name in "${CRON_NAMES[@]}"; do
  if echo "$CRON_LIST" | grep -q "$name"; then
    echo "  ✓ $name"
  else
    echo "  ✗ $name NOT found"
    all_crons_ok=false
  fi
done

echo ""

# ─────────────────────────────────────────────
# 6. Done
# ─────────────────────────────────────────────

if [ "$all_crons_ok" = true ]; then
  echo "╔══════════════════════════════════════╗"
  echo "║       Setup complete. ✓              ║"
  echo "╚══════════════════════════════════════╝"
else
  echo "╔══════════════════════════════════════╗"
  echo "║   Setup complete with warnings.      ║"
  echo "╚══════════════════════════════════════╝"
fi

echo ""

# ─────────────────────────────────────────────
# 8. Telegram smoke test (optional)
# ─────────────────────────────────────────────

read -r -p "Send a test message to Telegram to verify delivery? [Y/n] " verify_telegram
if [[ ! "$verify_telegram" =~ ^[Nn]$ ]]; then
  echo ""
  echo "  Registering smoke test cron (fires in ~1 minute)..."

  if ! hermes cron list --all 2>&1 | grep -q "GrowOS-smoketest"; then
    hermes cron --accept-hooks create "*/1 * * * *" \
      "Send this exact message to Telegram:

[ SYSTEM — SMOKE TEST ]
GrowOS is online. Delivery confirmed.
Rank: E-Class Hunter | XP: 0 / 500
The System is ready." \
      --name    "GrowOS-smoketest" \
      --skill   growos \
      --deliver "$DELIVER"
  fi

  echo ""
  echo "  ✓ Smoke test scheduled. Check Telegram in ~1 minute."
  echo "  Once the message arrives, delete the test cron:"
  echo "  → Run: hermes cron list  then: hermes cron delete GrowOS-smoketest"
  echo ""
fi

# ─────────────────────────────────────────────
# 9. Next steps
# ─────────────────────────────────────────────

echo ""

if [ "$START_MODE" = "1" ]; then
  echo "Next step: Send any message to your Telegram bot."
  echo "GrowOS will start onboarding — 11 questions, one at a time."
else
  echo "Demo data loaded. Open the dashboard:"
  echo "  cd dashboard && pip install -r requirements.txt && streamlit run app.py"
  echo ""
  echo "When ready for real use, reset and run onboarding:"
  echo "  python3 scripts/seed_demo_data.py --force  (or delete ~/.hermes/data/GrowOS/user_profile.md)"
  echo "  Then send any message to your Telegram bot."
fi

echo ""
echo "Cron schedule ($GROWOS_TIMEZONE):"
echo "  Mon–Sat 07:00  — Morning quest briefing"
echo "  Daily   13:00  — Movement nudge"
echo "  Daily   20:00  — Evening check-in"
echo "  Daily   21:00  — Proactive follow-up (conditional)"
echo "  Daily   22:00  — Nightly analysis + journal"
echo "  Sun     19:30  — Weekly quest board generation"
echo "  Fri     20:00  — Weekly review + rank evaluation"
echo ""
