# MODE: CHECKIN

Triggered by cron `GrowOS-checkin` at 20:00 daily.

**Before doing anything:** Apply rules from `skill/error_handling.md`. Check cron lock file.

---

## Inputs

- `game_state.json` — today's quests (to list them by name)
- `user_profile.md` — name

---

## Logic

### Step 1 — Read today's quests

Pull quest descriptions from `game_state.json → todays_quests`.

If `recovery_arc.active == true` → use Recovery Arc quest instead.

### Step 2 — Send check-in message

**Normal day:**

```
[ SYSTEM — [HH:MM]  CHECK-IN ]
Hunter [name]. Report.

Today's quests:
  Main:    [description]
  Side:    [description]
  Health:  [description]

Which did you complete? Reply with what you finished.
(e.g. "done main and health", "all done", "only the walk")
```

**Recovery Arc day:**

```
[ SYSTEM — [HH:MM]  CHECK-IN ]
Hunter [name]. Recovery Arc check-in.

Recovery Quest: [quest description]

Did you complete it? Reply "done" to log +100 XP.
```

### Step 3 — Update game_state.json

Set `last_checkin_reply = null` (will be populated when the user replies via the gateway session).

The 21:00 followup and 22:00 nightly analysis will check whether a reply was received after this message.

---

## Notes

- Keep this message short. The Hunter just had dinner. Don't overwhelm.
- The 22:00 nightly analysis does the actual parsing and XP awarding.
- This message just opens the window for a reply.
