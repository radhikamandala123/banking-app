import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="NovaBank - Super App", layout="wide")

# --- DATABASE ---
conn = sqlite3.connect('banking.db', check_same_thread=False)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS customers (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, phone TEXT, email TEXT)''')
c.execute('''CREATE TABLE IF NOT EXISTS accounts (acc_no INTEGER PRIMARY KEY AUTOINCREMENT, cust_id INTEGER, type TEXT, balance REAL, pin TEXT)''')
c.execute('''CREATE TABLE IF NOT EXISTS transactions (id INTEGER PRIMARY KEY AUTOINCREMENT, acc_no INTEGER, type TEXT, amount REAL, details TEXT)''')
conn.commit()

# --- COLOURFUL STYLE ---
st.markdown("""
<style>
section[data-testid="stSidebar"] {background: linear-gradient(180deg, #0F2043, #1E88E5, #6A1B9A) !important;}
section[data-testid="stSidebar"] * {color: white !important;}
div[data-testid="stMetric"] {background: linear-gradient(135deg, #E3F2FD, #FFFFFF); padding: 18px; border-radius: 15px; border-left: 6px solid #1E88E5; box-shadow: 0 4px 10px rgba(0,0,0,0.08);}
.stButton>button {background: linear-gradient(90deg, #FF6B00, #1E88E5); color: white; border-radius: 12px; width: 100%; font-weight: bold; border: none; padding: 10px;}
h1 {color: #0F2043 !important; font-size: 32px !important;}
h3 {color: #1E88E5 !important;}
</style>
""", unsafe_allow_html=True)

# --- PASSWORD IN SESSION ---
if "admin_pwd" not in st.session_state:
    st.session_state.admin_pwd = "admin123"
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# --- LOGIN PAGE ---
if not st.session_state.logged_in:
    st.markdown("<h1 style='text-align:center;'>🏦 NovaBank</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:grey;'>India's Most Colourful & Secure Bank</p>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1,2,1])
    with c2:
        st.markdown("### 🔐 Admin Login")
        user = st.text_input("Username")
        pwd = st.text_input("Password", type="password")
        if st.button("🚀 Login"):
            if user == "admin" and pwd == st.session_state.admin_pwd:
                st.session_state.logged_in = True
                st.success("Welcome Admin!")
                st.rerun()
            else:
                st.error("Wrong Username / Password!")
        st.info("First Login: admin / admin123")
    st.stop()

# --- SIDEBAR ---
st.sidebar.markdown("### 👤 Admin User")
st.sidebar.markdown("**🏦 NovaBank | Admin**")
st.sidebar.markdown("📍 Huzurabad, Telangana")
st.sidebar.markdown("---")
st.sidebar.markdown("**MAIN MENU**")
menu = st.sidebar.radio("", ["🏠 Dashboard", "👥 Customers", "💳 Accounts", "📜 Mini Statement", "💰 Deposit / Withdraw", "🔄 Transfer", "🔑 Change Password"])
st.sidebar.markdown("---")
if st.sidebar.button("🚪 Logout"):
    st.session_state.logged_in = False
    st.rerun()
st.sidebar.markdown("### 🏆 Staff Panel")
st.sidebar.success("✅ System Online")
st.sidebar.markdown("Version 4.0 | Super NovaBank")

# --- LOW BALANCE CHECK FUNCTION ---
def low_balance_alert():
    low = c.execute("SELECT acc_no, balance FROM accounts WHERE balance < 500").fetchall()
    if low:
        for acc, bal in low:
            st.error(f"🚨 LOW BALANCE ALARM! Account No: {acc} - Balance Only ₹{bal:.0f} - Minimum ₹500 Maintain Cheyali!")
    return low

# --- DASHBOARD ---
if "Dashboard" in menu:
    st.title("Good Morning, Admin 👋")
    st.write("Welcome to Super NovaBank - Colourful Dashboard!")
    low_balance_alert()
    total_cust = c.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    total_bal = c.execute("SELECT COALESCE(SUM(balance),0) FROM accounts").fetchone()[0]
    total_txn = c.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
    total_acc = c.execute("SELECT COUNT(*) FROM accounts").fetchone()[0]
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("👥 Customers", total_cust, "+12 this week")
    col2.metric("💰 Total Balance", f"₹{total_bal:,.0f}")
    col3.metric("📜 Transactions", total_txn)
    col4.metric("💳 Accounts", total_acc)
    # Low Balance Box
    low = c.execute("SELECT COUNT(*) FROM accounts WHERE balance < 500").fetchone()[0]
    if low > 0:
        st.warning(f"⚠️ {low} Accounts are in LOW BALANCE (< ₹500)! Check Accounts!")
    st.markdown("### 📊 Bank Analytics - Live Charts")
    ch1, ch2 = st.columns(2)
    df_acc = pd.read_sql("SELECT type, COUNT(*) as count FROM accounts GROUP BY type", conn)
    if not df_acc.empty:
        fig1 = px.pie(df_acc, values='count', names='type', title='Accounts by Type', hole=0.4, color_discrete_sequence=px.colors.qualitative.Vivid)
        ch1.plotly_chart(fig1, use_container_width=True)
    else:
        ch1.info("Open Accounts to see Pie Chart!")
    df_txn = pd.read_sql("SELECT type, COUNT(*) as count FROM transactions GROUP BY type", conn)
    if not df_txn.empty:
        fig2 = px.bar(df_txn, x='type', y='count', title='Transactions by Type', color='type', color_discrete_sequence=px.colors.qualitative.Bold)
        ch2.plotly_chart(fig2, use_container_width=True)
    else:
        ch2.info("Do Deposit to see Bar Chart!")
    st.markdown("### 🕑 Recent Transactions")
    df = pd.read_sql("SELECT * FROM transactions ORDER BY id DESC LIMIT 5", conn)
    if df.empty:
        st.info("No transactions yet!")
    else:
        st.dataframe(df, use_container_width=True)

# --- CUSTOMERS + SEARCH ---
elif "Customers" in menu:
    st.title("👥 Customers")
    search = st.text_input("🔍 Search Customer by Name")
    with st.form("add_cust"):
        name = st.text_input("Full Name")
        phone = st.text_input("Phone")
        email = st.text_input("Email")
        if st.form_submit_button("➕ Add Customer"):
            c.execute("INSERT INTO customers (name,phone,email) VALUES (?,?,?)", (name, phone, email))
            conn.commit()
            st.success(f"Customer {name} Added!")
    if search:
        df = pd.read_sql(f"SELECT * FROM customers WHERE name LIKE '%{search}%'", conn)
    else:
        df = pd.read_sql("SELECT * FROM customers", conn)
    st.dataframe(df, use_container_width=True)

# --- ACCOUNTS + LOW BALANCE HIGHLIGHT ---
elif "Accounts" in menu:
    st.title("💳 Open Account")
    low_balance_alert()
    custs = c.execute("SELECT id, name FROM customers").fetchall()
    if not custs:
        st.warning("First Add a Customer!")
    else:
        cust_map = {f"{n} (ID: {i})": i for i, n in custs}
        sel = st.selectbox("Select Customer", list(cust_map.keys()))
        acc_type = st.selectbox("Account Type", ["Savings", "Current"])
        pin = st.text_input("Set 4-Digit PIN", type="password")
        bal = st.number_input("Opening Balance (Min ₹500)", min_value=0.0)
        if st.button("Open Account"):
            if bal < 500:
                st.error("❌ Minimum Opening Balance ₹500 Kavali!")
            else:
                c.execute("INSERT INTO accounts (cust_id,type,balance,pin) VALUES (?,?,?,?)", (cust_map[sel], acc_type, bal, pin))
                conn.commit()
                st.success("Account Opened Successfully!")
                st.balloons()
    st.markdown("### All Accounts - Red = Low Balance!")
    st.dataframe(pd.read_sql("SELECT * FROM accounts", conn), use_container_width=True)

# --- MINI STATEMENT ---
elif "Mini Statement" in menu:
    st.title("📜 Mini Statement")
    st.write("Last 5 Transactions of Any Account")
    acc = st.number_input("Enter Account Number", min_value=1, step=1)
    if st.button("Get Mini Statement"):
        row = c.execute("SELECT * FROM accounts WHERE acc_no=?", (acc,)).fetchone()
        if not row:
            st.error("Account Not Found!")
        else:
            st.success(f"Account {acc} - Current Balance: ₹{row[3]:,.0f}")
            if row[3] < 500:
                st.error("🚨 LOW BALANCE! Please Deposit Soon! Minimum ₹500 Maintain Cheyali!")
            df = pd.read_sql(f"SELECT * FROM transactions WHERE acc_no={acc} ORDER BY id DESC LIMIT 5", conn)
            if df.empty:
                st.info("No Transactions Yet for this Account!")
            else:
                st.dataframe(df, use_container_width=True)

# --- DEPOSIT / WITHDRAW ---
elif "Deposit" in menu:
    st.title("💰 Deposit / Withdraw")
    acc = st.number_input("Account Number", min_value=1, step=1)
    amt = st.number_input("Amount", min_value=1.0)
    action = st.radio("Action", ["Deposit", "Withdraw"])
    if st.button("Submit"):
        row = c.execute("SELECT balance FROM accounts WHERE acc_no=?", (acc,)).fetchone()
        if not row:
            st.error("Account Not Found!")
        elif action == "Withdraw" and amt > row[0]:
            st.error("Insufficient Balance!")
        elif action == "Withdraw" and (row[0]-amt) < 500:
            st.error("❌ Withdraw Cheste Balance ₹500 kanna takkuva avuthundi! Low Balance Not Allowed!")
        else:
            new_bal = row[0] + amt if action == "Deposit" else row[0] - amt
            c.execute("UPDATE accounts SET balance=? WHERE acc_no=?", (new_bal, acc))
            c.execute("INSERT INTO transactions (acc_no,type,amount,details) VALUES (?,?,?,?)", (acc, action, amt, "Cash"))
            conn.commit()
            st.success(f"{action} Done! New Balance: ₹{new_bal}")
            if new_bal < 500:
                st.error("🚨 LOW BALANCE ALARM!")

# --- TRANSFER ---
elif "Transfer" in menu:
    st.title("🔄 Transfer Money")
    from_acc = st.number_input("From Account", min_value=1, step=1)
    to_acc = st.number_input("To Account", min_value=1, step=1)
    amt = st.number_input("Amount", min_value=1.0)
    if st.button("Transfer Now"):
        r1 = c.execute("SELECT balance FROM accounts WHERE acc_no=?", (from_acc,)).fetchone()
        r2 = c.execute("SELECT balance FROM accounts WHERE acc_no=?", (to_acc,)).fetchone()
        if not r1 or not r2:
            st.error("Account Not Found!")
        elif amt > r1[0]:
            st.error("Insufficient Balance!")
        elif (r1[0]-amt) < 500:
            st.error("❌ Transfer Cheste Balance ₹500 kanna takkuva avuthundi!")
        else:
            c.execute("UPDATE accounts SET balance=? WHERE acc_no=?", (r1[0]-amt, from_acc))
            c.execute("UPDATE accounts SET balance=? WHERE acc_no=?", (r2[0]+amt, to_acc))
            c.execute("INSERT INTO transactions (acc_no,type,amount,details) VALUES (?,?,?,?)", (from_acc, "Transfer Out", amt, f"To {to_acc}"))
            conn.commit()
            st.success("Transfer Successful!")

# --- CHANGE PASSWORD ---
elif "Change Password" in menu:
    st.title("🔑 Change Admin Password")
    old = st.text_input("Old Password", type="password")
    new = st.text_input("New Password", type="password")
    confirm = st.text_input("Confirm New Password", type="password")
    if st.button("Change Password"):
        if old != st.session_state.admin_pwd:
            st.error("Old Password Wrong!")
        elif new != confirm:
            st.error("New Passwords Match Kavatledu!")
        elif len(new) < 4:
            st.error("Password Minimum 4 Characters Undali!")
        else:
            st.session_state.admin_pwd = new
            st.success("Password Changed Successfully! Next Login ki Kotha Password Vadandi!")
            st.balloons()
