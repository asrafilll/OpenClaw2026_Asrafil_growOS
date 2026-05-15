# GrowOS

> AI game master yang mengubah rutinitas harian menjadi quest board bergaya Solo Levelling — berjalan otonom setiap hari tanpa intervensi manual.

Built on [Hermes](https://hermes.ai) · Telegram-first · ADHD-first · OpenClaw Agenthon 2026

---

## Tentang GrowOS

**GrowOS** adalah AI agent otonom yang berperan sebagai *game master* personal. Ia mengubah rutinitas harian menjadi quest board bergaya *Solo Levelling*, lengkap dengan sistem XP, rank, dan stat progression.

### Masalah yang Diselesaikan

Anak muda produktif sering kali bukan kekurangan motivasi — mereka kekurangan *struktur*. Setiap hari diawali dengan pertanyaan yang sama: "Harus ngerjain apa dulu?" Decision fatigue ini menguras energi mental sebelum pekerjaan nyata dimulai. Kondisi ini semakin berat bagi mereka yang struggle dengan konsistensi dan fokus — di mana task initiation, bukan motivasi, yang menjadi hambatan sesungguhnya.

### Solusi: The System

GrowOS menghilangkan kebutuhan untuk merencanakan hari secara manual. Agent bekerja sepenuhnya otonom:

| Waktu | Perilaku | Tipe |
|-------|----------|------|
| 07:00 harian | Morning briefing — quest board + weather check | Scheduled |
| 13:00 harian | Movement nudge — dipersonalisasi dari profil | Scheduled |
| 20:00 harian | Evening check-in — quest mana yang selesai? | Scheduled |
| 21:00 (jika silent) | Proactive follow-up — tidak ada reply terdeteksi | **Autonomous** |
| 22:00 harian | Nightly analysis — parse reply, award XP, detect slump, write journal | **Autonomous** |
| 22:00+ (jika slump) | Recovery Arc unlocked — quest board normal ditangguhkan | **Autonomous decision** |
| Minggu 19:30 | Weekly planner — generate quest board Mon–Fri dari history | Scheduled |
| Jumat 20:00 | Weekly review — narrative recap + rank evaluation | Scheduled |

### Autonomous Decision-Making: Recovery Arc

Fitur paling kritis secara agentic adalah **Recovery Arc**. Setiap malam pukul 22:00, agent menganalisis 2-day completion rate. Jika turun di bawah 40%, agent secara mandiri:

1. Mengklasifikasi kondisi hunter sebagai *slump* (reasoning)
2. Meng-generate satu micro-quest baru yang tidak ada dalam rencana awal (content generation)
3. Menangguhkan quest board normal untuk keesokan harinya (schedule override)
4. Mengirim notifikasi proaktif ke Telegram tanpa input dari user (autonomous action)

Loop otonom penuh: **READ → REASON → DECIDE → GENERATE → OVERRIDE → NOTIFY** — tanpa satu pun intervensi manusia.

### ADHD-First Design

GrowOS dibangun dari prinsip bahwa otak yang struggle dengan konsistensi tidak butuh hukuman — butuh sistem yang lebih cerdas. Tidak ada XP yang dikurangi, tidak ada streak yang putus karena satu hari buruk, dan difficulty otomatis diturunkan (bukan dinaikkan) ketika user skip 3 hari berturut-turut.

### Tech Stack

Hermes Agent Framework · Claude Sonnet · Telegram Bot API · OpenWeatherMap API · Streamlit · Python

---

## Quick Demo (untuk juri — 5 menit)

Tidak perlu Hermes atau Telegram. Jalankan seed data lalu buka dashboard:

```bash
# 1. Clone repo
git clone https://github.com/yourname/grow-os
cd grow-os

# 2. Install dashboard dependencies
pip install -r dashboard/requirements.txt

# 3. Seed 4-hari demo history
python scripts/seed_demo_data.py

# 4. Jalankan dashboard
cd dashboard && streamlit run app.py
```

Buka `http://localhost:8501`. Dashboard menampilkan demo arc lengkap:

```
Mon May 11  2/2 quests  100%   70 XP  ← strong start
Tue May 12  1/2 quests   50%   20 XP  ← slump begins
Wed May 13  0/2 quests    0%    0 XP  ← Recovery Arc triggers
Thu May 14  Recovery Arc  ✓   100 XP  ← arc resolved
Fri May 15  Board resumes             ← Friday Review fires tonight
```

---

## Instalasi Penuh (Live Agent)

### Prerequisites

- [Hermes](https://hermes.ai) terinstall dan sudah login (`hermes auth`)
- Telegram account — kirim pesan ke [@userinfobot](https://t.me/userinfobot) untuk mendapatkan chat ID
- Python 3.9+
- OpenWeatherMap API key (opsional)

### Langkah-langkah

```bash
# 1. Clone repo
git clone https://github.com/yourname/grow-os
cd grow-os

# 2. Buat file konfigurasi
cp .env.example .env
```

Buka `.env` dan isi nilai berikut:

```env
TELEGRAM_CHAT_ID=your_chat_id_here   # dari @userinfobot di Telegram
WEATHER_API_KEY=                      # opsional
WEATHER_CITY=Jakarta                  # opsional, sesuaikan kotamu
GROWOS_TIMEZONE=Asia/Jakarta          # sesuaikan timezone
```

```bash
# 3. Jalankan setup (aman dijalankan ulang — idempotent)
./setup.sh
```

`setup.sh` akan otomatis:
1. Menulis API keys ke `~/.hermes/.env`
2. Membuat `~/.hermes/data/GrowOS/` dengan state files awal
3. Menginstall skill `GrowOS` ke `~/.hermes/skills/growos/growos/`
4. Menyalin semua mode files ke direktori skill
5. Mendaftarkan 7 cron jobs dengan idempotency check

### First Run

Setelah setup, kirim sembarang pesan ke Telegram bot kamu. GrowOS mendeteksi tidak ada profil dan memulai onboarding sequence — 11 pertanyaan, satu per satu:

```
[ SYSTEM — INITIALIZING ]
Hunter detected. No profile found.
Beginning registration sequence.
```

Setelah onboarding selesai, quest board pertama tiba Minggu pukul 19:30.

---

## Dashboard

```bash
cd dashboard
pip install -r requirements.txt
streamlit run app.py
```

Buka `http://localhost:8501`. Menampilkan:
- Rank + XP progress bar
- Stat radar (STR / VIT / INT / FOC / END)
- 14-hari completion rate chart dengan slump threshold
- 4-minggu XP bar chart
- Today's quest status (live dari `game_state.json`, refresh tiap 30 detik)
- Hidden quest log

---

## Commands (Telegram)

Kirim command ini ke bot kapan saja:

| Command | Fungsi |
|---------|--------|
| `/rank` | XP, rank, dan stat block |
| `/quests` | Quest board hari ini |
| `/done [quest]` | Log completion manual |
| `/stuck` | Shadow Summon — micro-quest 2 menit \[C-Class+\] |
| `/low-energy` | Scale down quest hari ini, XP tetap |
| `/calibrate` | Update profil |
| `/stats` | Full stat block: STR, VIT, INT, FOC, END |
| `/weekly` | Progress minggu ini |
| `/skip-slump` | Override Recovery Arc, resume normal board |

---

## Rank Progression

| Rank | XP | Streak | Unlock |
|------|-----|--------|--------|
| E-Class Hunter | 0 | — | Basic quests |
| D-Class Hunter | 500 | 3 hari | Side Quests |
| C-Class Hunter | 1,500 | 7 hari | Shadow Summon |
| B-Class Hunter | 3,000 | 14 hari | Hidden Quests |
| A-Class Hunter | 6,000 | 30 hari | Custom quest types |
| S-Class Hunter | 12,000 | 60 hari | Full System access |

---

## Arsitektur

```
┌─────────────────────────────────────────┐
│             HERMES AGENT                │
│                                         │
│  Gateway Session    7 Cron Jobs         │
│  (inbound)          (outbound)          │
│  · commands         · 07:00 briefing    │
│  · NL completions   · 13:00 nudge       │
│  · onboarding       · 20:00 check-in    │
│                     · 21:00 follow-up   │
│                     · 22:00 nightly ★   │
│                     · Sun planner       │
│                     · Fri review        │
│              │              │           │
│              └──────┬───────┘           │
│                     │                   │
│              Shared State               │
│         (~/.hermes/data/GrowOS/)        │
└─────────────────────────────────────────┘
                     │
                     ▼
            Telegram (Hunter)
```

★ = Autonomous decision loop (Recovery Arc)

---

## Struktur Proyek

```
grow-os/
├── README.md
├── .env.example                         # Template konfigurasi
├── .gitignore
├── setup.sh                             # One-command install
│
├── skill/
│   ├── system_prompt.md                 # System voice + routing logic
│   ├── error_handling.md                # Shared error handling rules
│   ├── rank_unlocks.md                  # Rank unlock behavior
│   └── modes/
│       ├── gateway.md                   # Inbound handler (commands + NL)
│       ├── onboarding.md                # 11-question intake flow
│       ├── morning_briefing.md          # 07:00 quest delivery
│       ├── movement_nudge.md            # 13:00 movement reminder
│       ├── checkin.md                   # 20:00 evening check-in
│       ├── followup.md                  # 21:00 proactive follow-up
│       ├── nightly_analysis.md          # 22:00 XP engine + slump detection ★
│       ├── hidden_quest.md              # Hidden quest generation
│       ├── sunday_planner.md            # Weekly quest generation
│       └── friday_review.md             # Weekly recap + rank evaluation
│
├── crons/
│   └── crons.json                       # 7 cron job definitions
│
├── data/
│   ├── game_state.template.json         # Initial game state schema
│   └── quest_history.template.json      # Initial quest history schema
│
├── dashboard/
│   ├── app.py                           # Streamlit dashboard
│   ├── requirements.txt
│   └── .streamlit/config.toml           # Dark theme config
│
├── scripts/
│   └── seed_demo_data.py                # Demo data seeder
│
└── docs/
    ├── growos-blueprint.md              # Agent architecture blueprint
    └── growos-trd.md                    # Technical requirements document
```

---

## State Files

Semua live state tersimpan di `~/.hermes/data/GrowOS/`:

| File | Ditulis oleh | Dibaca oleh |
|------|-------------|-------------|
| `user_profile.md` | Onboarding | Semua mode |
| `weekly_plan.md` | Sunday Planner | Morning Briefing, Nightly |
| `game_state.json` | Nightly, Onboarding | Semua mode |
| `quest_history.json` | Nightly | Sunday Planner, Friday Review |
| `adjustment_log.md` | Nightly | Friday Review |
| `weekly_log.md` | Friday Review | — |

---

*GrowOS — OpenClaw Agenthon 2026 · Education / Productivity · ADHD-first*
