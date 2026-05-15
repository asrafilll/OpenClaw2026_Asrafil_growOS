#!/usr/bin/env bash
# GrowOS Setup Script
# Installs the GrowOS skill and registers all cron jobs with Hermes.
# Safe to re-run — all steps are idempotent.

set -euo pipefail

# ─────────────────────────────────────────────
# 0. Load environment + validate
# ─────────────────────────────────────────────

if [ ! -f .env ]; then
  echo "ERROR: .env file not found."
  echo "Run: cp .env.example .env  — then fill in your values."
  exit 1
fi

# shellcheck source=/dev/null
source .env

if [ -z "${TELEGRAM_CHAT_ID:-}" ] || [ "${TELEGRAM_CHAT_ID}" = "your_telegram_chat_id_here" ]; then
  echo "ERROR: TELEGRAM_CHAT_ID is not set in .env"
  echo "Send a message to @userinfobot on Telegram to find your chat ID."
  exit 1
fi

GROWOS_DATA_DIR="${GROWOS_DATA_DIR:-$HOME/.hermes/data/GrowOS}"
GROWOS_TIMEZONE="${GROWOS_TIMEZONE:-Asia/Jakarta}"
SKILL_DIR="$HOME/.hermes/skills/growos/growos"
HERMES_ENV="$HOME/.hermes/.env"
DELIVER="telegram:${TELEGRAM_CHAT_ID}"

echo ""
echo "╔══════════════════════════════════════╗"
echo "║         GrowOS — Setup               ║"
echo "╚══════════════════════════════════════╝"
echo ""
echo "  Data dir:  $GROWOS_DATA_DIR"
echo "  Skill dir: $SKILL_DIR"
echo "  Deliver:   $DELIVER"
echo "  Timezone:  $GROWOS_TIMEZONE"
echo ""

# ─────────────────────────────────────────────
# 1. Write API keys to ~/.hermes/.env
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
# 2. Create data directory + initial state files
# ─────────────────────────────────────────────

echo "▶ Creating data directory..."
mkdir -p "$GROWOS_DATA_DIR"

copy_if_missing() {
  local src=$1
  local dest=$2
  local label=$3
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

mkdir -p "$GROWOS_DATA_DIR/.cron_locks"
echo "  ✓ .cron_locks directory ready"
echo ""

# ─────────────────────────────────────────────
# 3. Install GrowOS skill (filesystem-based)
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
# 4. Register cron jobs (idempotent)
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
# 5. Verify
# ─────────────────────────────────────────────

echo "▶ Verifying installation..."
echo ""

if hermes skills list 2>&1 | grep -q "growos"; then
  echo "  ✓ growos skill detected"
else
  echo "  ✗ growos skill NOT found in hermes skills list — check $SKILL_DIR/SKILL.md"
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
echo "Next step: Send any message to your Telegram bot."
echo "GrowOS will detect no profile and start onboarding."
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
echo "Dashboard: cd dashboard && pip install -r requirements.txt && streamlit run app.py"
echo ""
