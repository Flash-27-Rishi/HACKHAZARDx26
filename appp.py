import streamlit as st
import streamlit as st
import streamlit.components.v1 as components  # ADD THIS LINE
import pandas as pd
from datetime import datetime, date, timedelta
import pytz
import time
import requests
import json
import re

# ==========================================
# 1. APP CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="Cjarvis Omni-Tracker",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

ist = pytz.timezone('Asia/Kolkata')

# ==========================================
# 2. STATE MANAGEMENT
# ==========================================
PAGES = [
    "⚡ Home Base",
    "💰 Budget Tracker & Analytics",
    "🏋️ Day Tracker (Physical)",
    "📚 Subject Tracker (Academic)",
    "🗺️ Locations Unlocked",
    "🤖 AI Agent",
    "📋 Activity Log",
    "📖 User Guide",
    "⚙️ Settings"
]

def init_state():
    defaults = {
        'current_page': "⚡ Home Base",
        'dashboard_widgets': ["Wallet", "Subjects", "Modules", "Mood", "Daily Digest"],
        'streak': 10,
        'balance': 5000.0,
        'lockbox': 0.0,
        'transactions': [],
        'locations': ["Kattankulathur Campus", "Potheri Railway Station", "Tech Park", "Hostel Block"],
        'streaks': {"Day Tracker 🏋️": 0, "Academic Subject 📚": 0},
        'last_checkin': {"Day Tracker 🏋️": None, "Academic Subject 📚": None},
        'weekly_history': [True, True, True, True, True, None, None],
        'subjects': [
            {"name": "Data Structures", "total": 30, "attended": 24, "exam_date": "2026-08-10"},
            {"name": "Operating Systems", "total": 28, "attended": 20, "exam_date": "2026-09-18"},
        ],
        'modules': {
            "Data Structures": [
                {"name": "Arrays & Strings", "done": True},
                {"name": "Trees & BST", "done": False},
            ],
            "Operating Systems": [
                {"name": "Process Management", "done": True},
            ],
        },
        'mood_logs': [],
        'daily_digest': [],
        'digest_generated_date': None,
        # --- New state keys (functional) ---
        'opening_balance': 5000.0,
        'income_sources': [],
        'monthly_budget': {},
        'budget_spent': {},
        'current_week': None,
        'last_streak_date': None,
        'deadlines': [
            {"name": "AI Mini Project", "date": "2026-08-10"},
            {"name": "Semester Exams", "date": "2026-09-18"},
            {"name": "System Hackathon", "date": "2026-10-02"}
        ],
        'github_token': '',
        'gist_id': '',
        'activity_log': [],
        'custom_banner_url': 'https://placehold.co/1200x260/1A1A1A/6C63FF?text=System+Active',
    }
    for key, default_val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default_val

    # Ensure subjects have modules
    for subj in st.session_state.subjects:
        if subj['name'] not in st.session_state.modules:
            st.session_state.modules[subj['name']] = []

init_state()

# ==========================================
# 3. GITHUB GIST SYNC
# ==========================================
KEYS_TO_SYNC = [
    'streak', 'balance', 'lockbox', 'transactions', 'locations',
    'streaks', 'last_checkin', 'weekly_history', 'subjects',
    'modules', 'mood_logs', 'opening_balance', 'income_sources',
    'monthly_budget', 'budget_spent', 'deadlines', 'custom_banner_url',
    'dashboard_widgets', 'activity_log'
]

def load_from_gist(token, gist_id):
    try:
        headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        res = requests.get(f"https://api.github.com/gists/{gist_id}", headers=headers)
        if res.status_code == 200:
            files = res.json().get('files', {})
            if 'cjarvis_state.json' in files:
                return json.loads(files['cjarvis_state.json']['content'])
    except Exception as e:
        st.sidebar.error(f"Load Error: {e}")
    return None

def save_to_gist(token, gist_id):
    try:
        headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        payload_data = {k: st.session_state[k] for k in KEYS_TO_SYNC if k in st.session_state}
        payload = {
            "files": {
                "cjarvis_state.json": {
                    "content": json.dumps(payload_data, indent=4)
                }
            }
        }
        res = requests.patch(f"https://api.github.com/gists/{gist_id}", headers=headers, json=payload)
        return res.status_code == 200
    except Exception as e:
        st.sidebar.error(f"Save Error: {e}")
        return False

# ==========================================
# 4. ORIGINAL V3 CSS (Aesthetic Dark)
# ==========================================
def apply_theme():
    st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700;800&family=Inter:wght@400;600;800&display=swap');
        
        /* Base Styling & Grid Background */
        html, body, [class*="css"] { 
            font-family: 'Inter', sans-serif; 
        }
        
        .stApp {
            background: linear-gradient(rgba(108, 99, 255, 0.03) 1px, transparent 1px),
                        linear-gradient(90deg, rgba(108, 99, 255, 0.03) 1px, transparent 1px),
                        #0E0E0E;
            background-size: 40px 40px;
            color: #E8E8E8 !important;
        }

        /* Header */
        [data-testid="stHeader"] {
            background: rgba(14, 14, 14, 0.85) !important;
            backdrop-filter: blur(12px) !important;
            height: 60px !important;
            border-bottom: 1px solid rgba(108, 99, 255, 0.15);
        }
        
        .block-container { 
            padding-top: 6rem !important; 
            padding-bottom: 2rem;
            max-width: 1450px !important; 
        }
        
        section.main { 
            padding-top: 0rem !important; 
        }

        /* Typography & Headings */
        h1, h2, h3, h4, .hero-title, div[data-testid="stMetricValue"] { 
            font-family: 'JetBrains Mono', monospace; 
        }
        
        .hero-title { 
            color: #FFFFFF; 
            font-weight: 800; 
            font-size: 3.8rem; 
            margin-bottom: 0px; 
            text-align: center; 
            text-shadow: 0 2px 20px rgba(108, 99, 255, 0.15);
            letter-spacing: -1px;
        }
        .hero-subtitle { 
            color: #6C63FF; 
            font-size: 1.2rem; 
            font-weight: 600; 
            margin-top: -5px; 
            margin-bottom: 25px; 
            text-align: center; 
            letter-spacing: 2px;
            opacity: 0.8;
        }

        /* Metric Widgets */
        div[data-testid="metric-container"] { 
            background: #1A1A1A; 
            border: 1px solid #2C2C2C; 
            border-radius: 16px; 
            padding: 18px; 
            box-shadow: 0 4px 20px rgba(0,0,0,0.3);
            transition: border 0.2s ease;
        }
        div[data-testid="metric-container"]:hover {
            border-color: #6C63FF;
        }
        div[data-testid="stMetricValue"] { 
            color: #E8E8E8 !important; 
            font-weight: 700; 
        }
        div[data-testid="stMetricLabel"] { 
            color: #A8A8A8 !important; 
            font-weight: 600; 
        }

        /* Custom Cards */
        .cjarvis-card { 
            background: #1A1A1A;
            border-radius: 18px; 
            padding: 22px; 
            margin-bottom: 15px; 
            border: 1px solid #2C2C2C; 
            box-shadow: 0 4px 20px rgba(0,0,0,0.25);
            min-height: 140px; 
            transition: all 0.25s ease;
            cursor: default;
        }
        .cjarvis-card:hover { 
            transform: translateY(-3px); 
            border-color: #6C63FF;
            box-shadow: 0 8px 30px rgba(108, 99, 255, 0.15);
        }
        .card-icon { 
            background: rgba(108, 99, 255, 0.08); 
            color: #6C63FF; 
            width: 45px; 
            height: 45px; 
            border-radius: 12px; 
            display: flex; 
            align-items: center; 
            justify-content: center; 
            font-size: 22px; 
            margin-bottom: 15px; 
            border: 1px solid rgba(108, 99, 255, 0.15);
        }
        .card-title { 
            font-size: 1.2rem; 
            font-weight: 800; 
            color: #F0F0F0; 
            margin-bottom: 10px; 
        }
        .card-text { 
            font-size: 0.9rem; 
            color: #B0B0B0; 
            line-height: 1.5;
        }

        /* Streak Element */
        .duo-streak { 
            background: linear-gradient(135deg, #6C63FF, #FF6584); 
            color: white; 
            padding: 8px 28px; 
            border-radius: 40px; 
            font-family: 'JetBrains Mono', monospace;
            font-weight: 800; 
            font-size: 18px; 
            display: block; 
            width: fit-content; 
            margin: 0 auto 12px auto; 
            box-shadow: 0 4px 20px rgba(108, 99, 255, 0.25); 
            text-align: center; 
        }

        /* Week Nodes */
        .week-container { 
            display: flex; 
            justify-content: center; 
            gap: 18px; 
            margin-bottom: 30px; 
            background: rgba(108, 99, 255, 0.03); 
            padding: 16px 20px; 
            border-radius: 16px; 
            border: 1px solid rgba(108, 99, 255, 0.08);
        }
        .day-node { 
            display: flex; 
            flex-direction: column; 
            align-items: center; 
            gap: 6px; 
        }
        .circle { 
            width: 40px; 
            height: 40px; 
            border-radius: 50%; 
            display: flex; 
            align-items: center; 
            justify-content: center; 
            font-weight: 800; 
            font-size: 16px; 
            font-family: 'JetBrains Mono', monospace;
            transition: all 0.2s ease;
        }
        .circle.done { 
            background: rgba(108, 99, 255, 0.15); 
            color: #6C63FF; 
            border: 1px solid #6C63FF; 
            box-shadow: 0 0 15px rgba(108, 99, 255, 0.15);
        }
        .circle.missed { 
            background: rgba(255, 101, 132, 0.12); 
            color: #FF6584; 
            border: 1px solid #FF6584; 
            box-shadow: 0 0 15px rgba(255, 101, 132, 0.12);
        }
        .circle.future { 
            background: #1A1A1A; 
            color: #555; 
            border: 1px solid #333; 
        }
        .day-label { 
            font-size: 12px; 
            font-weight: 700; 
            color: #888; 
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        /* Module rows */
        .module-row { 
            display: flex; 
            align-items: center; 
            gap: 10px; 
            padding: 10px 0; 
            border-bottom: 1px solid #2A2A2A; 
        }
        .module-done { 
            color: #6C63FF; 
            font-weight: 700; 
        }
        .module-pending { 
            color: #666; 
        }

        /* Digest */
        .digest-item { 
            background: rgba(20,20,20,0.9); 
            border-left: 3px solid #6C63FF; 
            padding: 12px 18px; 
            border-radius: 8px; 
            margin-bottom: 10px; 
            color: #E0E0E0; 
            font-size: 14px; 
            font-family: 'JetBrains Mono', monospace;
            box-shadow: 0 2px 8px rgba(0,0,0,0.2);
        }
        
        /* Time & Date */
        .live-time { 
            font-size: 3rem; 
            font-weight: 800; 
            color: #F0F0F0; 
            font-family: 'JetBrains Mono', monospace; 
            text-align: center; 
            text-shadow: 0 2px 10px rgba(108, 99, 255, 0.1);
            letter-spacing: 2px;
        }
        .live-date { 
            font-size: 1.1rem; 
            color: #A8A8A8; 
            text-align: center; 
            margin-bottom: 25px; 
            text-transform: uppercase; 
            letter-spacing: 3px; 
            font-weight: 600;
        }
        
        /* Status Badges */
        .att-safe { 
            color: #4ECDC4; 
            font-weight: 700; 
        }
        .att-warning { 
            color: #FFD93D; 
            font-weight: 700; 
        }
        .att-danger { 
            color: #FF6584; 
            font-weight: 700; 
        }
        .exam-soon { 
            color: #FF6584; 
            font-weight: 700; 
            font-size: 12px; 
        }
        .exam-ok { 
            color: #4ECDC4; 
            font-weight: 700; 
            font-size: 12px; 
        }
        
        /* Mood */
        .mood-score-high { 
            color: #4ECDC4; 
            font-weight: 800; 
            font-size: 18px; 
            font-family: 'JetBrains Mono', monospace; 
        }
        .mood-score-mid { 
            color: #FFD93D; 
            font-weight: 800; 
            font-size: 18px; 
            font-family: 'JetBrains Mono', monospace; 
        }
        .mood-score-low { 
            color: #FF6584; 
            font-weight: 800; 
            font-size: 18px; 
            font-family: 'JetBrains Mono', monospace; 
        }

        /* Buttons */
        .stButton button {
            background: #6C63FF;
            color: white;
            border: none;
            border-radius: 40px;
            font-weight: 600;
            transition: all 0.2s ease;
        }
        .stButton button:hover {
            background: #5A52D5;
            box-shadow: 0 4px 20px rgba(108, 99, 255, 0.3);
            transform: scale(1.01);
        }
        .stButton button:focus {
            box-shadow: 0 0 0 2px rgba(108, 99, 255, 0.3);
        }
        .stButton button[data-baseweb="button"]:nth-child(2) {
            background: #2A2A2A;
            color: #E8E8E8;
            border: 1px solid #444;
        }
        .stButton button[data-baseweb="button"]:nth-child(2):hover {
            background: #333;
            border-color: #6C63FF;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            background: #121212;
            border-right: 1px solid #2A2A2A;
        }
        section[data-testid="stSidebar"] .css-1d391kg {
            background: #121212;
        }
        section[data-testid="stSidebar"] .stRadio label {
            color: #B0B0B0;
            font-weight: 500;
        }
        section[data-testid="stSidebar"] .stRadio label:hover {
            color: #E8E8E8;
        }
        section[data-testid="stSidebar"] .stRadio [data-baseweb="radio"] input:checked ~ div {
            border-color: #6C63FF;
        }
        .stMultiSelect [data-baseweb="tag"] {
            background: #2A2A2A;
            color: #E8E8E8;
            border: 1px solid #444;
        }

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] button {
            color: #888;
            font-weight: 600;
            border-bottom: 2px solid transparent;
        }
        .stTabs [data-baseweb="tab-list"] button[aria-selected="true"] {
            color: #6C63FF;
            border-bottom-color: #6C63FF;
        }

        /* Expanders */
        .streamlit-expanderHeader {
            color: #E8E8E8;
            background: #1A1A1A;
            border-radius: 12px;
            border: 1px solid #2C2C2C;
        }
        .streamlit-expanderHeader:hover {
            border-color: #6C63FF;
        }

        /* Progress */
        .stProgress > div > div {
            background: #6C63FF !important;
        }

        /* Dataframe */
        .stDataFrame {
            background: #1A1A1A;
            border-radius: 12px;
            border: 1px solid #2C2C2C;
        }
        .stDataFrame thead tr th {
            color: #B0B0B0 !important;
            font-weight: 600;
        }
        .stDataFrame tbody tr td {
            color: #E8E8E8 !important;
        }

        /* Alerts */
        .stAlert {
            border-radius: 12px;
            border-left: 4px solid #6C63FF;
            background: #1A1A1A;
        }
        .stAlert[data-baseweb="notification"] {
            background: #1A1A1A;
        }

        /* Code */
        .stCodeBlock {
            background: #1A1A1A;
            border-radius: 12px;
            border: 1px solid #2C2C2C;
        }

        img {
            border-radius: 12px;
        }

        /* Card text */
        .cjarvis-card h4 {
            color: #B0B0B0;
            font-weight: 600;
        }
        .cjarvis-card h2 {
            color: #FFFFFF;
            font-weight: 800;
        }
        .cjarvis-card p {
            color: #888;
        }
    </style>
    """, unsafe_allow_html=True)

apply_theme()

# ==========================================
# 5. CORE ENGINE FUNCTIONS
# ==========================================
def log_action(action):
    timestamp = datetime.now(ist).strftime("%Y-%m-%d %H:%M:%S")
    st.session_state.activity_log.insert(0, {
        'timestamp': timestamp,
        'action': action
    })

def process_transaction(txn_type, amount, category, note):
    if txn_type in ["Expense", "Penalty"]:
        if st.session_state.balance < amount and txn_type != "Penalty":
            st.error("Transaction Failed: Insufficient funds.")
            return False
        st.session_state.balance -= amount
        if txn_type == "Penalty":
            st.session_state.lockbox += amount
    elif txn_type == "Income":
        st.session_state.balance += amount
    
    txn_time = datetime.now(ist).strftime("%Y-%m-%d %H:%M")
    st.session_state.transactions.insert(0, {
        "Date": txn_time, "Type": txn_type, "Category": category,
        "Amount (₹)": amount, "Note": note
    })
    log_action(f"{txn_type} ₹{amount} - {category} ({note})")
    return True

def get_attendance_status(total, attended):
    if total == 0:
        return 0, 0, "No Data", "att-warning"
    pct = (attended / total) * 100
    safe_skips = max(0, int((attended - 0.75 * total) / 0.75))
    if pct >= 85: return pct, safe_skips, "Safe", "att-safe"
    elif pct >= 75: return pct, safe_skips, "On Edge", "att-warning"
    else:
        t, a, needed = total, attended, 0
        while a / t < 0.75 and needed < 100:
            t += 1; a += 1; needed += 1
        return pct, -needed, "Danger", "att-danger"

def days_until(date_str_iso):
    try:
        target = datetime.strptime(date_str_iso, "%Y-%m-%d").date()
        return (target - date.today()).days
    except:
        return None

def generate_digest():
    digest = []
    for subj in st.session_state.subjects:
        pct, safe, label, _ = get_attendance_status(subj["total"], subj["attended"])
        if label == "Danger": digest.append(f"🚨 {subj['name']}: Critical at {pct:.0f}%. Attend immediately.")
        elif label == "On Edge": digest.append(f"⚠️ {subj['name']}: {pct:.0f}% — {safe} skips left.")
    
    total_spent = sum(t["Amount (₹)"] for t in st.session_state.transactions if t["Type"] in ["Expense", "Penalty"])
    if total_spent > 0:
        digest.append(f"💸 ₹{total_spent:,.0f} spent. Remaining: ₹{st.session_state.balance:,.0f}.")
    digest.append(f"🔥 Streak: {st.session_state.streak} days. Maintain Monolithic Focus.")
    return digest

# ==========================================
# 6. WEEKLY RESET & STREAK LOGIC
# ==========================================
def check_weekly_reset():
    today = date.today()
    week_num = today.isocalendar()[1]
    if st.session_state.current_week != week_num:
        st.session_state.weekly_history = [None] * 7
        st.session_state.current_week = week_num
        log_action("Weekly history reset")
    return (today.weekday() + 1) % 7  # day_index

def update_overall_streak():
    today_str = date.today().strftime("%B %d, %Y")
    phys_done = st.session_state.last_checkin.get("Day Tracker 🏋️") == today_str
    acad_done = st.session_state.last_checkin.get("Academic Subject 📚") == today_str
    if phys_done and acad_done:
        if st.session_state.last_streak_date != today_str:
            st.session_state.streak += 1
            st.session_state.last_streak_date = today_str
            log_action(f"Overall streak increased to {st.session_state.streak}")
    else:
        # If both are not done, we don't auto-reset; reset only when user fails a check-in
        pass

# ==========================================
# 7. SIDEBAR & NAVIGATION
# ==========================================
with st.sidebar:
    st.markdown("<h2 style='color:#6C63FF; font-family: JetBrains Mono; font-weight:800;'>CJARVIS_OS</h2>", unsafe_allow_html=True)
    st.caption("👤 User: Monolith Agent | Core Online")

    # GitHub Sync
    st.markdown("---")
    with st.expander("🔐 Sync with GitHub", expanded=False):
        token = st.text_input("GitHub Token", type="password", value=st.session_state.github_token or "")
        gist_id = st.text_input("Gist ID", value=st.session_state.gist_id or "")
        if st.button("Save Credentials & Load", use_container_width=True):
            if token and gist_id:
                st.session_state.github_token = token
                st.session_state.gist_id = gist_id
                with st.spinner("Loading from Gist..."):
                    remote = load_from_gist(token, gist_id)
                    if remote:
                        for k, v in remote.items():
                            if k in st.session_state:
                                st.session_state[k] = v
                        st.success("State loaded from Gist!")
                        log_action("Loaded state from Gist")
                    else:
                        st.error("Load failed. Check token/gist ID.")
            else:
                st.warning("Enter both token and Gist ID.")
        if st.button("Push to Gist", use_container_width=True):
            if st.session_state.github_token and st.session_state.gist_id:
                with st.spinner("Pushing..."):
                    if save_to_gist(st.session_state.github_token, st.session_state.gist_id):
                        st.success("State saved to Gist!")
                        log_action("Pushed state to Gist")
                    else:
                        st.error("Push failed.")
            else:
                st.warning("No credentials stored.")

    st.markdown("---")
    st.metric("Wallet Balance", f"₹{st.session_state.balance:,.2f}")
    st.metric("Locked Savings", f"₹{st.session_state.lockbox:,.2f}")
    
    st.markdown("---")
    try:
        rad_idx = PAGES.index(st.session_state.current_page)
    except ValueError:
        rad_idx = 0
    selected_page = st.radio("System Modules", PAGES, index=rad_idx)
    st.session_state.current_page = selected_page
    
    if st.session_state.current_page == "⚡ Home Base":
        st.markdown("---")
        widgets = st.multiselect(
            "Dashboard Layout",
            options=["Wallet", "Subjects", "Modules", "Mood", "Daily Digest"],
            default=st.session_state.dashboard_widgets
        )
        st.session_state.dashboard_widgets = widgets

# ==========================================
# 8. MAIN VIEWS
# ==========================================
now_time = datetime.now(ist)
today_str = now_time.strftime("%B %d, %Y")
day_index = check_weekly_reset()
update_overall_streak()

if st.session_state.current_page == "⚡ Home Base":
    
    # Header Elements
    st.markdown(f"<div class='duo-streak'>SYSTEM STREAK: {st.session_state.streak}</div>", unsafe_allow_html=True)
    st.markdown("<h1 class='hero-title'>CJARVIS OVERRIDE.</h1>", unsafe_allow_html=True)
    st.markdown("<h3 class='hero-subtitle'>// INITIATE MONK MODE //</h3>", unsafe_allow_html=True)
    
    # Live time/date
    st.markdown(f"<div class='live-time'>{now_time.strftime('%I:%M:%S %p')}</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='live-date'>{now_time.strftime('%A • %d %B %Y')}</div>", unsafe_allow_html=True)

    # Banner
    st.image(st.session_state.custom_banner_url, use_container_width=True)

    # Weekly Grid
    days_labels = ["Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"]
    html_nodes = ""
    for i, status in enumerate(st.session_state.weekly_history):
        cls = "done" if status is True else "missed" if status is False else "future"
        icon = "✓" if status is True else "✗" if status is False else "·"
        html_nodes += f"<div class='day-node'><div class='circle {cls}'>{icon}</div><div class='day-label'>{days_labels[i]}</div></div>"
    st.markdown(f"<div class='week-container'>{html_nodes}</div>", unsafe_allow_html=True)

    # DYNAMIC DASHBOARD
    st.subheader("⚡ System Dashboard")
    widgets = st.session_state.dashboard_widgets
    
    if widgets:
        visible_widgets = [w for w in widgets if w != "Daily Digest"]
        cols = st.columns(len(visible_widgets) if visible_widgets else 1)
        col_idx = 0
        
        if "Wallet" in widgets:
            with cols[col_idx]: 
                st.metric("Liquid Capital", f"₹{st.session_state.balance:,.0f}")
            col_idx += 1
            
        if "Subjects" in widgets:
            with cols[col_idx]:
                danger = sum(1 for s in st.session_state.subjects if get_attendance_status(s["total"], s["attended"])[2] == "Danger")
                st.metric("Vault Risks", f"{danger}/{len(st.session_state.subjects)}", delta="⚠️ Breach" if danger else "✅ Secure", delta_color="inverse" if danger else "normal")
            col_idx += 1
            
        if "Modules" in widgets:
            with cols[col_idx]:
                all_mods = [m for mods in st.session_state.modules.values() for m in mods]
                done_mods = sum(1 for m in all_mods if m["done"])
                st.metric("Node Execution", f"{done_mods}/{len(all_mods) if all_mods else 0}")
            col_idx += 1
            
        if "Mood" in widgets:
            with cols[col_idx]:
                mood_today = next((m["score"] for m in reversed(st.session_state.mood_logs) if m["date"] == today_str), None)
                st.metric("System State", f"{mood_today}/10" if mood_today else "Uncalibrated")

        if "Daily Digest" in widgets:
            st.markdown("---")
            if st.session_state.digest_generated_date != today_str:
                st.session_state.daily_digest = generate_digest()
                st.session_state.digest_generated_date = today_str
                log_action("Auto-generated daily digest")
            if st.button("🔄 Regenerate Digest", use_container_width=True):
                st.session_state.daily_digest = generate_digest()
                st.session_state.digest_generated_date = today_str
                log_action("Manual digest regeneration")
                st.rerun()

            if st.session_state.daily_digest:
                for item in st.session_state.daily_digest:
                    st.markdown(f"<div class='digest-item'>{item}</div>", unsafe_allow_html=True)
            else:
                st.info("System awaiting protocol scan.")

    st.markdown("---")
    
    # DEADLINE COUNTDOWN
    st.subheader("⏳ Deadline Countdown")
    deadlines = st.session_state.deadlines
    if deadlines:
        cd_cols = st.columns(min(len(deadlines), 4))
        for idx, item in enumerate(deadlines):
            with cd_cols[idx % len(cd_cols)]:
                d = days_until(item["date"])
                if d is not None and d >= 0:
                    st.markdown(f"""
                    <div class="cjarvis-card">
                        <h4>{item['name']}</h4>
                        <h2 style="color:#6C63FF; font-weight:800;">{d} Days</h2>
                        <p>{max(0, d*24)} Hours Remaining</p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="cjarvis-card" style="border-color:#FF6584;">
                        <h4>{item['name']}</h4>
                        <h2 style="color:#FF6584; font-weight:800;">EXPIRED</h2>
                    </div>
                    """, unsafe_allow_html=True)
    else:
        st.info("No deadlines set. Add them in Settings.")

    st.markdown("---")

    # Quick-Nav Cards
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("""<div class="cjarvis-card"><div class="card-icon">💰</div><div class="card-title">FINANCIAL LEDGER</div>
        <div class="card-text">Monitor strict capital outflows. Automatic protocol penalties applied on failure.</div></div>""", unsafe_allow_html=True)
        if st.button("ACCESS LEDGER →", key="nav_budget", use_container_width=True):
            st.session_state.current_page = "💰 Budget Tracker & Analytics"
            st.rerun()

        st.markdown("""<div class="cjarvis-card"><div class="card-icon">📚</div><div class="card-title">ACADEMIC VAULT</div>
        <div class="card-text">Track Anna University syllabus modules & strict attendance boundaries.</div></div>""", unsafe_allow_html=True)
        if st.button("ACCESS ACADEMICS →", key="nav_subject", use_container_width=True):
            st.session_state.current_page = "📚 Subject Tracker (Academic)"
            st.rerun()
    
    with c2:
        st.markdown("""<div class="cjarvis-card"><div class="card-icon">🏋️</div><div class="card-title">PHYSICAL PROTOCOL</div>
        <div class="card-text">Log physical objectives & monitor biomonitoring sync scores.</div></div>""", unsafe_allow_html=True)
        if st.button("ACCESS PROTOCOL →", key="nav_day", use_container_width=True):
            st.session_state.current_page = "🏋️ Day Tracker (Physical)"
            st.rerun()

        st.markdown("""<div class="cjarvis-card"><div class="card-icon">🤖</div><div class="card-title">AI NLP TERMINAL</div>
        <div class="card-text">Process unstructured data strings (Tanglish/English) into ledger transactions.</div></div>""", unsafe_allow_html=True)
        if st.button("ACCESS AI AGENT →", key="nav_ai", use_container_width=True):
            st.session_state.current_page = "🤖 AI Agent"
            st.rerun()
        
        st.image(st.session_state.custom_banner_url, use_container_width=True)

# ==========================================
# BUDGET TRACKER (enhanced)
# ==========================================
elif st.session_state.current_page == "💰 Budget Tracker & Analytics":
    st.title("💰 Ledger & Analytics")

    with st.expander("⚙️ Wallet Setup & Budget", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            opening = st.number_input("Opening Balance", value=st.session_state.opening_balance, step=100.0)
            if st.button("Update Opening Balance"):
                st.session_state.opening_balance = opening
                st.session_state.balance = opening - sum(t["Amount (₹)"] for t in st.session_state.transactions if t["Type"] in ["Expense", "Penalty"]) + sum(t["Amount (₹)"] for t in st.session_state.transactions if t["Type"] == "Income")
                log_action(f"Set opening balance to ₹{opening}")
                st.success("Opening balance updated!")
                st.rerun()
        with col2:
            st.write("**Income Sources**")
            source = st.text_input("Source name")
            amount = st.number_input("Amount", min_value=0.0, step=100.0)
            if st.button("Add Income Source"):
                if source and amount > 0:
                    st.session_state.income_sources.append({"source": source, "amount": amount, "date": date.today().isoformat()})
                    process_transaction("Income", amount, source, f"Added income source: {source}")
                    log_action(f"Added income source: {source} ₹{amount}")
                    st.success("Income source added!")
                    st.rerun()
            st.write("**Current Sources:**")
            for s in st.session_state.income_sources:
                st.caption(f"- {s['source']}: ₹{s['amount']} ({s['date']})")

        st.markdown("---")
        st.subheader("📊 Monthly Budget by Category")
        categories = ["Food", "Transport", "Groceries", "Shopping", "Stationery", "Personal Care", "Entertainment", "Other"]
        for cat in categories:
            col1, col2 = st.columns([2,1])
            with col1:
                budget_val = st.number_input(f"Budget for {cat}", min_value=0.0, step=100.0, key=f"budget_{cat}", value=st.session_state.monthly_budget.get(cat, 0.0))
            with col2:
                spent = sum(t["Amount (₹)"] for t in st.session_state.transactions if t["Category"] == cat and t["Type"] in ["Expense", "Penalty"])
                st.metric("Spent", f"₹{spent:,.0f}")
            st.session_state.monthly_budget[cat] = budget_val
        if st.button("Save Budget"):
            log_action("Updated monthly budget")
            st.success("Budget saved!")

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

                # Budget vs Actual
                st.subheader("Budget vs Actual (Monthly)")
                budget_data = []
                for cat, budget in st.session_state.monthly_budget.items():
                    if budget > 0:
                        spent = sum(t["Amount (₹)"] for t in st.session_state.transactions if t["Category"] == cat and t["Type"] in ["Expense", "Penalty"])
                        budget_data.append({"Category": cat, "Budget": budget, "Spent": spent})
                if budget_data:
                    bdf = pd.DataFrame(budget_data)
                    st.dataframe(bdf, use_container_width=True)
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

# ==========================================
# DAY TRACKER
# ==========================================
elif st.session_state.current_page == "🏋️ Day Tracker (Physical)":
    st.title("🏋️ Physical Protocol + Mood Sync")
    domain = "Day Tracker 🏋️"
    tab1, tab2 = st.tabs(["🎯 Daily Check-In", "😶 Mood Sync"])

    with tab1:
        st.write("Missing a physical goal triggers an automatic ₹50 savings transfer.")
        st.markdown(f"**Sub-Streak:** `{st.session_state.streaks[domain]} Days`")
        
        if st.session_state.last_checkin[domain] == today_str:
            st.info("✅ Physical protocol complete for today. Rest up.")
        else:
            c1, c2 = st.columns(2)
            with c1:
                if st.button("💪 I dominated today", key="win_day", use_container_width=True):
                    st.session_state.last_checkin[domain] = today_str
                    st.session_state.streaks[domain] += 1
                    st.session_state.weekly_history[day_index] = True
                    update_overall_streak()
                    log_action(f"Physical check-in: DOMINATED (sub-streak {st.session_state.streaks[domain]})")
                    st.success(f"What if you can? {domain} streak increased. 🔥")
                    time.sleep(2.5); st.rerun()
            with c2:
                if st.button("😞 I made excuses", key="fail_day", type="primary", use_container_width=True):
                    st.session_state.last_checkin[domain] = today_str
                    st.session_state.streaks[domain] = 0
                    st.session_state.weekly_history[day_index] = False
                    penalty = 50.0
                    if process_transaction("Penalty", penalty, "Behavioral Fine", f"Failed {domain} goal"):
                        log_action(f"Penalty ₹{penalty} for failing physical check-in")
                        st.error(f"Broke your streak? I'll break YOU. ₹{penalty} penalty applied.")
                    st.session_state.last_streak_date = None
                    time.sleep(2.5); st.rerun()

    with tab2:
        st.subheader("😶 Mood Sync — Daily Score")
        today_mood = next((m for m in reversed(st.session_state.mood_logs) if m["date"] == today_str), None)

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
                st.session_state.mood_logs.append({"date": today_str, "score": mood_score, "note": mood_note})
                log_action(f"Mood logged: {mood_score}/10 - {mood_note}")
                st.success(f"Mood logged: {mood_score}/10")
                time.sleep(1); st.rerun()

# ==========================================
# SUBJECT TRACKER
# ==========================================
elif st.session_state.current_page == "📚 Subject Tracker (Academic)":
    st.title("📚 Academic Command Centre")
    domain = "Academic Subject 📚"
    tab1, tab2, tab3 = st.tabs(["🏛️ Attendance Vault", "📖 Syllabus Modules", "✅ Session Check-In"])

    with tab1:
        with st.expander("➕ Add/Edit Subjects"):
            col1, col2 = st.columns(2)
            with col1:
                new_name = st.text_input("Subject Name")
                new_total = st.number_input("Total Classes", min_value=1, value=30)
                new_attended = st.number_input("Attended", min_value=0, value=20)
                new_exam = st.date_input("Exam Date", value=date.today() + timedelta(days=30))
                if st.button("Add Subject"):
                    if new_name and new_name not in [s['name'] for s in st.session_state.subjects]:
                        st.session_state.subjects.append({"name": new_name, "total": new_total, "attended": new_attended, "exam_date": str(new_exam)})
                        st.session_state.modules[new_name] = []
                        log_action(f"Added subject: {new_name}")
                        st.success(f"Added {new_name}!")
                        st.rerun()
                    else:
                        st.warning("Subject already exists or name missing.")
            with col2:
                subject_names = [s['name'] for s in st.session_state.subjects]
                if subject_names:
                    del_subj = st.selectbox("Select subject to delete", subject_names)
                    if st.button("Delete Subject", type="primary"):
                        st.session_state.subjects = [s for s in st.session_state.subjects if s['name'] != del_subj]
                        if del_subj in st.session_state.modules:
                            del st.session_state.modules[del_subj]
                        log_action(f"Deleted subject: {del_subj}")
                        st.success(f"Deleted {del_subj}")
                        st.rerun()

        for i, subj in enumerate(st.session_state.subjects):
            pct, safe_or_needed, label, css_cls = get_attendance_status(subj["total"], subj["attended"])
            days_left = days_until(subj["exam_date"])
            exam_badge = f" <span class='exam-soon'>Exam in {days_left}d</span>" if days_left and days_left <= 14 else f" <span class='exam-ok'>Exam in {days_left}d</span>" if days_left else ""
            icon = "🔴" if label == "Danger" else "🟡" if label == "On Edge" else "🟢"
            
            with st.expander(f"{icon} {subj['name']} — {pct:.0f}%", expanded=(label != "Safe")):
                col1, col2, col3 = st.columns(3)
                with col1: st.metric("Attendance", f"{subj['attended']}/{subj['total']}")
                with col2:
                    if label == "Danger": st.metric("Classes to Recover", f"{-safe_or_needed}", delta="⚠️ Below 75%", delta_color="inverse")
                    else: st.metric("Safe Skips Left", f"{safe_or_needed}")
                with col3: st.markdown(f"<span class='{css_cls}'>{label}</span>{exam_badge}", unsafe_allow_html=True)
                
                c1, c2, _ = st.columns(3)
                with c1:
                    if st.button("✅ Attended", key=f"att_{i}"):
                        st.session_state.subjects[i]["total"] += 1
                        st.session_state.subjects[i]["attended"] += 1
                        log_action(f"Marked attended for {subj['name']}")
                        st.rerun()
                with c2:
                    if st.button("❌ Missed", key=f"mis_{i}"):
                        st.session_state.subjects[i]["total"] += 1
                        log_action(f"Marked missed for {subj['name']}")
                        st.rerun()

    with tab2:
        subject_names = list(st.session_state.modules.keys())
        if subject_names:
            selected_subj = st.selectbox("Select Subject", subject_names)
            mods = st.session_state.modules[selected_subj]
            with st.expander("➕ Add Module"):
                new_mod = st.text_input("Module Name", key="new_mod_input")
                if st.button("Add Module"):
                    if new_mod:
                        st.session_state.modules[selected_subj].append({"name": new_mod, "done": False})
                        log_action(f"Added module '{new_mod}' to {selected_subj}")
                        st.success(f"Added: {new_mod}")
                        st.rerun()
            for j, mod in enumerate(mods):
                col1, col2 = st.columns([3, 1])
                with col1:
                    icon = "✅" if mod["done"] else "⬜"
                    cls = "module-done" if mod["done"] else "module-pending"
                    st.markdown(f"<div class='module-row'><span class='{cls}'>{icon} {mod['name']}</span></div>", unsafe_allow_html=True)
                with col2:
                    if st.button("Undo" if mod["done"] else "Mark Done", key=f"mod_{selected_subj}_{j}"):
                        st.session_state.modules[selected_subj][j]["done"] = not mod["done"]
                        log_action(f"Toggled module '{mod['name']}' in {selected_subj}")
                        st.rerun()
        else:
            st.info("Add a subject first.")

    with tab3:
        st.write("Log your study sessions. Skipping costs ₹50.")
        st.markdown(f"**Sub-Streak:** `{st.session_state.streaks[domain]} Days`")
        if st.session_state.last_checkin[domain] == today_str:
            st.info("✅ Study protocol complete for today.")
        else:
            c1, c2 = st.columns(2)
            with c1:
                if st.button("✅ Session Completed", key="win_acad", use_container_width=True):
                    st.session_state.last_checkin[domain] = today_str
                    st.session_state.streaks[domain] += 1
                    st.session_state.weekly_history[day_index] = True
                    update_overall_streak()
                    log_action(f"Academic check-in: COMPLETED (sub-streak {st.session_state.streaks[domain]})")
                    st.success(f"What if you can? {domain} streak increased. 🔥")
                    time.sleep(2.5); st.rerun()
            with c2:
                if st.button("😞 Skipped Session", key="fail_acad", type="primary", use_container_width=True):
                    st.session_state.last_checkin[domain] = today_str
                    st.session_state.streaks[domain] = 0
                    st.session_state.weekly_history[day_index] = False
                    penalty = 50.0
                    if process_transaction("Penalty", penalty, "Behavioral Fine", f"Failed {domain} goal"):
                        log_action(f"Penalty ₹{penalty} for failing academic check-in")
                        st.error(f"Broke your streak? I'll break YOU. ₹{penalty} penalty applied.")
                    st.session_state.last_streak_date = None
                    time.sleep(2.5); st.rerun()

# ==========================================
# LOCATIONS
# ==========================================
elif st.session_state.current_page == "🗺️ Locations Unlocked":
    st.title("🗺️ Territories Explored")
    for loc in st.session_state.locations:
        st.markdown(f"""<div style="background-color:#1A1A1A;padding:15px;border-radius:12px;margin-bottom:10px;border-left:4px solid #6C63FF;">
            <strong style="color:white;font-size:18px;">📍 {loc}</strong>
        </div>""", unsafe_allow_html=True)
    new_loc = st.text_input("Discover a new location?")
    if st.button("Log Discovery"):
        if new_loc:
            st.session_state.locations.insert(0, new_loc)
            log_action(f"Unlocked location: {new_loc}")
            st.success(f"Location Unlocked: {new_loc}!")
            time.sleep(1); st.rerun()

# ==========================================
# AI AGENT (with real parser)
# ==========================================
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

                # Amount
                amount_match = re.search(r'(\d+(?:\.\d+)?)', user_input)
                if amount_match:
                    extracted_amt = float(amount_match.group(1))

                # Category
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

                # Payment
                if any(w in input_lower for w in ["cash", "paisa", "kaiyila", "hand", "notes", "coin"]):
                    payment = "Cash"
                elif any(w in input_lower for w in ["upi", "gpay", "phonepe", "paytm", "online", "card", "neft", "transfer"]):
                    payment = "UPI/Card"

                confidence = 80 if extracted_amt > 0 else 0

                st.markdown("---")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("💰 Extracted Amount", f"₹{extracted_amt:,.0f}" if extracted_amt else "Not found")
                with col2:
                    st.metric("🏷️ Category", cat)
                with col3:
                    st.metric("💳 Payment", payment)

                st.progress(confidence/100)
                st.caption(f"Confidence: {confidence}%")

                if extracted_amt > 0:
                    note = f"[AI | {payment}] {user_input}"
                    if process_transaction("Expense", extracted_amt, cat, note):
                        log_action(f"AI logged expense ₹{extracted_amt} - {cat}")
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
        st.code(ex)

# ==========================================
# ACTIVITY LOG
# ==========================================
elif st.session_state.current_page == "📋 Activity Log":
    st.title("📋 Activity Log")
    if not st.session_state.activity_log:
        st.info("No activity logged yet.")
    else:
        df = pd.DataFrame(st.session_state.activity_log)
        search = st.text_input("Search actions", placeholder="Type keyword...")
        if search:
            df = df[df['action'].str.contains(search, case=False)]
        st.dataframe(df, use_container_width=True, hide_index=True)
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Clear Log"):
                st.session_state.activity_log = []
                st.rerun()
        with col2:
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Export CSV",
                data=csv,
                file_name=f"cjarvis_activity_{date.today()}.csv",
                mime="text/csv"
            )

# ==========================================
# USER GUIDE
# ==========================================
elif st.session_state.current_page == "📖 User Guide":
    st.title("📖 User Guide")
    st.markdown("""
    ### Welcome to Cjarvis Omni-Tracker

    **Cjarvis** is your personal discipline and tracking system. Below is a quick overview of each module.

    ---

    #### ⚡ Home Base
    - **Dashboard** – view key metrics (wallet, subject risks, module progress, mood).
    - **Weekly Grid** – track your daily check‑ins (physical & academic). Auto‑resets every Monday.
    - **Daily Digest** – automatically generated each new day; hit "Regenerate" to refresh.
    - **Deadline Countdown** – see days remaining; add/edit in Settings.
    - **Quick‑Nav Cards** – one‑click access to all modules.

    ---

    #### 💰 Budget Tracker & Analytics
    - **Wallet Setup** – set opening balance, add income sources, and define monthly budgets per category.
    - **Ledger** – view all transactions with filters.
    - **Analytics** – spending by category, daily trends, budget vs actual, penalty savings.
    - **Manual Entry** – log expenses or income.

    ---

    #### 🏋️ Day Tracker (Physical)
    - **Daily Check‑In** – mark your physical goal as done or missed. Missing incurs a ₹50 penalty.
    - **Mood Sync** – log your daily mood (1–10) with a note. Tracks trends over time.

    ---

    #### 📚 Subject Tracker (Academic)
    - **Attendance Vault** – track total/attended classes, safe skips, and exam countdown. Add/edit/delete subjects.
    - **Syllabus Modules** – mark topics as done to monitor progress.
    - **Session Check‑In** – log study sessions; skipping also incurs a ₹50 penalty.

    ---

    #### 🗺️ Locations Unlocked
    - Keep a list of places you've explored – motivates you to step out.

    ---

    #### 🤖 AI Agent
    - Log expenses using natural language (Tamil, English, or Tanglish). The AI now **actually extracts** amount, category, and payment method using regex and keyword matching.

    ---

    #### 📋 Activity Log
    - Chronological list of all actions – transactions, check‑ins, mood logs, etc. Search and export to CSV.

    ---

    #### ⚙️ Settings
    - **Custom Banner** – set a custom image URL for the Home Base.
    - **Dashboard Widgets** – toggle which metrics appear on the Home Base.
    - **Deadlines** – add/remove your own deadlines.
    - **GitHub Sync** – enter your GitHub token and Gist ID to save/load state across devices (now syncs all major states).

    ---

    **Tips:**
    - Use the **Sidebar** to navigate and check your wallet.
    - Enable **GitHub Sync** to keep your data safe and accessible from anywhere.
    - The **overall streak** increments **only once per day** when both physical and academic check‑ins are completed.
    - Sub‑streaks (physical and academic) are tracked separately and reset individually.
    - Weekly history auto‑resets every Monday.
    - Penalties are now allowed even if balance is insufficient (they can go negative).

    Stay disciplined. Stay focused. You are the 8%.
    """)

# ==========================================
# SETTINGS (without theme selector)
# ==========================================
elif st.session_state.current_page == "⚙️ Settings":
    st.title("⚙️ Settings")

    st.subheader("🖼️ Custom Banner Image")
    current_url = st.session_state.get('custom_banner_url', '')
    new_url = st.text_input("Image URL (for Home Base banner)", value=current_url)
    if new_url != current_url:
        if st.button("Update Banner"):
            st.session_state.custom_banner_url = new_url
            log_action(f"Updated banner image to {new_url}")
            st.success("Banner updated!")
            st.rerun()

    st.markdown("---")

    st.subheader("📊 Dashboard Widgets")
    widget_options = ["Wallet", "Subjects", "Modules", "Mood", "Daily Digest"]
    current_widgets = st.session_state.dashboard_widgets
    new_widgets = st.multiselect(
        "Select widgets to show on Home Base",
        options=widget_options,
        default=current_widgets
    )
    if set(new_widgets) != set(current_widgets):
        st.session_state.dashboard_widgets = new_widgets
        log_action(f"Updated dashboard widgets: {new_widgets}")
        st.success("Widgets updated!")
        st.rerun()

    st.markdown("---")

    st.subheader("⏱️ Manage Deadlines")
    deadlines = st.session_state.deadlines
    for i, d in enumerate(deadlines):
        col1, col2, col3 = st.columns([2, 2, 1])
        with col1:
            new_name = st.text_input(f"Name {i+1}", value=d['name'], key=f"dl_name_{i}")
        with col2:
            new_date = st.date_input(f"Date {i+1}", value=datetime.strptime(d['date'], "%Y-%m-%d").date(), key=f"dl_date_{i}")
        with col3:
            if st.button("Delete", key=f"dl_del_{i}"):
                st.session_state.deadlines.pop(i)
                log_action(f"Deleted deadline: {d['name']}")
                st.rerun()
        if new_name != d['name'] or str(new_date) != d['date']:
            st.session_state.deadlines[i]['name'] = new_name
            st.session_state.deadlines[i]['date'] = str(new_date)
            log_action(f"Updated deadline: {new_name}")

    if st.button("Add New Deadline"):
        st.session_state.deadlines.append({"name": "New Deadline", "date": str(date.today() + timedelta(days=30))})
        log_action("Added new deadline")
        st.rerun()

    st.markdown("---")

    st.subheader("🔐 GitHub Sync Credentials")
    st.info("You can set your GitHub token and Gist ID in the sidebar under 'Sync with GitHub'.")
    if st.session_state.get('github_token'):
        st.success("✅ Credentials are set.")
    else:
        st.warning("⚠️ No credentials stored. Enter them in the sidebar.")
    if st.button("Clear Credentials"):
        st.session_state.github_token = ''
        st.session_state.gist_id = ''
        st.success("Credentials cleared.")
        st.rerun()

    st.markdown("---")
    st.caption("All settings are stored locally in your browser session. Use GitHub Sync to persist across devices.")