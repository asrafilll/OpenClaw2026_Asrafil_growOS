import streamlit as st
import json
import plotly.graph_objects as go
import plotly.express as px
import os
import re
from pathlib import Path
from datetime import datetime, timedelta

# ─────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="GrowOS — Hunter Dashboard",
    page_icon="⚔️",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = Path(os.environ.get("GROWOS_DATA_DIR", Path.home() / ".hermes/data/GrowOS"))

RANK_COLORS = {
    "E": "#6b7280",
    "D": "#3b82f6",
    "C": "#8b5cf6",
    "B": "#f59e0b",
    "A": "#ef4444",
    "S": "#fbbf24",
}

STAT_COLORS = {
    "STR": "#ef4444",
    "VIT": "#22c55e",
    "INT": "#3b82f6",
    "FOC": "#a855f7",
    "END": "#f97316",
}

# ─────────────────────────────────────────────
# Custom CSS — System aesthetic
# ─────────────────────────────────────────────

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'JetBrains Mono', monospace;
    }

    .stApp { background-color: #080c18; }

    .system-header {
        font-family: 'JetBrains Mono', monospace;
        font-size: 11px;
        letter-spacing: 0.15em;
        color: #4b6282;
        text-transform: uppercase;
        margin-bottom: 2px;
    }

    .stat-value {
        font-family: 'JetBrains Mono', monospace;
        font-size: 28px;
        font-weight: 700;
        color: #e2e8f0;
        line-height: 1.1;
    }

    .rank-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 3px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.1em;
    }

    .quest-card {
        background: #0f1629;
        border: 1px solid #1e293b;
        border-left: 3px solid #3b82f6;
        border-radius: 4px;
        padding: 12px 16px;
        margin-bottom: 8px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 13px;
    }

    .quest-card.completed {
        border-left-color: #22c55e;
        opacity: 0.7;
    }

    .quest-card.health { border-left-color: #22c55e; }
    .quest-card.side   { border-left-color: #a855f7; }
    .quest-card.main   { border-left-color: #3b82f6; }

    .metric-card {
        background: #0f1629;
        border: 1px solid #1e293b;
        border-radius: 6px;
        padding: 16px;
        text-align: center;
    }

    .stPlotlyChart { background: transparent !important; }

    div[data-testid="stMetricValue"] {
        font-family: 'JetBrains Mono', monospace;
        font-size: 28px;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Data loaders
# ─────────────────────────────────────────────

@st.cache_data(ttl=30)
def load_game_state():
    path = DATA_DIR / "game_state.json"
    if not path.exists():
        return None
    try:
        with open(path) as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return None


@st.cache_data(ttl=30)
def load_quest_history():
    path = DATA_DIR / "quest_history.json"
    if not path.exists():
        return {"records": []}
    try:
        with open(path) as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {"records": []}


@st.cache_data(ttl=30)
def load_profile():
    path = DATA_DIR / "user_profile.md"
    if not path.exists():
        return {}
    try:
        content = path.read_text()
        profile = {}
        for line in content.splitlines():
            line = line.strip()
            if ":" in line and not line.startswith("-") and not line.startswith("#"):
                key, _, value = line.partition(":")
                profile[key.strip()] = value.strip().strip('"')
        return profile
    except IOError:
        return {}


def get_weekly_records(records, weeks_back=0):
    today = datetime.now().date()
    week_start = today - timedelta(days=today.weekday()) - timedelta(weeks=weeks_back)
    week_end = week_start + timedelta(days=6)
    return [
        r for r in records
        if week_start <= datetime.strptime(r["date"], "%Y-%m-%d").date() <= week_end
    ]


def get_last_n_days(records, n=14):
    cutoff = datetime.now().date() - timedelta(days=n)
    return [
        r for r in records
        if datetime.strptime(r["date"], "%Y-%m-%d").date() >= cutoff
    ]


# ─────────────────────────────────────────────
# Load data
# ─────────────────────────────────────────────

gs = load_game_state()
history = load_quest_history()
profile = load_profile()

records = history.get("records", [])
hunter_name = profile.get("name", "Hunter")

# ─────────────────────────────────────────────
# No data state
# ─────────────────────────────────────────────

if gs is None:
    st.markdown("## `[ SYSTEM — OFFLINE ]`")
    st.markdown(f"No state files found at `{DATA_DIR}`")
    st.markdown("Run `./setup.sh` to initialize GrowOS, then send a message to your Telegram bot to complete onboarding.")
    st.stop()

# ─────────────────────────────────────────────
# Sidebar — Hunter identity
# ─────────────────────────────────────────────

rank_letter = gs.get("rank", "E")
rank_color = RANK_COLORS.get(rank_letter, "#6b7280")

with st.sidebar:
    st.markdown(f"""
    <div style='text-align:center; padding: 20px 0 12px 0;'>
        <div style='font-size:11px; letter-spacing:0.2em; color:#4b6282; margin-bottom:6px;'>[ SYSTEM ]</div>
        <div style='font-size:22px; font-weight:700; color:#e2e8f0; font-family: JetBrains Mono, monospace;'>{hunter_name}</div>
        <div style='margin-top:8px;'>
            <span style='background:{rank_color}22; border:1px solid {rank_color}; color:{rank_color};
                         padding:3px 12px; border-radius:3px; font-size:12px; font-weight:700;
                         font-family: JetBrains Mono, monospace; letter-spacing:0.1em;'>
                {rank_letter}-CLASS HUNTER
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    xp = gs.get("xp", 0)
    xp_next = gs.get("xp_to_next_rank", 500)
    xp_pct = min(int((xp / xp_next) * 100), 100) if xp_next else 100

    st.markdown(f"<div class='system-header'>XP Progress</div>", unsafe_allow_html=True)
    st.markdown(f"""
    <div style='font-family: JetBrains Mono, monospace; font-size:13px; color:#94a3b8; margin-bottom:4px;'>
        {xp:,} / {xp_next:,} XP
    </div>
    """, unsafe_allow_html=True)
    st.progress(xp_pct / 100)

    st.divider()

    streak = gs.get("streak", {})
    current_streak = streak.get("current", 0)
    longest_streak = streak.get("longest", 0)

    st.markdown("<div class='system-header'>Chain</div>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Current", f"{current_streak}d")
    with col2:
        st.metric("Longest", f"{longest_streak}d")

    st.divider()

    recovery = gs.get("recovery_arc", {})
    if recovery.get("active"):
        st.markdown("""
        <div style='background:#1a0a00; border:1px solid #f97316; border-radius:4px;
                    padding:10px 12px; font-size:12px; font-family: JetBrains Mono, monospace;'>
            <div style='color:#f97316; font-weight:700; margin-bottom:4px;'>⚡ RECOVERY ARC ACTIVE</div>
            <div style='color:#94a3b8;'>Normal quests suspended.</div>
        </div>
        """, unsafe_allow_html=True)

    features = gs.get("features", {})
    active_features = [k.replace("_active", "").replace("_", " ").upper()
                       for k, v in features.items() if v]
    if active_features:
        st.divider()
        st.markdown("<div class='system-header'>Unlocked Features</div>", unsafe_allow_html=True)
        for f in active_features:
            st.markdown(f"<div style='color:#22c55e; font-size:11px; font-family: JetBrains Mono, monospace;'>✓ {f}</div>",
                        unsafe_allow_html=True)

    st.divider()
    if st.button("↺  Refresh", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

# ─────────────────────────────────────────────
# Main area — Header
# ─────────────────────────────────────────────

today_str = datetime.now().strftime("%a %b %d").upper()
st.markdown(f"""
<div style='font-family: JetBrains Mono, monospace; color:#4b6282;
            font-size:11px; letter-spacing:0.2em; margin-bottom:2px;'>
    [ SYSTEM — {today_str} ]
</div>
<div style='font-family: JetBrains Mono, monospace; font-size:24px;
            font-weight:700; color:#e2e8f0; margin-bottom:24px;'>
    Hunter Dashboard
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Row 1 — Today's quests + Stats radar
# ─────────────────────────────────────────────

col_quests, col_radar = st.columns([1.1, 0.9])

with col_quests:
    st.markdown("<div class='system-header'>Today's Quests</div>", unsafe_allow_html=True)

    todays = gs.get("todays_quests", {})
    quest_date = todays.get("date", "")
    today_date = datetime.now().strftime("%Y-%m-%d")

    if quest_date != today_date or not quest_date:
        st.markdown("""
        <div style='background:#0f1629; border:1px solid #1e293b; border-radius:4px;
                    padding:20px; color:#4b6282; font-family: JetBrains Mono, monospace;
                    font-size:13px; text-align:center;'>
            No quest board for today.<br>
            <span style='font-size:11px;'>Sunday Planner generates one at 19:30.</span>
        </div>
        """, unsafe_allow_html=True)
    else:
        quest_types = [
            ("main",   "MAIN QUEST",   "#3b82f6"),
            ("side",   "SIDE QUEST",   "#a855f7"),
            ("health", "HEALTH QUEST", "#22c55e"),
        ]

        for qtype, label, color in quest_types:
            q = todays.get(qtype, {})
            if not q or not q.get("description"):
                continue
            desc = q.get("description", "—")
            xp_val = q.get("xp", 0)
            done = q.get("completed", False)
            done_style = "opacity:0.5; text-decoration:line-through;" if done else ""
            done_icon = "✓" if done else "○"
            done_color = "#22c55e" if done else "#4b6282"

            st.markdown(f"""
            <div style='background:#0f1629; border:1px solid #1e293b;
                        border-left:3px solid {color}; border-radius:4px;
                        padding:12px 16px; margin-bottom:8px;'>
                <div style='font-size:10px; letter-spacing:0.15em; color:{color};
                            margin-bottom:4px;'>{label}</div>
                <div style='font-size:13px; color:#e2e8f0; {done_style}'>{desc}</div>
                <div style='margin-top:6px; font-size:11px; color:#4b6282;
                            display:flex; justify-content:space-between;'>
                    <span>+{xp_val} XP</span>
                    <span style='color:{done_color};'>{done_icon} {"Complete" if done else "Pending"}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

with col_radar:
    st.markdown("<div class='system-header'>Stats</div>", unsafe_allow_html=True)

    stats = gs.get("stats", {"STR": 0, "VIT": 0, "INT": 0, "FOC": 0, "END": 0})
    stat_names = list(stats.keys())
    stat_values = list(stats.values())
    max_val = max(max(stat_values), 10)

    fig_radar = go.Figure()
    fig_radar.add_trace(go.Scatterpolar(
        r=stat_values + [stat_values[0]],
        theta=stat_names + [stat_names[0]],
        fill="toself",
        fillcolor="rgba(59,130,246,0.15)",
        line=dict(color="#3b82f6", width=2),
        marker=dict(color="#3b82f6", size=6),
        hovertemplate="%{theta}: %{r}<extra></extra>",
    ))
    fig_radar.update_layout(
        polar=dict(
            bgcolor="#0f1629",
            radialaxis=dict(
                visible=True,
                range=[0, max_val + 2],
                showticklabels=True,
                tickfont=dict(color="#4b6282", size=10, family="JetBrains Mono"),
                gridcolor="#1e293b",
                linecolor="#1e293b",
            ),
            angularaxis=dict(
                tickfont=dict(color="#94a3b8", size=12, family="JetBrains Mono"),
                gridcolor="#1e293b",
                linecolor="#1e293b",
            ),
        ),
        paper_bgcolor="#080c18",
        plot_bgcolor="#080c18",
        margin=dict(l=30, r=30, t=20, b=20),
        height=280,
        showlegend=False,
    )
    st.plotly_chart(fig_radar, use_container_width=True)

    cols = st.columns(5)
    for i, (stat, val) in enumerate(stats.items()):
        color = STAT_COLORS.get(stat, "#94a3b8")
        with cols[i]:
            st.markdown(f"""
            <div style='text-align:center;'>
                <div style='font-size:10px; color:{color}; font-family: JetBrains Mono, monospace;
                            letter-spacing:0.1em;'>{stat}</div>
                <div style='font-size:20px; font-weight:700; color:#e2e8f0;
                            font-family: JetBrains Mono, monospace;'>{val}</div>
            </div>
            """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Row 2 — Completion rate chart (last 14 days)
# ─────────────────────────────────────────────

st.markdown("<br>", unsafe_allow_html=True)
st.markdown("<div class='system-header'>Completion Rate — Last 14 Days</div>", unsafe_allow_html=True)

recent = get_last_n_days(records, 14)

if not recent:
    st.markdown("""
    <div style='background:#0f1629; border:1px solid #1e293b; border-radius:4px;
                padding:30px; color:#4b6282; font-family: JetBrains Mono, monospace;
                font-size:13px; text-align:center;'>
        No history yet. Complete your first quests to see trends here.
    </div>
    """, unsafe_allow_html=True)
else:
    dates = [r["date"] for r in recent]
    rates = [r["completion_rate"] * 100 for r in recent]
    xp_earned = [r.get("xp_earned", 0) for r in recent]
    recovery_days = [r.get("recovery_arc_day", False) for r in recent]

    fig_line = go.Figure()

    # Shade recovery arc days
    for i, (d, is_recovery) in enumerate(zip(dates, recovery_days)):
        if is_recovery:
            fig_line.add_vrect(
                x0=i - 0.5, x1=i + 0.5,
                fillcolor="rgba(249,115,22,0.1)",
                line_width=0,
            )

    # Threshold line
    fig_line.add_hline(
        y=40, line_dash="dash", line_color="#ef4444",
        line_width=1, opacity=0.5,
        annotation_text="Slump threshold (40%)",
        annotation_font=dict(color="#ef4444", size=10, family="JetBrains Mono"),
        annotation_position="bottom right",
    )

    fig_line.add_trace(go.Scatter(
        x=dates, y=rates,
        mode="lines+markers",
        line=dict(color="#3b82f6", width=2),
        marker=dict(
            color=["#f97316" if r else "#3b82f6" for r in recovery_days],
            size=8,
        ),
        fill="toself",
        fillcolor="rgba(59,130,246,0.08)",
        name="Completion %",
        hovertemplate="%{x}<br>%{y:.0f}%<extra></extra>",
    ))

    fig_line.update_layout(
        paper_bgcolor="#080c18",
        plot_bgcolor="#0f1629",
        xaxis=dict(
            showgrid=False,
            tickfont=dict(color="#4b6282", size=10, family="JetBrains Mono"),
            linecolor="#1e293b",
        ),
        yaxis=dict(
            range=[0, 105],
            showgrid=True,
            gridcolor="#1e293b",
            tickfont=dict(color="#4b6282", size=10, family="JetBrains Mono"),
            ticksuffix="%",
        ),
        margin=dict(l=10, r=10, t=10, b=10),
        height=220,
        showlegend=False,
        hovermode="x unified",
    )
    st.plotly_chart(fig_line, use_container_width=True)

    st.markdown("""
    <div style='font-size:11px; color:#4b6282; font-family: JetBrains Mono, monospace;'>
        🟠 = Recovery Arc day &nbsp;&nbsp; — — = Slump threshold
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Row 3 — Weekly XP bar + stats table
# ─────────────────────────────────────────────

st.markdown("<br>", unsafe_allow_html=True)
col_xp_bar, col_summary = st.columns([1.2, 0.8])

with col_xp_bar:
    st.markdown("<div class='system-header'>Weekly XP — Last 4 Weeks</div>", unsafe_allow_html=True)

    weekly_xp = []
    for w in range(3, -1, -1):
        week_records = get_weekly_records(records, weeks_back=w)
        week_start = datetime.now().date() - timedelta(days=datetime.now().weekday()) - timedelta(weeks=w)
        label = f"Wk {week_start.strftime('%m/%d')}"
        total = sum(r.get("xp_earned", 0) for r in week_records)
        weekly_xp.append({"week": label, "xp": total, "current": w == 0})

    fig_bar = go.Figure(go.Bar(
        x=[w["week"] for w in weekly_xp],
        y=[w["xp"] for w in weekly_xp],
        marker_color=["#3b82f6" if w["current"] else "#1e3a5f" for w in weekly_xp],
        marker_line_width=0,
        hovertemplate="%{x}<br>%{y} XP<extra></extra>",
    ))
    fig_bar.update_layout(
        paper_bgcolor="#080c18",
        plot_bgcolor="#0f1629",
        xaxis=dict(
            showgrid=False,
            tickfont=dict(color="#4b6282", size=11, family="JetBrains Mono"),
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#1e293b",
            tickfont=dict(color="#4b6282", size=10, family="JetBrains Mono"),
            ticksuffix=" XP",
        ),
        margin=dict(l=10, r=10, t=10, b=10),
        height=200,
        showlegend=False,
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with col_summary:
    st.markdown("<div class='system-header'>This Week</div>", unsafe_allow_html=True)

    this_week = get_weekly_records(records, weeks_back=0)
    completed_total = sum(r.get("quests_completed", 0) for r in this_week)
    total_possible = sum(r.get("quests_total", 3) for r in this_week)
    week_rate = (completed_total / total_possible * 100) if total_possible else 0
    week_xp = sum(r.get("xp_earned", 0) for r in this_week)

    metrics = [
        ("XP This Week", f"{week_xp}", "XP"),
        ("Completion", f"{week_rate:.0f}", "%"),
        ("Quests Done", f"{completed_total}", f"/ {total_possible}"),
        ("Active Chain", f"{gs.get('streak', {}).get('current', 0)}", "days"),
    ]

    for label, val, unit in metrics:
        st.markdown(f"""
        <div style='background:#0f1629; border:1px solid #1e293b; border-radius:4px;
                    padding:10px 14px; margin-bottom:8px; display:flex;
                    justify-content:space-between; align-items:center;'>
            <span style='font-size:11px; color:#4b6282;
                         font-family: JetBrains Mono, monospace;'>{label}</span>
            <span style='font-size:16px; font-weight:700; color:#e2e8f0;
                         font-family: JetBrains Mono, monospace;'>{val}
                <span style='font-size:11px; color:#4b6282;'>{unit}</span>
            </span>
        </div>
        """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Row 4 — Hidden quests log
# ─────────────────────────────────────────────

hidden = gs.get("hidden_quests_unlocked", [])
if hidden:
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<div class='system-header'>Hidden Quest Log</div>", unsafe_allow_html=True)

    for hq in reversed(hidden[-5:]):
        done = hq.get("completed", False)
        color = "#22c55e" if done else "#a855f7"
        status = "COMPLETE" if done else "PENDING"
        st.markdown(f"""
        <div style='background:#0f1629; border:1px solid #1e293b;
                    border-left:3px solid {color}; border-radius:4px;
                    padding:10px 16px; margin-bottom:6px;
                    font-family: JetBrains Mono, monospace; font-size:12px;'>
            <span style='color:#4b6282;'>{hq.get("date", "")} · </span>
            <span style='color:#e2e8f0;'>{hq.get("description", "")}</span>
            <span style='float:right; color:{color};'>{status} · +{hq.get("xp", 0)} XP</span>
        </div>
        """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Footer
# ─────────────────────────────────────────────

st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown(f"""
<div style='text-align:center; font-family: JetBrains Mono, monospace;
            font-size:10px; color:#1e293b; letter-spacing:0.2em;'>
    GrowOS — THE SYSTEM IS WATCHING — DATA: {DATA_DIR}
</div>
""", unsafe_allow_html=True)
