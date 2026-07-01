import streamlit as st
import pandas as pd
from datetime import datetime
import pytz
import time

# ==========================================
# 1. APP CONFIGURATION
# ==========================================
st.set_page_config(page_title="Cjarvis Omni-Tracker", page_icon="⚡", layout="wide", initial_sidebar_state="expanded")

# ==========================================
# 2. ROBUST STATE MANAGEMENT & NAVIGATION
# ==========================================
PAGES = [
    "🏠 Home Base", 
    "💰 Budget Tracker & Analytics", 
    "📓 Day Tracker (Physical)", 
    "🎓 Subject Tracker (Academic)", 
    "📍 Locations Unlocked",
    "🤖 AI Agent"
]

if 'current_page' not in st.session_state:
    st.session_state.current_page = "🏠 Home Base"
if 'streak' not in st.session_state:
    st.session_state.streak = 10
if 'balance' not in st.session_state:
    st.session_state.balance = 5000.0  
if 'lockbox' not in st.session_state:
    st.session_state.lockbox = 0.0     
if 'transactions' not in st.session_state:
    st.session_state.transactions = []
if 'locations' not in st.session_state:
    st.session_state.locations = ["Kattankulathur Campus", "Potheri Railway Station", "Tech Park", "Hostel Block"]
if 'streaks' not in st.session_state:
    st.session_state.streaks = {"Day Tracker 🏃": 0, "Academic Subject 📚": 0}
if 'last_checkin' not in st.session_state:
    st.session_state.last_checkin = {"Day Tracker 🏃": None, "Academic Subject 📚": None}
if 'weekly_history' not in st.session_state:
    # True = completed, False = missed, None = future
    st.session_state.weekly_history = [True, True, True, True, True, None, None] 
if 'theme' not in st.session_state:
    st.session_state.theme = "Dark (Cjarvis)"

# Time Logic
ist = pytz.timezone('Asia/Kolkata')
current_time = datetime.now(ist)
date_str = current_time.strftime("%B %d, %Y")
time_str = current_time.strftime("%I:%M %p")
day_str = current_time.strftime("%A")

def navigate(page_name):
    """Callback function to change pages from the Home Screen."""
    st.session_state.current_page = page_name

# ==========================================
# 3. CSS ENGINE (Cjarvis Theme + Omni Tracker Elements)
# ==========================================
def apply_theme():
    css = """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
        
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }
        
        /* Hide Streamlit default top padding */
        .block-container { padding-top: 2rem; max-width: 1200px; }
        
        /* Hero Section Styling */
        .hero-title {
            color: #FF5722;
            font-weight: 800;
            font-size: 3.5rem;
            margin-bottom: 0px;
            text-align: center;
        }
        .hero-subtitle {
            color: #E0E0E0;
            font-size: 1.2rem;
            font-weight: 600;
            margin-top: -10px;
            margin-bottom: 30px;
            text-align: center;
        }
        
        /* Custom Feature Cards */
        .cjarvis-card {
            background-color: #1E1E1E;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 10px;
            border-left: 5px solid #FF5722;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3);
            min-height: 180px;
        }
        .card-icon {
            background-color: #2D2D2D;
            color: #FF5722;
            width: 40px;
            height: 40px;
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 20px;
            margin-bottom: 15px;
        }
        .card-title {
            font-size: 1.2rem;
            font-weight: 800;
            color: #FFFFFF;
            margin-bottom: 10px;
        }
        .card-text { font-size: 0.9rem; color: #A0A0A0; }

        /* Omni Tracker Specifics */
        .duo-streak {
            background: #FF5722;
            color: white;
            padding: 8px 24px;
            border-radius: 25px;
            font-weight: 800;
            font-size: 18px;
            display: block;
            width: fit-content;
            margin: 0 auto 20px auto;
            box-shadow: 0 4px 10px rgba(255, 87, 34, 0.4);
            text-align: center;
        }
        .goggins-quote {
            text-align: center; font-size: 14px; font-weight: 700;
            text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 25px;
            color: #00E5FF;
        }

        /* Weekly Calendar Nodes */
        .week-container {
            display: flex; justify-content: center; gap: 12px;
            margin-bottom: 30px; background: rgba(255,255,255,0.05);
            padding: 15px; border-radius: 20px;
        }
        .day-node { display: flex; flex-direction: column; align-items: center; gap: 5px; }
        .circle {
            width: 38px; height: 38px; border-radius: 50%;
            display: flex; align-items: center; justify-content: center;
            font-weight: 800; font-size: 16px;
        }
        .circle.done { background: #FF5722; color: #FFF; box-shadow: 0 0 10px rgba(255,87,34,0.5); }
        .circle.missed { background: #FF4B4B; color: #FFF; }
        .circle.future { background: #2A3B4C; color: #555; }
        .day-label { font-size: 12px; font-weight: 700; color: #888; }
    """
    
    if st.session_state.theme == "Dark (Cjarvis)":
        css += """
        .stApp { background-color: #121212 !important; color: #FFFFFF !important; }
        div[data-testid="metric-container"] {
            background-color: #1E1E1E; border: 1px solid #FF5722; 
            border-radius: 12px; padding: 20px;
        }
        div[data-testid="stMetricValue"] { color: #00E5FF !important; }
        """
    else:
        css += """
        .stApp { background-color: #F8F9FA !important; color: #1E1E24 !important; }
        div[data-testid="metric-container"] {
            background-color: #FFFFFF; border: 1px solid #4B0082; 
            border-radius: 12px; padding: 20px;
        }
        div[data-testid="stMetricValue"] { color: #8A2BE2 !important; }
        .cjarvis-card { background-color: #FFFFFF; border-left: 5px solid #4B0082; color: #1E1E24; }
        .card-title { color: #1E1E24; }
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
            st.error("Transaction Failed: Insufficient funds in main wallet.")
            return False
    elif txn_type == "Income":
        st.session_state.balance += amount
        
    time_now = datetime.now(ist).strftime("%Y-%m-%d %H:%M")
    st.session_state.transactions.insert(0, {
        "Date": time_now, "Type": txn_type, "Category": category, "Amount (₹)": amount, "Note": note
    })
    return True

def show_gif_and_process(domain, success):
    st.session_state.last_checkin[domain] = date_str
    if success:
        st.markdown(
            """
            <div style="display: flex; justify-content: center; margin: 10px 0;">
                <img src="https://media.giphy.com/media/v1.Y2lkPWVjZjA1ZTQ3Z2d0dHdqbHd4MTY3dWQwcWxyaDdyZ2s0ZnJqMm9yZ3hxdWtteDBiOSZlcD12MV9naWZzX3NlYXJjaCZjdD1n/ng88DijbQOzq8nPJmv/giphy.gif" width="200" style="border-radius: 15px; box-shadow: 0 4px 10px rgba(0,255,0,0.3);">
            </div>
            """, unsafe_allow_html=True)
        st.session_state.streaks[domain] += 1
        st.session_state.streak += 1
        st.session_state.weekly_history[5] = True
        st.success(f"What if you can? {domain} streak increased. 🔥")
    else:
        st.markdown(
            """
            <div style="display: flex; justify-content: center; margin: 10px 0;">
                <img src="https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExNjNybTNqcHNtMXV4cjQ5a3VmZmV2aXlvZnV4MGp4eWwybHI0Nmt2YiZlcD12MV9naWZzX3NlYXJjaCZjdD1n/h99SOT2cABIUE/giphy.gif" width="200" style="border-radius: 15px; box-shadow: 0 4px 12px rgba(255, 0, 0, 0.4);">
            </div>
            """, unsafe_allow_html=True)
        penalty = 50.0
        st.session_state.streaks[domain] = 0
        st.session_state.streak = 0
        st.session_state.weekly_history[5] = False
        if process_transaction("Penalty", penalty, "Behavioral Fine", f"Failed {domain} goal"):
            st.error(f"Broke your streak? I'll break YOU. ₹{penalty} penalty applied.")
    
    time.sleep(2.5)  # Allow user to see the GIF
    st.rerun()

# ==========================================
# 5. SIDEBAR NAVIGATION
# ==========================================
with st.sidebar:
    st.markdown("<h2 style='color:#FF5722;'>Cjarvis Controls</h2>", unsafe_allow_html=True)
    
    # Global Finances shown in Sidebar
    st.metric("Wallet Balance", f"₹{st.session_state.balance:,.2f}")
    st.metric("Locked Savings", f"₹{st.session_state.lockbox:,.2f}")
    st.markdown("---")
    
    # Syncing radio button with session state
    st.session_state.current_page = st.radio("Navigation", PAGES, index=PAGES.index(st.session_state.current_page))
    
    st.markdown("---")
    st.session_state.theme = st.radio("Theme", ["Dark (Cjarvis)", "Light (Indigo)"])
    st.caption(f"🕒 {time_str} IST")

# ==========================================
# 6. MAIN APP VIEWS
# ==========================================

# ----------------- HOME BASE -----------------
if st.session_state.current_page == "🏠 Home Base":
    
    # Header Elements
    st.markdown(f"<div class='duo-streak'>🔥 {st.session_state.streak} Day Streak</div>", unsafe_allow_html=True)
    st.markdown("<h1 class='hero-title'>Cjarvis.</h1>", unsafe_allow_html=True)
    st.markdown("<h3 class='hero-subtitle'>Trust The Process. Master your discipline.</h3>", unsafe_allow_html=True)
    
    # The Intense Mascot Alternate Popeye GIF
    st.markdown(
        """
        <div style="display: flex; justify-content: center; margin-bottom: 20px;">
            <img src="https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExZXhxa2FrMHY4aGd0Mjl2aWE2amxpYWF6cm4xcXFyZzRrZmQ2bHRqbyZlcD12MV9naWZzX3NlYXJjaCZjdD1n/rZdexojlQ1WcqXqSWO/giphy.gif" width="180" style="border-radius: 15px; box-shadow: 0 8px 16px rgba(0,0,0,0.3);">
        </div>
        """, unsafe_allow_html=True
    )
    
    # 7-Day Tracker
    st.markdown("<div class='goggins-quote'>Only 8% of learners make it this far. Stay in Monk Mode.</div>", unsafe_allow_html=True)
    days = ["Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"]
    html_nodes = ""
    for i, status in enumerate(st.session_state.weekly_history):
        if status is True:
            html_nodes += f"<div class='day-node'><div class='circle done'>✔</div><div class='day-label'>{days[i]}</div></div>"
        elif status is False:
            html_nodes += f"<div class='day-node'><div class='circle missed'>✖</div><div class='day-label'>{days[i]}</div></div>"
        else:
            html_nodes += f"<div class='day-node'><div class='circle future'></div><div class='day-label'>{days[i]}</div></div>"
    st.markdown(f"<div class='week-container'>{html_nodes}</div>", unsafe_allow_html=True)

    st.markdown("---")
    
    # Interactive Grid
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        <div class="cjarvis-card">
            <div class="card-icon">💰</div><div class="card-title">Budget Tracker</div>
            <div class="card-text">Set strict ceilings, log expenses instantly. Penalties automatically lock into savings.</div>
        </div>""", unsafe_allow_html=True)
        if st.button("Access Finances →", key="nav_budget", use_container_width=True): navigate("💰 Budget Tracker & Analytics"); st.rerun()
        
        st.markdown("""
        <div class="cjarvis-card">
            <div class="card-icon">🎓</div><div class="card-title">Subject Tracker</div>
            <div class="card-text">Your academic syllabus, mapped. Conquer modules systematically.</div>
        </div>""", unsafe_allow_html=True)
        if st.button("Access Academics →", key="nav_subject", use_container_width=True): navigate("🎓 Subject Tracker (Academic)"); st.rerun()

    with col2:
        st.markdown("""
        <div class="cjarvis-card">
            <div class="card-icon">📓</div><div class="card-title">Day Tracker</div>
            <div class="card-text">Gamify your life. Log daily physical goals. Miss a day? Pay the algorithmic penalty.</div>
        </div>""", unsafe_allow_html=True)
        if st.button("Access Daily Protocol →", key="nav_day", use_container_width=True): navigate("📓 Day Tracker (Physical)"); st.rerun()
        
        st.markdown("""
        <div class="cjarvis-card">
            <div class="card-icon">🤖</div><div class="card-title">Agentic AI Logger</div>
            <div class="card-text">Powered by NLP. Log your expenses securely using natural Tanglish/Manglish language.</div>
        </div>""", unsafe_allow_html=True)
        if st.button("Access AI Agent →", key="nav_ai", use_container_width=True): navigate("🤖 AI Agent"); st.rerun()

# ----------------- BUDGET TRACKER & ANALYTICS -----------------
elif st.session_state.current_page == "💰 Budget Tracker & Analytics":
    st.title("💰 Ledger & Analytics")
    
    tab1, tab2 = st.tabs(["📋 Ledger", "📈 Analytics"])
    with tab1:
        st.write("Complete history of your spending and behavioral penalties.")
        if st.session_state.transactions:
            df = pd.DataFrame(st.session_state.transactions)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No transactions logged. Use the AI Agent or trigger a penalty.")
            
    with tab2:
        st.write("Pandas-powered breakdown of your financial habits.")
        if st.session_state.transactions:
            df = pd.DataFrame(st.session_state.transactions)
            expenses_df = df[df["Type"].isin(["Expense", "Penalty"])]
            if not expenses_df.empty:
                cat_summary = expenses_df.groupby("Category")["Amount (₹)"].sum().reset_index()
                st.bar_chart(cat_summary.set_index("Category"))
                
                total_penalties = df[df["Type"] == "Penalty"]["Amount (₹)"].sum()
                st.metric(label="Total Money Forced into Savings (Penalties)", value=f"₹{total_penalties:,.2f}")
            else:
                st.info("Log some expenses to see your charts!")
        else:
            st.info("No data available yet.")

# ----------------- DAY TRACKER -----------------
elif st.session_state.current_page == "📓 Day Tracker (Physical)":
    st.title("📓 Physical Protocol")
    st.write("Missing a physical goal triggers an automatic ₹50 savings transfer.")
    domain = "Day Tracker 🏃"
    
    st.markdown(f"**Current Status** — Sub-Streak: `{st.session_state.streaks[domain]} Days`")
    if st.session_state.last_checkin[domain] == date_str:
        st.info(f"✅ Physical protocol complete for today. Rest up.")
    else:
        c1, c2 = st.columns(2)
        with c1:
            if st.button(f"✅ I dominated today", key="win_day", use_container_width=True):
                show_gif_and_process(domain, True)
        with c2:
            if st.button(f"❌ I made excuses", key="fail_day", type="primary", use_container_width=True):
                show_gif_and_process(domain, False)

# ----------------- SUBJECT TRACKER -----------------
elif st.session_state.current_page == "🎓 Subject Tracker (Academic)":
    st.title("🎓 Academic Protocol")
    st.write("Log your academic sessions. Excuses cost you ₹50.")
    domain = "Academic Subject 📚"
    
    st.markdown(f"**Current Status** — Sub-Streak: `{st.session_state.streaks[domain]} Days`")
    if st.session_state.last_checkin[domain] == date_str:
        st.info(f"✅ Study protocol complete for today.")
    else:
        c1, c2 = st.columns(2)
        with c1:
            if st.button(f"✅ Session Completed", key="win_acad", use_container_width=True):
                show_gif_and_process(domain, True)
        with c2:
            if st.button(f"❌ Skipped Session", key="fail_acad", type="primary", use_container_width=True):
                show_gif_and_process(domain, False)

# ----------------- LOCATIONS UNLOCKED -----------------
elif st.session_state.current_page == "📍 Locations Unlocked":
    st.title("📍 Territories Explored")
    st.write("Get out of your comfort zone. Track the zones you've conquered.")
    
    for loc in st.session_state.locations:
        st.markdown(f"""
        <div style="background-color:#1E1E1E; padding:15px; border-radius:8px; margin-bottom:10px; border-left: 4px solid #FF5722;">
            <strong style="color:white; font-size:18px;">🔓 {loc}</strong>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("---")
    new_loc = st.text_input("Discover a new location?")
    if st.button("Log Discovery"):
        if new_loc:
            st.session_state.locations.insert(0, new_loc)
            st.success(f"Location Unlocked: {new_loc}!")
            time.sleep(1)
            st.rerun()

# ----------------- AI AGENT -----------------
elif st.session_state.current_page == "🤖 AI Agent":
    st.title("🤖 Agentic NLP Logger")
    st.write("Log your expenses securely using natural Tanglish/Manglish language.")
    
    user_input = st.text_input("Tell the AI what you spent:", placeholder="e.g., 'Inniku Potheri la 150 rupees food ku selavu aachu'")
    if st.button("Extract & Log with AI", type="primary"):
        if user_input:
            with st.spinner("NLP Agent parsing multi-lingual input..."):
                time.sleep(1.5)  
                input_lower = user_input.lower()
                extracted_amt, cat = 0, "Other"
                
                for word in input_lower.split():
                    if word.isdigit():
                        extracted_amt = float(word)
                        break
                
                if any(w in input_lower for w in ["food", "saapadu", "mess", "zomato", "biryani"]): cat = "Food"
                elif any(w in input_lower for w in ["cab", "auto", "uber"]): cat = "Transport"
                
                if extracted_amt > 0:
                    process_transaction("Expense", extracted_amt, cat, f"AI Parsed: {user_input}")
                    st.success(f"✅ AI successfully extracted: ₹{extracted_amt} for {cat}.")
                    st.info("Transaction autonomously routed to Pandas ledger.")
                else:
                    st.error("AI could not detect an exact amount. Please try stating a number.")
        else:
            st.warning("Please type a sentence first.")