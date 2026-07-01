import streamlit as st
import pandas as pd
from datetime import datetime

# 1. App Configuration & Responsive Layout
st.set_page_config(page_title="NudgeSave Omni", page_icon="🏦", layout="centered", initial_sidebar_state="expanded")

# --- Custom 60-30-10 Dark FinTech Theme ---
st.markdown("""
<style>
    .stApp { background-color: #0D0D12; color: #FFFFFF; }
    div[data-testid="metric-container"] {
        background-color: #16202C;
        border: 1px solid #1E90FF;
        padding: 15px;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(30, 144, 255, 0.1);
    }
    div[data-testid="stMetricValue"] { color: #00E5FF !important; }
    h1, h2, h3 { color: #F0F2F6 !important; }
</style>
""", unsafe_allow_html=True)

# 2. Robust State Management (Bug-Free Data Handling)
if 'balance' not in st.session_state:
    st.session_state.balance = 5000.0  # Main Wallet
if 'lockbox' not in st.session_state:
    st.session_state.lockbox = 0.0     # Savings
if 'transactions' not in st.session_state:
    st.session_state.transactions = []
# Unified Streaks for Multiple Domains
if 'streaks' not in st.session_state:
    st.session_state.streaks = {
        "Health 🏃": 0,
        "Education 📚": 0,
        "Green/Eco 🌍": 0
    }

# 3. Core Engine Functions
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
        
    # Log it
    time_now = datetime.now().strftime("%Y-%m-%d %H:%M")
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
        st.success(f"Awesome! Your {domain} streak increased.")
    else:
        penalty = 50.0
        st.session_state.streaks[domain] = 0
        if process_transaction("Penalty", penalty, "Behavioral Fine", f"Failed {domain} goal"):
            st.warning(f"Streak broken for {domain}. ₹{penalty} moved to locked savings.")

# 4. Responsive Sidebar (Mobile & Desktop Friendly)
with st.sidebar:
    st.title("⚙️ Control Panel")
    app_mode = st.radio("Navigation", ["🏦 Omni-Wallet", "📋 Transaction Ledger", "📈 Data Analytics"])
    
    st.markdown("---")
    st.subheader("Quick Add Expense")
    with st.form("expense_form", clear_on_submit=True):
        amt = st.number_input("Amount (₹)", min_value=1.0, step=10.0)
        cat = st.selectbox("Category", ["Food", "Transport", "Shopping", "Hostel/Rent", "Other"])
        note = st.text_input("Note")
        if st.form_submit_button("Add Expense"):
            if process_transaction("Expense", amt, cat, note):
                st.success("Expense Logged!")

# 5. Main App Views
if app_mode == "🏦 Omni-Wallet":
    st.title("🏦 NudgeSave Omni")
    st.write("Where your wallet meets your lifestyle discipline.")
    
    # Financial Overview
    col1, col2 = st.columns(2)
    with col1:
        st.metric(label="Available Balance", value=f"₹{st.session_state.balance:.2f}")
    with col2:
        st.metric(label="Locked Savings", value=f"₹{st.session_state.lockbox:.2f}")

    st.markdown("---")
    st.subheader("Daily Lifestyle Check-in")
    st.write("Hold yourself accountable. Missing a goal triggers an automatic ₹50 savings transfer.")
    
    # Render Dynamic Domains
    for domain, streak_count in st.session_state.streaks.items():
        with st.container():
            st.markdown(f"**{domain}** — Current Streak: `{streak_count} Days`")
            c1, c2 = st.columns(2)
            with c1:
                if st.button(f"✅ I succeeded", key=f"win_{domain}", use_container_width=True):
                    daily_checkin(domain, True)
            with c2:
                # Using type="primary" to apply our Electric Cyan accent color via CSS
                if st.button(f"❌ I failed", key=f"fail_{domain}", type="primary", use_container_width=True):
                    daily_checkin(domain, False)
            st.markdown("<br>", unsafe_allow_html=True)

elif app_mode == "📋 Transaction Ledger":
    st.title("📋 Full Ledger")
    if st.session_state.transactions:
        df = pd.DataFrame(st.session_state.transactions)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No transactions logged yet.")

elif app_mode == "📈 Data Analytics":
    st.title("📈 Spending & Behavior Analytics")
    if st.session_state.transactions:
        df = pd.DataFrame(st.session_state.transactions)
        expenses_df = df[df["Type"].isin(["Expense", "Penalty"])]
        
        if not expenses_df.empty:
            st.subheader("Where is your money going?")
            # Data Science breakdown using Pandas
            cat_summary = expenses_df.groupby("Category")["Amount (₹)"].sum().reset_index()
            # We use Streamlit's native charting for a clean, interactive bar chart
            st.bar_chart(cat_summary.set_index("Category"))
            
            # Show a metric for total penalties
            total_penalties = df[df["Type"] == "Penalty"]["Amount (₹)"].sum()
            st.metric(label="Total Money Forced into Savings (Penalties)", value=f"₹{total_penalties:.2f}")
        else:
            st.info("Log some expenses or fail a habit to see your charts!")
    else:
        st.info("No data available yet.")