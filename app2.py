import streamlit as st
import pandas as pd
from datetime import datetime
import pytz

# 1. App Configuration
st.set_page_config(page_title="Suite Omni-Tracker", page_icon="💪", layout="centered", initial_sidebar_state="expanded")

# 2. State Management
if 'streak' not in st.session_state:
    st.session_state.streak = 5  # Pre-loaded for the demo!
if 'balance' not in st.session_state:
    st.session_state.balance = 5000.0
if 'theme' not in st.session_state:
    st.session_state.theme = "Dark (Futuristic)"
if 'bank_synced' not in st.session_state:
    st.session_state.bank_synced = False

# 3. Time & Date Logic (Indian Standard Time)
ist = pytz.timezone('Asia/Kolkata')
current_time = datetime.now(ist)
date_str = current_time.strftime("%B %d, %Y")
day_str = current_time.strftime("%A")
time_str = current_time.strftime("%I:%M %p")

# 4. Theme & Font CSS Engine
def apply_theme():
    """Injects Google Fonts (Inter) and handles the 60-30-10 color rules."""
    
    # Base Google Font Import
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
        # 60% Black, 30% Dodger Blue, 10% Electric Accent
        css += """
        .stApp { background-color: #0A0A0A; color: #FFFFFF; }
        div[data-testid="metric-container"], .card {
            background-color: #0D1B2A; /* Deep Blueish Black */
            border: 1px solid #1E90FF; /* Dodger Blue */
            border-radius: 15px;
            padding: 20px;
        }
        div[data-testid="stMetricValue"], .champ-text { color: #00E5FF !important; } /* Electric Cyan */
        p, label { color: #A0AAB5 !important; }
        """
    else:
        # 60% White, 30% Indigo, 10% Violet
        css += """
        .stApp { background-color: #F8F9FA; color: #1E1E24; }
        div[data-testid="metric-container"], .card {
            background-color: #FFFFFF;
            border: 1px solid #4B0082; /* Indigo */
            border-radius: 15px;
            padding: 20px;
            box-shadow: 0 4px 12px rgba(75, 0, 130, 0.05);
        }
        div[data-testid="stMetricValue"], .champ-text { color: #8A2BE2 !important; } /* Violet */
        h1, h2, h3 { color: #4B0082 !important; }
        p, label { color: #4A4A4A !important; }
        """
        
    css += "</style>"
    st.markdown(css, unsafe_allow_html=True)

# Apply the styles
apply_theme()

# 5. Sidebar (PC Side Widget / Mobile Hamburger)
with st.sidebar:
    st.title("⚙️ Suite Settings")
    st.session_state.theme = st.radio("Select App Theme", ["Dark (Futuristic)", "Indigo & White"])
    
    st.markdown("---")
    st.subheader("🔗 Integrations")
    if not st.session_state.bank_synced:
        if st.button("🏦 Sync Bank Account (Mock)"):
            st.session_state.bank_synced = True
            st.session_state.balance += 12500.0  # Simulate pulling in real funds
            st.success("HDFC Bank Synced! +₹12,500 found.")
    else:
        st.success("🏦 Bank Synced (Live)")
        
    st.markdown("---")
    st.caption(f"📍 Location Data Active\n🕒 {time_str}")

# 6. Main Center Domain (Mobile & PC)
# The Top-Middle Streak Widget
st.markdown(f"<div class='duo-streak'>🔥 {st.session_state.streak} Day Streak</div>", unsafe_allow_html=True)

# The Greeting & Date
st.markdown(f"<h2 class='champ-text' style='text-align: center;'>Hi there champ.</h2>", unsafe_allow_html=True)
st.markdown(f"<p style='text-align: center; font-weight: 500;'>{day_str}, {date_str} | {time_str}</p>", unsafe_allow_html=True)

# Popeye AI Motion Image (GIF Placeholder)
# Replace this URL with your preferred Popeye GIF from Giphy/Tenor
st.markdown(
    """
    <div style="display: flex; justify-content: center; margin-bottom: 20px;">
        <img src="https://media.giphy.com/media/xT5LMO3LOn4BPHltf2/giphy.gif" width="200" style="border-radius: 15px; box-shadow: 0 8px 16px rgba(0,0,0,0.2);">
    </div>
    """, 
    unsafe_allow_html=True
)

st.markdown("---")

# 7. Core Functional Area
col1, col2 = st.columns(2)
with col1:
    st.metric(label="Total Wealth", value=f"₹{st.session_state.balance:,.2f}")
with col2:
    st.metric(label="Action Required", value="2 Unread SMS Bills")

st.markdown("### 📊 Today's Protocol")
st.info("Your Python data-science backend has analyzed your spending. You are 12% under budget for the week. Maintain the streak.")

c1, c2 = st.columns(2)
with c1:
    if st.button("✅ Hit My Goals", use_container_width=True):
        st.session_state.streak += 1
        st.rerun()
with c2:
    if st.button("❌ Failed (Penalty)", use_container_width=True):
        st.session_state.streak = 0
        st.session_state.balance -= 50
        st.rerun()