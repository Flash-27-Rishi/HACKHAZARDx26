import streamlit as st
import pandas as pd
from datetime import datetime
import pytz
import time

# 1. App Configuration & Responsive Layout
st.set_page_config(page_title="Suite Omni-Tracker", page_icon="💪", layout="centered", initial_sidebar_state="expanded")

# 2. Robust State Management (Bug-Free Initialization)
if 'streak' not in st.session_state:
    st.session_state.streak = 5  # Pre-loaded streak for the demo
if 'balance' not in st.session_state:
    st.session_state.balance = 5000.0  # Main Wallet
if 'lockbox' not in st.session_state:
    st.session_state.lockbox = 0.0     # Savings
if 'transactions' not in st.session_state:
    st.session_state.transactions = []
if 'theme' not in st.session_state:
    st.session_state.theme = "Dark (Futuristic)"
if 'bank_synced' not in st.session_state:
    st.session_state.bank_synced = False
if 'streaks' not in st.session_state:
    st.session_state.streaks = {
        "Health & Fitness 🏃": 0,
        "Academic Study 📚": 0
    }

# 3. Time & Date Logic (Indian Standard Time)
ist = pytz.timezone('Asia/Kolkata')
current_time = datetime.now(ist)
date_str = current_time.strftime("%B %d, %Y")
day_str = current_time.strftime("%A")
time_str = current_time.strftime("%I:%M %p")

# 4. Theme & Font CSS Engine
def apply_theme():
    """Injects Google Fonts (Inter) and handles the 60-30-10 color rules."""
    css = """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;700;800&display=swap');
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }
        h1, h2, h3 { font-weight: 800 !important; }
        
        /* The Duolingo-style Top Middle Streak Pill */
        .duo-streak {
            position: relative;
            margin: 0 auto 20px auto;
            width: fit-content;
            background: #FF9600; /* Duolingo Fire Orange */
            color: white;
            padding: 8px 24px;
            border-radius: 25px;
            font-weight: 800;
            font-size: 18px;
            box-shadow: 0 4px 10px rgba(255, 150, 0, 0.3);
            text-align: center;
        }
    """
    
    if st.session_state.theme == "Dark (Futuristic)":
        css += """
        .stApp { background-color: #0A0A0A; color: #FFFFFF; }
        div[data-testid="metric-container"], .card {
            background-color: #0D1B2A; 
            border: 1px solid #1E90FF; 
            border-radius: 15px;
            padding: 20px;
        }
        div[data-testid="stMetricValue"], .champ-text { color: #00E5FF !important; } 
        p, label { color: #A0AAB5 !important; }
        """
    else:
        css += """
        .stApp { background-color: #F8F9FA; color: #1E1E24; }
        div[data-testid="metric-container"], .card {
            background-color: #FFFFFF;
            border: 1px solid #4B0082; 
            border-radius: 15px;
            padding: 20px;
            box-shadow: 0 4px 12px rgba(75, 0, 130, 0.05);
        }
        div[data-testid="stMetricValue"], .champ-text { color: #8A2BE2 !important; } 
        h1, h2, h3 { color: #4B0082 !important; }
        p, label { color: #4A4A4A !important; }
        """
    css += "</style>"
    st.markdown(css, unsafe_allow_html=True)

apply_theme()

# 5. Core Engine Functions
def process_transaction(txn_type, amount, category, note):
    """The central nervous system for money movement."""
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
        "Date": time_now,
        "Type": txn_type,
        "Category": category,
        "Amount (₹)": amount,
        "Note": note
    })
    return True

def daily_checkin(domain, success):
    """Handles the behavioral psychology and micro-penalties."""
    if success:
        st.session_state.streaks[domain] += 1
        st.session_state.streak += 1
        st.success(f"Awesome! Your {domain} streak increased. 🔥")
    else:
        penalty = 50.0
        st.session_state.streaks[domain] = 0
        st.session_state.streak = 0
        if process_transaction("Penalty", penalty, "Behavioral Fine", f"Failed {domain} goal"):
            st.warning(f"Streak broken. ₹{penalty} moved to locked savings.")

# 6. Sidebar (PC Side Widget / Mobile Hamburger)
with st.sidebar:
    st.title("⚙️ Suite Controls")
    app_mode = st.radio("Navigation", ["🏦 Omni-Wallet", "📋 Ledger", "📈 Analytics", "🤖 AI Agent"])
    
    st.markdown("---")
    st.session_state.theme = st.radio("App Theme", ["Dark (Futuristic)", "Indigo & White"])
    
    st.markdown("---")
    st.subheader("🔗 Integrations")
    if not st.session_state.bank_synced:
        if st.button("🏦 Sync Bank Account (Mock)"):
            st.session_state.bank_synced = True
            st.session_state.balance += 12500.0
            st.rerun()
    else:
        st.success("🏦 HDFC Bank Synced (Live)")
        
    st.markdown("---")
    st.caption(f"📍 Location Data Active\n🕒 {time_str} IST")

# ==========================================
# 7. MAIN APP VIEWS
# ==========================================

if app_mode == "🏦 Omni-Wallet":
    # Top-Middle Streak Widget & Header
    st.markdown(f"<div class='duo-streak'>🔥 {st.session_state.streak} Day Streak</div>", unsafe_allow_html=True)
    st.markdown(f"<h2 class='champ-text' style='text-align: center;'>Hi there champ.</h2>", unsafe_allow_html=True)
    st.markdown(f"<p style='text-align: center; font-weight: 500;'>{day_str}, {date_str} | {time_str}</p>", unsafe_allow_html=True)

    # Popeye User Mascot (Using the exact GIF URL provided)
    st.markdown(
        """
        <div style="display: flex; justify-content: center; margin-bottom: 20px;">
            <img src="https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExNXRpd24yZm05bzJxNWV2cWw0OXVpd3BxeWwxYnlwNmtzbTRpeG81MiZlcD12MV9naWZzX3NlYXJjaCZjdD1n/AZbs1xcOIOHok/giphy.gif" width="180" style="border-radius: 15px; box-shadow: 0 8px 16px rgba(0,0,0,0.3);">
        </div>
        """, 
        unsafe_allow_html=True
    )

    st.markdown("---")
    
    # Financial Overview
    col1, col2 = st.columns(2)
    with col1:
        st.metric(label="Available Balance", value=f"₹{st.session_state.balance:,.2f}")
    with col2:
        st.metric(label="Locked Savings", value=f"₹{st.session_state.lockbox:,.2f}")

    st.markdown("---")
    st.subheader("Daily Lifestyle Check-in")
    st.write("Hold yourself accountable. Missing a goal triggers an automatic ₹50 savings transfer.")
    
    for domain, streak_count in st.session_state.streaks.items():
        with st.container():
            st.markdown(f"**{domain}** — Sub-Streak: `{streak_count} Days`")
            c1, c2 = st.columns(2)
            with c1:
                if st.button(f"✅ I succeeded", key=f"win_{domain}", use_container_width=True):
                    daily_checkin(domain, True)
                    time.sleep(1)
                    st.rerun()
            with c2:
                if st.button(f"❌ I failed", key=f"fail_{domain}", type="primary", use_container_width=True):
                    daily_checkin(domain, False)
                    time.sleep(1)
                    st.rerun()
            st.markdown("<br>", unsafe_allow_html=True)

elif app_mode == "📋 Ledger":
    st.title("📋 Transaction Ledger")
    st.write("Complete history of your spending and behavioral penalties.")
    if st.session_state.transactions:
        df = pd.DataFrame(st.session_state.transactions)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No transactions logged yet.")

elif app_mode == "📈 Analytics":
    st.title("📈 Data Science Analytics")
    st.write("Python & Pandas powered breakdown of your financial habits.")
    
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

elif app_mode == "🤖 AI Agent":
    st.title("🤖 Agentic NLP Logger")
    st.write("Powered by simulated Agentic AI. Log your expenses using natural multi-lingual language.")
    
    user_input = st.text_input("Tell the AI what you spent:", placeholder="e.g., 'Inniku Potheri la 150 rupees food ku selavu aachu'")
    
    if st.button("Extract & Log with AI", type="primary"):
        if user_input:
            with st.spinner("NLP Agent parsing multi-lingual input..."):
                time.sleep(1.5)  # Simulate Agentic Processing
                
                input_lower = user_input.lower()
                extracted_amt = 0
                cat = "Other"
                
                # Mock NLP Extraction
                words = input_lower.split()
                for word in words:
                    if word.isdigit():
                        extracted_amt = float(word)
                        break
                
                if "food" in input_lower or "saapadu" in input_lower or "mess" in input_lower or "zomato" in input_lower: 
                    cat = "Food"
                elif "cab" in input_lower or "auto" in input_lower or "uber" in input_lower: 
                    cat = "Transport"
                
                if extracted_amt > 0:
                    process_transaction("Expense", extracted_amt, cat, f"AI Parsed: {user_input}")
                    st.success(f"✅ AI successfully extracted: ₹{extracted_amt} for {cat}.")
                    st.info("Transaction autonomously routed to Pandas ledger.")
                else:
                    st.error("AI could not detect an exact amount. Please try stating a number.")
        else:
            st.warning("Please type a sentence first.")