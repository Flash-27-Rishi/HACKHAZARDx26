import streamlit as st
import pandas as pd
from datetime import datetime, date
import pytz
import time

# ==========================================
# 1. APP CONFIGURATION
# ==========================================
st.set_page_config(page_title="Cjarvis Omni-Tracker", page_icon="⚡", layout="wide", initial_sidebar_state="expanded")

# ==========================================
# 2. STATE MANAGEMENT
# ==========================================
PAGES = [
    "⚡ Home Base",
    "💰 Budget Tracker & Analytics",
    "🏋️ Day Tracker (Physical)",
    "📚 Subject Tracker (Academic)",
    "🗺️ Locations Unlocked",
    "🤖 AI Agent"
]

def init_state():
    defaults = {
        'current_page': "⚡ Home Base",
        'streak': 10,
        'balance': 5000.0,
        'lockbox': 0.0,
        'transactions': [],
        'locations': ["Kattankulathur Campus", "Potheri Railway Station", "Tech Park", "Hostel Block"],
        'streaks': {"Day Tracker 🏋️": 0, "Academic Subject 📚": 0},
        'last_checkin': {"Day Tracker 🏋️": None, "Academic Subject 📚": None},
        'weekly_history': [True, True, True, True, True, None, None],
        'theme': "Dark (Cjarvis)",
        # Attendance Vault
        'subjects': [
            {"name": "Data Structures", "total": 30, "attended": 24, "exam_date": "2025-11-15"},
            {"name": "Operating Systems", "total": 28, "attended": 20, "exam_date": "2025-11-18"},
            {"name": "DBMS", "total": 25, "attended": 22, "exam_date": "2025-11-20"},
            {"name": "Computer Networks", "total": 32, "attended": 26, "exam_date": "2025-11-22"},
        ],
        # Syllabus Modules
        'modules': {
            "Data Structures": [
                {"name": "Arrays & Strings", "done": True},
                {"name": "Linked Lists", "done": True},
                {"name": "Stacks & Queues", "done": False},
                {"name": "Trees & BST", "done": False},
                {"name": "Graphs", "done": False},
            ],
            "Operating Systems": [
                {"name": "Process Management", "done": True},
                {"name": "Memory Management", "done": False},
                {"name": "File Systems", "done": False},
            ],
            "DBMS": [
                {"name": "ER Diagrams", "done": True},
                {"name": "Normalization", "done": True},
                {"name": "SQL Queries", "done": False},
                {"name": "Transactions", "done": False},
            ],
            "Computer Networks": [
                {"name": "OSI Model", "done": True},
                {"name": "TCP/IP", "done": False},
                {"name": "Routing Protocols", "done": False},
                {"name": "Network Security", "done": False},
            ],
        },
        # Mood Sync
        'mood_logs': [],
        # Daily Digest
        'daily_digest': [],
        'digest_generated_date': None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

ist = pytz.timezone('Asia/Kolkata')
current_time = datetime.now(ist)
date_str = current_time.strftime("%B %d, %Y")
time_str = current_time.strftime("%I:%M %p")

def navigate(page_name):
    st.session_state.current_page = page_name

# ==========================================
# 3. CSS ENGINE
# ==========================================
def apply_theme():
    css = """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
        html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
        .block-container { padding-top: 2rem; max-width: 1200px; }

        .hero-title { color: #FF5722; font-weight: 800; font-size: 3.5rem; margin-bottom: 0px; text-align: center; }
        .hero-subtitle { color: #E0E0E0; font-size: 1.2rem; font-weight: 600; margin-top: -10px; margin-bottom: 30px; text-align: center; }

        .cjarvis-card { background-color: #1E1E1E; border-radius: 12px; padding: 20px; margin-bottom: 10px; border-left: 5px solid #FF5722; box-shadow: 0 4px 6px rgba(0,0,0,0.3); min-height: 180px; }
        .card-icon { background-color: #2D2D2D; color: #FF5722; width: 40px; height: 40px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 20px; margin-bottom: 15px; }
        .card-title { font-size: 1.2rem; font-weight: 800; color: #FFFFFF; margin-bottom: 10px; }
        .card-text { font-size: 0.9rem; color: #A0A0A0; }

        .duo-streak { background: #FF5722; color: white; padding: 8px 24px; border-radius: 25px; font-weight: 800; font-size: 18px; display: block; width: fit-content; margin: 0 auto 20px auto; box-shadow: 0 4px 10px rgba(255, 87, 34, 0.4); text-align: center; }
        .goggins-quote { text-align: center; font-size: 14px; font-weight: 700; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 25px; color: #00E5FF; }

        .week-container { display: flex; justify-content: center; gap: 12px; margin-bottom: 30px; background: rgba(255,255,255,0.05); padding: 15px; border-radius: 20px; }
        .day-node { display: flex; flex-direction: column; align-items: center; gap: 5px; }
        .circle { width: 38px; height: 38px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 16px; }
        .circle.done { background: #FF5722; color: #FFF; box-shadow: 0 0 10px rgba(255,87,34,0.5); }
        .circle.missed { background: #FF4B4B; color: #FFF; }
        .circle.future { background: #2A3B4C; color: #555; }
        .day-label { font-size: 12px; font-weight: 700; color: #888; }

        .att-safe { background: #1B5E20; color: #A5D6A7; padding: 4px 10px; border-radius: 20px; font-weight: 700; font-size: 13px; }
        .att-danger { background: #B71C1C; color: #FFCDD2; padding: 4px 10px; border-radius: 20px; font-weight: 700; font-size: 13px; }
        .att-warning { background: #E65100; color: #FFE0B2; padding: 4px 10px; border-radius: 20px; font-weight: 700; font-size: 13px; }

        .module-row { display: flex; align-items: center; gap: 10px; padding: 8px 0; border-bottom: 1px solid #2A2A2A; }
        .module-done { color: #00E676; font-weight: 700; }
        .module-pending { color: #888; }

        .mood-score-high { color: #00E676; font-weight: 800; font-size: 2rem; }
        .mood-score-mid { color: #FFD600; font-weight: 800; font-size: 2rem; }
        .mood-score-low { color: #FF5722; font-weight: 800; font-size: 2rem; }

        .digest-item { background: #1A2333; border-left: 3px solid #00E5FF; padding: 10px 14px; border-radius: 6px; margin-bottom: 8px; color: #E0E0E0; font-size: 14px; }

        .exam-soon { background: #B71C1C; color: #fff; padding: 3px 8px; border-radius: 6px; font-size: 12px; font-weight: 700; }
        .exam-ok { background: #1B5E20; color: #fff; padding: 3px 8px; border-radius: 6px; font-size: 12px; font-weight: 700; }
    """
    if st.session_state.theme == "Dark (Cjarvis)":
        css += """
        .stApp { background-color: #121212 !important; color: #FFFFFF !important; }
        div[data-testid="metric-container"] { background-color: #1E1E1E; border: 1px solid #FF5722; border-radius: 12px; padding: 20px; }
        div[data-testid="stMetricValue"] { color: #00E5FF !important; }
        """
    else:
        css += """
        .stApp { background-color: #F8F9FA !important; color: #1E1E24 !important; }
        div[data-testid="metric-container"] { background-color: #FFFFFF; border: 1px solid #4B0082; border-radius: 12px; padding: 20px; }
        div[data-testid="stMetricValue"] { color: #8A2BE2 !important; }
        .cjarvis-card { background-color: #FFFFFF; border-left: 5px solid #4B0082; color: #1E1E24; }
        .card-title { color: #1E1E24; }
        .module-row { border-bottom: 1px solid #DDD; }
        .digest-item { background: #EEF2FF; border-left: 3px solid #4B0082; color: #1E1E24; }
        """
    css += "</style>"
    st.markdown(css, unsafe_allow_html=True)

apply_theme()

# ==========================================
# 4. CORE ENGINE FUNCTIONS
# ==========================================
def process_transaction(txn_type, amount, category, note):
    if txn_type in ["Expense", "Penalty"]:
        if st.session_state.balance >= amount:
            st.session_state.balance -= amount
            if txn_type == "Penalty":
                st.session_state.lockbox += amount
        else:
            st.error("Transaction Failed: Insufficient funds.")
            return False
    elif txn_type == "Income":
        st.session_state.balance += amount
    time_now = datetime.now(ist).strftime("%Y-%m-%d %H:%M")
    st.session_state.transactions.insert(0, {
        "Date": time_now, "Type": txn_type, "Category": category,
        "Amount (₹)": amount, "Note": note
    })
    return True

def show_gif_and_process(domain, success):
    st.session_state.last_checkin[domain] = date_str
    if success:
        st.markdown("""<div style="display:flex;justify-content:center;margin:10px 0;">
            <img src="https://media.giphy.com/media/v1.Y2lkPWVjZjA1ZTQ3Z2d0dHdqbHd4MTY3dWQwcWxyaDdyZ2s0ZnJqMm9yZ3hxdWtteDBiOSZlcD12MV9naWZzX3NlYXJjaCZjdD1n/ng88DijbQOzq8nPJmv/giphy.gif" width="200" style="border-radius:15px;box-shadow:0 4px 10px rgba(0,255,0,0.3);">
        </div>""", unsafe_allow_html=True)
        st.session_state.streaks[domain] += 1
        st.session_state.streak += 1
        st.session_state.weekly_history[5] = True
        st.success(f"What if you can? {domain} streak increased. 🔥")
    else:
        st.markdown("""<div style="display:flex;justify-content:center;margin:10px 0;">
            <img src="https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExNjNybTNqcHNtMXV4cjQ5a3VmZmV2aXlvZnV4MGp4eWwybHI0Nmt2YiZlcD12MV9naWZzX3NlYXJjaCZjdD1n/h99SOT2cABIUE/giphy.gif" width="200" style="border-radius:15px;box-shadow:0 4px 12px rgba(255,0,0,0.4);">
        </div>""", unsafe_allow_html=True)
        penalty = 50.0
        st.session_state.streaks[domain] = 0
        st.session_state.streak = 0
        st.session_state.weekly_history[5] = False
        if process_transaction("Penalty", penalty, "Behavioral Fine", f"Failed {domain} goal"):
            st.error(f"Broke your streak? I'll break YOU. ₹{penalty} penalty applied.")
    time.sleep(2.5)
    st.rerun()

def get_attendance_status(total, attended):
    """Returns (percentage, safe_skips_or_needed, label, css_class)"""
    if total == 0:
        return 0, 0, "No Data", "att-warning"
    pct = (attended / total) * 100
    # safe skips: (attended - 0.75*total) / 0.75
    safe_skips = max(0, int((attended - 0.75 * total) / 0.75))
    if pct >= 85:
        return pct, safe_skips, "Safe", "att-safe"
    elif pct >= 75:
        return pct, safe_skips, "On Edge", "att-warning"
    else:
        # classes needed to recover to 75%
        t, a, needed = total, attended, 0
        while a / t < 0.75 and needed < 100:
            t += 1; a += 1; needed += 1
        return pct, -needed, "Danger", "att-danger"

def days_until(date_str_iso):
    try:
        exam = datetime.strptime(date_str_iso, "%Y-%m-%d").date()
        return (exam - date.today()).days
    except:
        return None

def generate_digest():
    digest = []
    for subj in st.session_state.subjects:
        pct, safe, label, _ = get_attendance_status(subj["total"], subj["attended"])
        if label == "Danger":
            digest.append(f"🚨 {subj['name']}: Attendance critical at {pct:.0f}%. Attend every class.")
        elif label == "On Edge":
            digest.append(f"⚠️ {subj['name']}: At {pct:.0f}% — only {safe} safe skip(s) left.")
    for subj in st.session_state.subjects:
        days = days_until(subj["exam_date"])
        if days is not None and 0 <= days <= 14:
            digest.append(f"📅 {subj['name']} exam in {days} days — prioritize revision now.")
    for subj_name, mods in st.session_state.modules.items():
        pending = [m["name"] for m in mods if not m["done"]]
        if pending:
            digest.append(f"📖 {subj_name}: {len(pending)} module(s) pending — start with '{pending[0]}'.")
    total_spent = sum(t["Amount (₹)"] for t in st.session_state.transactions if t["Type"] in ["Expense", "Penalty"])
    if total_spent > 0:
        digest.append(f"💸 ₹{total_spent:,.0f} spent so far. Remaining balance: ₹{st.session_state.balance:,.0f}.")
    digest.append(f"🔥 Current streak: {st.session_state.streak} days. Don't break the chain.")
    if not st.session_state.mood_logs or st.session_state.mood_logs[-1]["date"] != date_str:
        digest.append("😶 Mood not logged today — track it in the Day Tracker.")
    return digest

# ==========================================
# 5. SIDEBAR
# ==========================================
with st.sidebar:
    st.markdown("<h2 style='color:#FF5722;'>Cjarvis Controls</h2>", unsafe_allow_html=True)
    st.metric("Wallet Balance", f"₹{st.session_state.balance:,.2f}")
    st.metric("Locked Savings", f"₹{st.session_state.lockbox:,.2f}")
    st.markdown("---")
    st.session_state.current_page = st.radio("Navigation", PAGES, index=PAGES.index(st.session_state.current_page))
    st.markdown("---")
    st.session_state.theme = st.radio("Theme", ["Dark (Cjarvis)", "Light (Indigo)"])
    st.caption(f"🕐 {time_str} IST")

# ==========================================
# 6. PAGES
# ==========================================

# ── HOME BASE ──────────────────────────────
if st.session_state.current_page == "⚡ Home Base":
    st.markdown(f"<div class='duo-streak'>🔥 {st.session_state.streak} Day Streak</div>", unsafe_allow_html=True)
    st.markdown("<h1 class='hero-title'>Cjarvis.</h1>", unsafe_allow_html=True)
    st.markdown("<h3 class='hero-subtitle'>Trust The Process. Master your discipline.</h3>", unsafe_allow_html=True)

    st.markdown("""<div style="display:flex;justify-content:center;margin-bottom:20px;">
        <img src="https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExZXhxa2FrMHY4aGd0Mjl2aWE2amxpYWF6cm4xcXFyZzRrZmQ2bHRqbyZlcD12MV9naWZzX3NlYXJjaCZjdD1n/rZdexojlQ1WcqXqSWO/giphy.gif" width="180" style="border-radius:15px;box-shadow:0 8px 16px rgba(0,0,0,0.3);">
    </div>""", unsafe_allow_html=True)

    st.markdown("<div class='goggins-quote'>Only 8% of learners make it this far. Stay in Monk Mode.</div>", unsafe_allow_html=True)

    days_labels = ["Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"]
    html_nodes = ""
    for i, status in enumerate(st.session_state.weekly_history):
        if status is True:
            html_nodes += f"<div class='day-node'><div class='circle done'>✓</div><div class='day-label'>{days_labels[i]}</div></div>"
        elif status is False:
            html_nodes += f"<div class='day-node'><div class='circle missed'>✗</div><div class='day-label'>{days_labels[i]}</div></div>"
        else:
            html_nodes += f"<div class='day-node'><div class='circle future'>·</div><div class='day-label'>{days_labels[i]}</div></div>"
    st.markdown(f"<div class='week-container'>{html_nodes}</div>", unsafe_allow_html=True)

    # Master HUD
    st.subheader("⚡ Master HUD")
    h1, h2, h3, h4 = st.columns(4)
    with h1:
        st.metric("Wallet", f"₹{st.session_state.balance:,.0f}")
    with h2:
        danger_count = sum(1 for s in st.session_state.subjects if get_attendance_status(s["total"], s["attended"])[2] == "Danger")
        st.metric("Subjects at Risk", f"{danger_count}/{len(st.session_state.subjects)}", delta="⚠️ Check Vault" if danger_count else "✅ All Safe", delta_color="inverse" if danger_count else "normal")
    with h3:
        all_mods = [m for mods in st.session_state.modules.values() for m in mods]
        done_mods = sum(1 for m in all_mods if m["done"])
        st.metric("Modules Done", f"{done_mods}/{len(all_mods)}")
    with h4:
        mood_today = next((m["score"] for m in reversed(st.session_state.mood_logs) if m["date"] == date_str), None)
        st.metric("Today's Mood", f"{mood_today}/10" if mood_today else "Not Logged")

    st.markdown("---")

    # Daily Digest
    st.subheader("📋 Today's Action Digest")
    if st.button("🔄 Generate / Refresh Digest"):
        st.session_state.daily_digest = generate_digest()
        st.session_state.digest_generated_date = date_str
        st.rerun()

    if st.session_state.daily_digest:
        for item in st.session_state.daily_digest:
            st.markdown(f"<div class='digest-item'>{item}</div>", unsafe_allow_html=True)
    else:
        st.info("Hit 'Generate Digest' to get your personalized daily action items.")

    st.markdown("---")

    # Quick-Nav Cards
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""<div class="cjarvis-card"><div class="card-icon">💰</div><div class="card-title">Budget Tracker</div>
        <div class="card-text">Set strict ceilings, log expenses instantly. Penalties auto-lock into savings.</div></div>""", unsafe_allow_html=True)
        if st.button("Access Finances →", key="nav_budget", use_container_width=True): navigate("💰 Budget Tracker & Analytics"); st.rerun()

        st.markdown("""<div class="cjarvis-card"><div class="card-icon">📚</div><div class="card-title">Subject Tracker</div>
        <div class="card-text">Syllabus modules + attendance vault + exam countdown — your academic command centre.</div></div>""", unsafe_allow_html=True)
        if st.button("Access Academics →", key="nav_subject", use_container_width=True): navigate("📚 Subject Tracker (Academic)"); st.rerun()
    with col2:
        st.markdown("""<div class="cjarvis-card"><div class="card-icon">🏋️</div><div class="card-title">Day Tracker + Mood</div>
        <div class="card-text">Log daily physical goals & mood scores. Miss a day? Pay the algorithmic penalty.</div></div>""", unsafe_allow_html=True)
        if st.button("Access Daily Protocol →", key="nav_day", use_container_width=True): navigate("🏋️ Day Tracker (Physical)"); st.rerun()

        st.markdown("""<div class="cjarvis-card"><div class="card-icon">🤖</div><div class="card-title">Agentic AI Logger</div>
        <div class="card-text">Log expenses in Tamil, English, or Tanglish. AI extracts amount, category & payment.</div></div>""", unsafe_allow_html=True)
        if st.button("Access AI Agent →", key="nav_ai", use_container_width=True): navigate("🤖 AI Agent"); st.rerun()

# ── BUDGET TRACKER ──────────────────────────
elif st.session_state.current_page == "💰 Budget Tracker & Analytics":
    st.title("💰 Ledger & Analytics")
    tab1, tab2, tab3 = st.tabs(["📒 Ledger", "📊 Analytics", "➕ Log Transaction"])

    with tab1:
        if st.session_state.transactions:
            df = pd.DataFrame(st.session_state.transactions)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No transactions yet. Use the AI Agent or log one manually below.")

    with tab2:
        if st.session_state.transactions:
            df = pd.DataFrame(st.session_state.transactions)
            expenses_df = df[df["Type"].isin(["Expense", "Penalty"])]
            if not expenses_df.empty:
                cat_summary = expenses_df.groupby("Category")["Amount (₹)"].sum().reset_index()
                st.subheader("Spending by Category")
                st.bar_chart(cat_summary.set_index("Category"))
                total_penalties = df[df["Type"] == "Penalty"]["Amount (₹)"].sum()
                st.metric("Forced Savings (Penalties)", f"₹{total_penalties:,.2f}")
                daily_copy = expenses_df.copy()
                daily_copy["Day"] = pd.to_datetime(daily_copy["Date"]).dt.date
                daily_sum = daily_copy.groupby("Day")["Amount (₹)"].sum().reset_index()
                st.subheader("Daily Spending Trend")
                st.line_chart(daily_sum.set_index("Day"))
            else:
                st.info("Log some expenses to see charts.")
        else:
            st.info("No data available yet.")

    with tab3:
        st.subheader("Manual Expense Entry")
        c1, c2 = st.columns(2)
        with c1:
            txn_type = st.selectbox("Type", ["Expense", "Income"])
            amount = st.number_input("Amount (₹)", min_value=1.0, step=10.0)
        with c2:
            category = st.selectbox("Category", ["Food", "Transport", "Groceries", "Shopping", "Stationery", "Personal Care", "Entertainment", "Other"])
            note = st.text_input("Note")
        if st.button("Log Transaction", type="primary", use_container_width=True):
            if process_transaction(txn_type, amount, category, note):
                st.success(f"✅ ₹{amount} logged as {txn_type}.")
                time.sleep(1); st.rerun()

# ── DAY TRACKER ─────────────────────────────
elif st.session_state.current_page == "🏋️ Day Tracker (Physical)":
    st.title("🏋️ Physical Protocol + Mood Sync")
    domain = "Day Tracker 🏋️"
    tab1, tab2 = st.tabs(["🎯 Daily Check-In", "😶 Mood Sync"])

    with tab1:
        st.write("Missing a physical goal triggers an automatic ₹50 savings transfer.")
        st.markdown(f"**Sub-Streak:** `{st.session_state.streaks[domain]} Days`")
        if st.session_state.last_checkin[domain] == date_str:
            st.info("✅ Physical protocol complete for today. Rest up.")
        else:
            c1, c2 = st.columns(2)
            with c1:
                if st.button("💪 I dominated today", key="win_day", use_container_width=True):
                    show_gif_and_process(domain, True)
            with c2:
                if st.button("😞 I made excuses", key="fail_day", type="primary", use_container_width=True):
                    show_gif_and_process(domain, False)

    with tab2:
        st.subheader("😶 Mood Sync — Daily Score")
        st.write("Track how your habits affect your daily mood. Score 1–10.")
        today_mood = next((m for m in reversed(st.session_state.mood_logs) if m["date"] == date_str), None)

        if today_mood:
            score = today_mood["score"]
            css_cls = "mood-score-high" if score >= 7 else "mood-score-mid" if score >= 4 else "mood-score-low"
            st.markdown(f"<div class='{css_cls}'>Today: {score}/10</div>", unsafe_allow_html=True)
            st.caption(f"Note: {today_mood.get('note', '—')}")
            st.info("Mood already logged today. Come back tomorrow.")
        else:
            mood_score = st.slider("How are you feeling today?", 1, 10, 7)
            mood_note = st.text_input("What influenced your mood?", placeholder="e.g., Good workout, poor sleep")
            if st.button("Log Mood", type="primary"):
                st.session_state.mood_logs.append({"date": date_str, "score": mood_score, "note": mood_note})
                st.success(f"Mood logged: {mood_score}/10")
                time.sleep(1); st.rerun()

        st.markdown("---")
        st.subheader("📊 AI Weekly Discipline Review")
        if len(st.session_state.mood_logs) >= 2:
            mood_df = pd.DataFrame(st.session_state.mood_logs[-14:])
            st.line_chart(mood_df.set_index("date")["score"])
            avg = mood_df["score"].mean()
            consistency = mood_df["score"].std()
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Avg Mood Score", f"{avg:.1f}/10")
            with col2:
                st.metric("Consistency (lower = steadier)", f"±{consistency:.1f}")
            if avg >= 7:
                st.success("🔥 AI Review: High discipline detected. Your habits are paying off. Maintain intensity.")
            elif avg >= 5:
                st.warning("⚠️ AI Review: Moderate consistency. Find the pattern in your dip days.")
            else:
                st.error("🚨 AI Review: Low average mood. Review your sleep, nutrition, and routine immediately.")
        else:
            st.info("Log at least 2 days of mood to see the weekly review.")

# ── SUBJECT TRACKER ──────────────────────────
elif st.session_state.current_page == "📚 Subject Tracker (Academic)":
    st.title("📚 Academic Command Centre")
    domain = "Academic Subject 📚"
    tab1, tab2, tab3 = st.tabs(["🏛️ Attendance Vault", "📖 Syllabus Modules", "✅ Session Check-In"])

    with tab1:
        st.subheader("Attendance Vault — Safe Skip Calculator")
        st.write("AI calculates how many classes you can safely miss while staying above 75%.")

        for i, subj in enumerate(st.session_state.subjects):
            pct, safe_or_needed, label, css_cls = get_attendance_status(subj["total"], subj["attended"])
            days_left = days_until(subj["exam_date"])
            exam_badge = ""
            if days_left is not None:
                if days_left <= 14:
                    exam_badge = f" <span class='exam-soon'>Exam in {days_left}d</span>"
                else:
                    exam_badge = f" <span class='exam-ok'>Exam in {days_left}d</span>"

            icon = "🔴" if label == "Danger" else "🟡" if label == "On Edge" else "🟢"
            with st.expander(f"{icon} {subj['name']} — {pct:.0f}%", expanded=(label != "Safe")):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Attendance", f"{subj['attended']}/{subj['total']}")
                with col2:
                    if label == "Danger":
                        st.metric("Classes to Recover", f"{-safe_or_needed}", delta="⚠️ Below 75%", delta_color="inverse")
                    else:
                        st.metric("Safe Skips Left", f"{safe_or_needed}")
                with col3:
                    st.markdown(f"<span class='{css_cls}'>{label}</span>{exam_badge}", unsafe_allow_html=True)
                st.progress(min(pct / 100, 1.0))
                c1, c2, c3 = st.columns(3)
                with c1:
                    if st.button("✅ Attended", key=f"att_{i}"):
                        st.session_state.subjects[i]["total"] += 1
                        st.session_state.subjects[i]["attended"] += 1
                        st.rerun()
                with c2:
                    if st.button("❌ Missed", key=f"mis_{i}"):
                        st.session_state.subjects[i]["total"] += 1
                        st.rerun()
                with c3:
                    st.caption(f"Exam: {subj['exam_date']}")

        st.markdown("---")
        with st.expander("➕ Add New Subject"):
            new_name = st.text_input("Subject Name")
            c1, c2, c3 = st.columns(3)
            with c1: new_total = st.number_input("Total Classes", min_value=1, value=20)
            with c2: new_attended = st.number_input("Attended", min_value=0, value=15)
            with c3: new_exam = st.date_input("Exam Date")
            if st.button("Add Subject"):
                if new_name:
                    st.session_state.subjects.append({"name": new_name, "total": new_total, "attended": new_attended, "exam_date": str(new_exam)})
                    st.session_state.modules[new_name] = []
                    st.success(f"Added {new_name}!")
                    time.sleep(1); st.rerun()

    with tab2:
        st.subheader("Syllabus Countdown — Module Tracker")
        subject_names = list(st.session_state.modules.keys())
        if not subject_names:
            st.info("No subjects added yet.")
        else:
            selected_subj = st.selectbox("Select Subject", subject_names)
            mods = st.session_state.modules[selected_subj]
            subj_data = next((s for s in st.session_state.subjects if s["name"] == selected_subj), None)

            if subj_data:
                days_left = days_until(subj_data["exam_date"])
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("⏳ Days Until Exam", days_left if days_left is not None else "N/A")
                with col2:
                    done_count = sum(1 for m in mods if m["done"])
                    st.metric("Modules Complete", f"{done_count}/{len(mods)}")
                if mods:
                    st.progress(done_count / len(mods) if mods else 0)

            st.markdown("---")
            if not mods:
                st.info("No modules added for this subject yet.")
            else:
                for j, mod in enumerate(mods):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        icon = "✅" if mod["done"] else "⬜"
                        cls = "module-done" if mod["done"] else "module-pending"
                        st.markdown(f"<div class='module-row'><span class='{cls}'>{icon} {mod['name']}</span></div>", unsafe_allow_html=True)
                    with col2:
                        if st.button("Undo" if mod["done"] else "Mark Done", key=f"mod_{selected_subj}_{j}"):
                            st.session_state.modules[selected_subj][j]["done"] = not mod["done"]
                            st.rerun()

            st.markdown("---")
            with st.expander("➕ Add Module"):
                new_mod = st.text_input("Module Name", key="new_mod_input")
                if st.button("Add Module"):
                    if new_mod:
                        st.session_state.modules[selected_subj].append({"name": new_mod, "done": False})
                        st.success(f"Added: {new_mod}")
                        time.sleep(1); st.rerun()

    with tab3:
        st.write("Log your study sessions. Skipping costs ₹50.")
        st.markdown(f"**Sub-Streak:** `{st.session_state.streaks[domain]} Days`")
        if st.session_state.last_checkin[domain] == date_str:
            st.info("✅ Study protocol complete for today.")
        else:
            c1, c2 = st.columns(2)
            with c1:
                if st.button("✅ Session Completed", key="win_acad", use_container_width=True):
                    show_gif_and_process(domain, True)
            with c2:
                if st.button("😞 Skipped Session", key="fail_acad", type="primary", use_container_width=True):
                    show_gif_and_process(domain, False)

# ── LOCATIONS ───────────────────────────────
elif st.session_state.current_page == "🗺️ Locations Unlocked":
    st.title("🗺️ Territories Explored")
    st.write("Get out of your comfort zone. Track the zones you've conquered.")
    for loc in st.session_state.locations:
        st.markdown(f"""<div style="background-color:#1E1E1E;padding:15px;border-radius:8px;margin-bottom:10px;border-left:4px solid #FF5722;">
            <strong style="color:white;font-size:18px;">📍 {loc}</strong>
        </div>""", unsafe_allow_html=True)
    st.markdown("---")
    new_loc = st.text_input("Discover a new location?")
    if st.button("Log Discovery"):
        if new_loc:
            st.session_state.locations.insert(0, new_loc)
            st.success(f"Location Unlocked: {new_loc}!")
            time.sleep(1); st.rerun()

# ── AI AGENT ────────────────────────────────
elif st.session_state.current_page == "🤖 AI Agent":
    st.title("🤖 Agentic NLP Logger")
    st.write("Log expenses in **Tamil, English, or Tanglish**. AI extracts amount, category, and payment method.")

    user_input = st.text_input(
        "Tell the AI what you spent:",
        placeholder="e.g., 'Inniku mess la 80 rupees saaptu cash kuduthen' or 'Spent 200 on cab via GPay'"
    )

    if st.button("Extract & Log with AI", type="primary"):
        if user_input:
            with st.spinner("NLP Agent parsing multi-lingual input..."):
                time.sleep(1.2)
                input_lower = user_input.lower()
                extracted_amt = 0.0
                cat = "Other"
                payment = "Unknown"

                # Amount extraction
                tokens = input_lower.replace("₹", " ").replace(",", "").split()
                for word in tokens:
                    clean = word.rstrip("/-")
                    if clean.isdigit():
                        extracted_amt = float(clean)
                        break

                # Category — extended Tanglish + English keywords
                food_kw = ["food", "saapadu", "sapadu", "saaptom", "mess", "zomato", "swiggy", "biryani", "dosa", "idly", "idli", "chai", "tea", "lunch", "dinner", "breakfast", "kadai", "hotel", "restaurant", "parotta", "rice", "noodles", "coffee", "juice", "snack", "tiffin", "saap", "soru"]
                transport_kw = ["cab", "auto", "uber", "ola", "bus", "train", "metro", "petrol", "fuel", "ticket", "travel", "ride", "bike", "poyirundhen", "porom", "station", "share", "van"]
                grocery_kw = ["grocery", "groceries", "vegetables", "fruits", "market", "supermarket", "provision", "milk", "bread", "keerai", "kai", "pazham"]
                shop_kw = ["shopping", "shirt", "dress", "clothes", "amazon", "flipkart", "shoes", "jeans", "bag", "online", "vesham", "pant"]
                stationery_kw = ["pen", "notebook", "book", "stationery", "xerox", "photocopy", "notes", "printout", "paper"]
                personal_kw = ["haircut", "salon", "barber", "cream", "soap", "shampoo", "medicine", "tablet", "pharmacy", "health", "aathu", "cut"]

                if any(w in input_lower for w in food_kw): cat = "Food"
                elif any(w in input_lower for w in transport_kw): cat = "Transport"
                elif any(w in input_lower for w in grocery_kw): cat = "Groceries"
                elif any(w in input_lower for w in shop_kw): cat = "Shopping"
                elif any(w in input_lower for w in stationery_kw): cat = "Stationery"
                elif any(w in input_lower for w in personal_kw): cat = "Personal Care"

                # Payment method
                if any(w in input_lower for w in ["cash", "paisa", "kaiyila", "hand", "notes", "coin"]):
                    payment = "Cash"
                elif any(w in input_lower for w in ["upi", "gpay", "phonepe", "paytm", "online", "card", "neft", "transfer"]):
                    payment = "UPI/Card"

                # Results
                st.markdown("---")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("💰 Extracted Amount", f"₹{extracted_amt:,.0f}" if extracted_amt else "Not found")
                with col2:
                    st.metric("🏷️ Category", cat)
                with col3:
                    st.metric("💳 Payment", payment)

                if extracted_amt > 0:
                    note = f"[AI | {payment}] {user_input}"
                    if process_transaction("Expense", extracted_amt, cat, note):
                        st.success(f"✅ ₹{extracted_amt:,.0f} logged under **{cat}** via {payment}.")
                        st.info("Transaction routed to ledger. Check Budget Tracker for full history.")
                else:
                    st.error("⚠️ Could not detect an amount. Include a number like '150 rupees' or '₹200'.")
        else:
            st.warning("Type a sentence first.")

    st.markdown("---")
    st.subheader("📘 Try These Example Phrases")
    examples = [
        "Inniku mess la saaptu 80 rupees selavu aachu cash la",
        "Auto ku 60 rs kuduthen",
        "Zomato order 250 rupees GPay panna",
        "Bought notebook for 45 rupees cash",
        "Potheri kadaila groceries 320 rs",
        "Haircut 100 rupees cash",
        "Spent 180 on dinner at hotel",
        "Petrol 200 rupees pochu",
    ]
    for ex in examples:
        st.markdown(f"> _{ex}_")
