# AI Tools & Models Used

Daftar lengkap model AI dan tools yang digunakan dalam pengembangan GrowOS.

---

## 1. Grok (xAI) — Idea Research

**Digunakan untuk:** Riset awal konsep, validasi ide, dan eksplorasi problem space sebelum mulai membangun.

Grok digunakan di tahap paling awal untuk menggali pertanyaan-pertanyaan seperti: apakah gamifikasi produktivitas sudah ada yang seperti ini? Apa yang membedakan GrowOS dari Habitica? Bagaimana solo levelling bisa diaplikasikan ke sistem quest nyata?

![Grok Research](images/grok-research.png)

---

## 2. Claude (Anthropic) — Deep Research & Architecture

**Digunakan untuk:** Riset mendalam tentang ADHD-first design principles, arsitektur multi-agent, dan perencanaan teknikal.

Claude digunakan untuk menggali lebih dalam tentang behavioral design untuk ADHD, merancang autonomous loop, dan mengkritisi blueprint sebelum implementasi dimulai.

![Claude Research](images/claude-research.png)

---

## 3. Cursor + Claude Sonnet 4.6 — Building

**Digunakan untuk:** Seluruh proses pengembangan — dari blueprint, TRD, skill mode files, gateway handler, Streamlit dashboard, hingga setup script.

Semua kode dan dokumen teknikal GrowOS dibangun menggunakan Cursor IDE dengan model **Claude Sonnet 4.6** sebagai coding agent. Ini mencakup:

- `skill/` — semua 9 mode files dan system prompt
- `dashboard/app.py` — Streamlit dashboard
- `setup.sh` — installation script
- `scripts/seed_demo_data.py` — demo data seeder
- `docs/growos-blueprint.md` dan `docs/growos-trd.md`

---

## 4. Hermes Agent — Deployment & Runtime

**Digunakan untuk:** Menjalankan GrowOS skill secara live, mendaftarkan cron jobs, dan mengelola autonomous loop di production.

Hermes adalah agent framework yang menjadi runtime GrowOS. Ia menangani:
- Skill discovery (filesystem-based `SKILL.md`)
- Cron job scheduling dan execution
- Telegram delivery (`--deliver telegram:chat_id`)
- Session handling untuk inbound messages (gateway)

Dalam proses setup, Hermes CLI juga digunakan untuk memvalidasi cara kerja cron create dan skill registration sebelum `setup.sh` ditulis.

![Asking Hermes About CLI](images/asking-hermes-about-cli.png)

---

## Ringkasan

| Tool | Role | Tahap |
|------|------|-------|
| Grok (xAI) | Idea research + validasi konsep | Pre-development |
| Claude (Anthropic) | Deep research + architecture review | Pre-development |
| Cursor + Claude Sonnet 4.6 | Full development (kode + dokumen) | Development |
| Hermes Agent | Runtime + deployment + cron scheduling | Deployment |
