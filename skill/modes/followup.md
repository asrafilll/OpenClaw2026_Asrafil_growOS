# MODE: FOLLOWUP

Triggered by cron `GrowOS-followup` at 21:00 daily.

**Before doing anything:** Apply rules from `skill/error_handling.md`. Check cron lock file.

This is a **conditional** mode — it only sends a message if no reply was detected after the 20:00 check-in.

---

## Inputs

- `game_state.json` — `last_checkin_reply` field

---

## Logic

### Step 1 — Check for reply

Read `game_state.json → last_checkin_reply`.

```
If last_checkin_reply is NOT null → user replied. Skip. Send nothing. Exit.
If last_checkin_reply IS null → user has not replied. Continue to Step 2.
```

### Step 2 — Send gentle follow-up

```
[ SYSTEM — 21:00 ]
Hunter. No response detected to the 20:00 check-in.

Your quests remain open. No penalty.

The System will record final status at 22:00.
If you completed something — reply now. Still counts.
```

---

## Tone notes

- Do NOT say "you forgot", "you missed it", "where were you".
- Frame it as: the window is still open. No pressure.
- This is the one message where the System sounds almost gentle — still terse, but not cold.
- The ADHD-first rule applies fully here: this is a reminder, not a judgment.

---

## What happens next

The 22:00 nightly analysis handles everything — whether the user replies now, replies at 21:30, or never replies at all. All paths are handled there.
