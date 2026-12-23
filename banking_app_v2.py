import streamlit as st
import pandas as pd
import random
from datetime import datetime, timedelta

st.set_page_config(page_title="NovaBank - Complete Banking System", layout="wide")

# --- COLOUR THEME ---
st.markdown("""
<style>
.stApp { background: linear-gradient(180deg, #FFF5F7 0%, #E0F2FE 100%); }
h1 { color: #DB2777 !important; }
h2, h3 { color: #1D4ED8 !important; }
.stButton>button { background: linear-gradient(90deg, #EC4899, #8B5CF6); color: white; border-radius: 20px; border: none; font-weight: bold; padding: 10px 20px; }
.stMetric { background: white; padding: 15px; border-radius: 15px; box-shadow: 0 4px 10px rgba(0,0,0,0.1); }
div[data-testid="stSidebar"] { background: linear-gradient(180deg, #FCE7F3 0%, #DDD6FE 100%); }
</style>
""", unsafe_allow_html=True)

# ---------------- LOGIN ----------------
if "logged" not in st.session_state:
    st.session_state.logged = False

if not st.session_state.logged:
    st.image("https://images.unsplash.com/photo-1501167786227-4cba60f6d58f?w=1000", use_container_width=True)
    st.title("🏦 NovaBank - Login")
    st.write("Welcome to NovaBank - Complete Banking System | Developed by Radhika Mandala")
    u = st.text_input("Username")
    p = st.text_input("Password", type="password")
    st.info("Demo Login: admin / admin123")
    if st.button("Login", use_container_width=True):
        if u == "admin" and p == "admin123":
            st.session_state.logged = True
            st.balloons()
            st.rerun()
        else:
            st.error("Wrong Username or Password!")
    st.stop()

# ---------------- DATA INIT ----------------
if "customers" not in st.session_state:
    st.session_state.customers = pd.DataFrame([
        ["C001", "Radhika Mandala", "9398123456", "Savings", 5000, "Huzurabad"],
        ["C002", "Anitha", "9849123456", "Current", 15000, "Warangal"],
        ["C003", "Suresh", "9700123456", "Savings", 8000, "Karimnagar"],
        ["C004", "Priya", "9000123456", "Current", 25000, "Hyderabad"],
        ["C005", "Ramesh", "9908123456", "Savings", 12000, "Huzurabad"],
    ], columns=["ID", "Name", "Phone", "Type", "Balance", "Branch"])

if "transactions" not in st.session_state:
    st.session_state.transactions = pd.DataFrame([
        ["2026-12-20", "Radhika Mandala", "Deposit", 5000, "Opening Balance"],
        ["2026-12-21", "Anitha", "Deposit", 15000, "Opening Balance"],
        ["2026-12-22", "Suresh", "Withdraw", 2000, "ATM Withdraw"],
    ], columns=["Date", "Name", "Type", "Amount", "Note"])

if "atm" not in st.session_state:
    st.session_state.atm = pd.DataFrame(columns=["Name", "Card Type", "Card Number", "Expiry", "CVV", "Status"])
if "loans" not in st.session_state:
    st.session_state.loans = pd.DataFrame(columns=["Name", "Loan Type", "Amount", "Interest", "Tenure", "EMI", "Status"])
if "fd" not in st.session_state:
    st.session_state.fd = pd.DataFrame(columns=["Name", "Deposit Type", "Amount", "Months", "Interest Rate", "Maturity Amount", "Status"])
if "cheque" not in st.session_state:
    st.session_state.cheque = pd.DataFrame(columns=["Name", "Account No", "Leaves", "Status", "Date"])
if "upi" not in st.session_state:
    st.session_state.upi = pd.DataFrame(columns=["Name", "UPI ID", "Mobile", "Status"])

def add_txn(name, typ, amt, note):
    new = pd.DataFrame([[datetime.now().strftime("%Y-%m-%d %H:%M"), name, typ, amt, note]], columns=st.session_state.transactions.columns)
    st.session_state.transactions = pd.concat([st.session_state.transactions, new], ignore_index=True)

def update_balance(name, amt):
    idx = st.session_state.customers[st.session_state.customers["Name"] == name].index
    if len(idx) > 0:
        st.session_state.customers.loc[idx[0], "Balance"] += amt

# ---------------- SIDEBAR ----------------
st.sidebar.title("🏦 NovaBank")
st.sidebar.write("Developed by Radhika Mandala")
menu = st.sidebar.selectbox("Menu", [
    "📊 Dashboard",
    "👥 Customers",
    "🏦 Accounts",
    "💸 Deposit / Withdraw",
    "🔄 Transfer",
    "🧾 Mini Statement",
    "💳 ATM / Debit Card",
    "💰 Loans",
    "🏦 FD / RD",
    "📒 Cheque Book",
    "📱 UPI / Net Banking"
])
if st.sidebar.button("Logout"):
    st.session_state.logged = False
    st.rerun()

names = st.session_state.customers["Name"].tolist() if len(st.session_state.customers) > 0 else ["No Customer"]

# ---------------- DASHBOARD ----------------
if menu == "📊 Dashboard":
    st.title("📊 Dashboard - NovaBank")
    st.image("https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=1000", use_container_width=True)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Customers", len(st.session_state.customers))
    c2.metric("Total Balance", f"₹{int(st.session_state.customers['Balance'].sum()) if len(st.session_state.customers)>0 else 0}")
    c3.metric("ATM Cards Issued", len(st.session_state.atm))
    c4.metric("Active Loans", len(st.session_state.loans))
    c5, c6, c7 = st.columns(3)
    c5.metric("FD / RD", len(st.session_state.fd))
    c6.metric("Cheque Books", len(st.session_state.cheque))
    c7.metric("UPI Users", len(st.session_state.upi))
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Accounts by Type")
        if len(st.session_state.customers) > 0:
            st.bar_chart(st.session_state.customers["Type"].value_counts())
    with col2:
        st.subheader("Balance by Customer")
        if len(st.session_state.customers) > 0:
            st.bar_chart(st.session_state.customers.set_index("Name")["Balance"])
    st.subheader("All Customers")
    st.dataframe(st.session_state.customers, use_container_width=True)

# ---------------- CUSTOMERS ----------------
elif menu == "👥 Customers":
    st.title("👥 Customers")
    st.image("https://images.unsplash.com/photo-1521791136064-7986c2920216?w=1000", use_container_width=True)
    st.dataframe(st.session_state.customers, use_container_width=True)
    st.subheader("➕ Add New Customer / Open Account")
    with st.form("add_cust"):
        name = st.text_input("Full Name")
        phone = st.text_input("Phone Number")
        branch = st.text_input("Branch", value="Huzurabad")
        typ = st.selectbox("Account Type", ["Savings", "Current", "FD"])
        bal = st.number_input("Opening Balance", min_value=0, value=1000)
        if st.form_submit_button("Open Account"):
            if name:
                new_id = f"C{len(st.session_state.customers)+1:03d}"
                new = pd.DataFrame([[new_id, name, phone, typ, bal, branch]], columns=st.session_state.customers.columns)
                st.session_state.customers = pd.concat([st.session_state.customers, new], ignore_index=True)
                add_txn(name, "Deposit", bal, "Account Opening")
                st.success(f"Account Opened! ID: {new_id} | Name: {name}")
                st.balloons()
            else:
                st.error("Please Enter Name!")

# ---------------- ACCOUNTS ----------------
elif menu == "🏦 Accounts":
    st.title("🏦 All Accounts")
    st.image("https://images.unsplash.com/photo-1601599963565-b7f49debdc0c?w=1000", use_container_width=True)
    st.dataframe(st.session_state.customers, use_container_width=True)
    if len(st.session_state.customers) > 0:
        sel = st.selectbox("Select Customer to View", names)
        row = st.session_state.customers[st.session_state.customers["Name"] == sel].iloc[0]
        st.write(f"**ID:** {row['ID']} | **Name:** {row['Name']} | **Type:** {row['Type']} | **Balance:** ₹{row['Balance']} | **Branch:** {row['Branch']}")

# ---------------- DEPOSIT / WITHDRAW ----------------
elif menu == "💸 Deposit / Withdraw":
    st.title("💸 Deposit / Withdraw")
    st.image("https://images.unsplash.com/photo-1554672408-730436b60dde?w=1000", use_container_width=True)
    with st.form("dw_form"):
        name = st.selectbox("Select Customer", names)
        typ = st.selectbox("Transaction Type", ["Deposit", "Withdraw"])
        amt = st.number_input("Amount", min_value=1, value=1000)
        note = st.text_input("Note / Remark")
        if st.form_submit_button("Submit"):
            if typ == "Deposit":
                update_balance(name, amt)
                add_txn(name, "Deposit", amt, note)
                st.success(f"₹{amt} Deposited to {name}")
                st.balloons()
            else:
                bal = st.session_state.customers[st.session_state.customers["Name"] == name].iloc[0]["Balance"]
                if amt > bal:
                    st.error("Insufficient Balance!")
                else:
                    update_balance(name, -amt)
                    add_txn(name, "Withdraw", amt, note)
                    st.success(f"₹{amt} Withdrawn from {name}")
                    st.balloons()

# ---------------- TRANSFER ----------------
elif menu == "🔄 Transfer":
    st.title("🔄 Money Transfer")
    st.image("https://images.unsplash.com/photo-1553729459-efe14ef6055d?w=1000", use_container_width=True)
    with st.form("tr_form"):
        sender = st.selectbox("From", names)
        receiver = st.selectbox("To", names)
        amt = st.number_input("Amount", min_value=1, value=500)
        if st.form_submit_button("Transfer"):
            if sender == receiver:
                st.error("Sender and Receiver cannot be same!")
            else:
                bal = st.session_state.customers[st.session_state.customers["Name"] == sender].iloc[0]["Balance"]
                if amt > bal:
                    st.error("Insufficient Balance in Sender Account!")
                else:
                    update_balance(sender, -amt)
                    update_balance(receiver, amt)
                    add_txn(sender, "Transfer Out", amt, f"To {receiver}")
                    add_txn(receiver, "Transfer In", amt, f"From {sender}")
                    st.success(f"₹{amt} Transferred {sender} -> {receiver}")
                    st.balloons()

# ---------------- MINI STATEMENT ----------------
elif menu == "🧾 Mini Statement":
    st.title("🧾 Mini Statement")
    st.image("https://images.unsplash.com/photo-1554224154-26032ffc0d07?w=1000", use_container_width=True)
    sel = st.selectbox("Select Customer", names)
    df = st.session_state.transactions[st.session_state.transactions["Name"] == sel]
    st.dataframe(df, use_container_width=True)
    bal = st.session_state.customers[st.session_state.customers["Name"] == sel].iloc[0]["Balance"] if len(st.session_state.customers) > 0 else 0
    st.metric(f"{sel} - Current Balance", f"₹{bal}")

# ---------------- 1. ATM CARD ----------------
elif menu == "💳 ATM / Debit Card":
    st.title("💳 ATM / Debit Card Management")
    st.image("https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?w=1000", use_container_width=True)
    st.dataframe(st.session_state.atm, use_container_width=True)
    with st.form("atm_form"):
        name = st.selectbox("Select Customer", names)
        ctype = st.selectbox("Card Type", ["Debit Card", "ATM Card", "Credit Card"])
        if st.form_submit_button("Issue New Card"):
            card_no = " ".join([f"{random.randint(1000,9999)}" for _ in range(4)])
            expiry = (datetime.now() + timedelta(days=1825)).strftime("%m/%y")
            cvv = f"{random.randint(100,999)}"
            new = pd.DataFrame([[name, ctype, card_no, expiry, cvv, "Active"]], columns=st.session_state.atm.columns)
            st.session_state.atm = pd.concat([st.session_state.atm, new], ignore_index=True)
            st.success(f"Card Issued! {card_no} | Expiry: {expiry} | CVV: {cvv}")
            st.balloons()
    st.subheader("Block / Unblock Card")
    if len(st.session_state.atm) > 0:
        card_sel = st.selectbox("Select Card", st.session_state.atm["Card Number"].tolist())
        action = st.selectbox("Action", ["Block", "Unblock"])
        if st.button("Update Card Status"):
            idx = st.session_state.atm[st.session_state.atm["Card Number"] == card_sel].index[0]
            st.session_state.atm.loc[idx, "Status"] = "Blocked" if action == "Block" else "Active"
            st.success(f"Card {action}ed!")

# ---------------- 2. LOANS ----------------
elif menu == "💰 Loans":
    st.title("💰 Loan Management")
    st.image("https://images.unsplash.com/photo-1560518883-ce09059eeffa?w=1000", use_container_width=True)
    st.dataframe(st.session_state.loans, use_container_width=True)
    with st.form("loan_form"):
        name = st.selectbox("Customer", names)
        ltype = st.selectbox("Loan Type", ["Personal Loan", "Home Loan", "Gold Loan", "Education Loan", "Vehicle Loan"])
        amt = st.number_input("Loan Amount", min_value=1000, value=50000)
        intr = st.selectbox("Interest Rate", ["7%", "8.5%", "10%", "12%"])
        tenure = st.selectbox("Tenure (Months)", [12, 24, 36, 60, 120])
        if st.form_submit_button("Apply Loan"):
            rate = float(intr.replace("%", "")) / 100
            emi = round((amt * (1 + rate)) / tenure, 2)
            new = pd.DataFrame([[name, ltype, amt, intr, tenure, emi, "Approved"]], columns=st.session_state.loans.columns)
            st.session_state.loans = pd.concat([st.session_state.loans, new], ignore_index=True)
            st.success(f"Loan Approved! Monthly EMI: ₹{emi}")
            st.balloons()

# ---------------- 3. FD / RD ----------------
elif menu == "🏦 FD / RD":
    st.title("🏦 FD / RD Deposits")
    st.image("https://images.unsplash.com/photo-1579621970563-ebec7560ff3e?w=1000", use_container_width=True)
    st.dataframe(st.session_state.fd, use_container_width=True)
    with st.form("fd_form"):
        name = st.selectbox("Customer", names)
        dtype = st.selectbox("Deposit Type", ["Fixed Deposit (FD)", "Recurring Deposit (RD)"])
        amt = st.number_input("Amount", min_value=500, value=10000)
        months = st.selectbox("Duration (Months)", [6, 12, 24, 36, 60])
        rate = st.selectbox("Interest Rate", ["6.5%", "7%", "7.5%", "8%"])
        if st.form_submit_button("Create Deposit"):
            r = float(rate.replace("%", "")) / 100
            mat = round(amt + (amt * r * months / 12), 2)
            new = pd.DataFrame([[name, dtype, amt, months, rate, mat, "Active"]], columns=st.session_state.fd.columns)
            st.session_state.fd = pd.concat([st.session_state.fd, new], ignore_index=True)
            st.success(f"{dtype} Created! Maturity Amount: ₹{mat}")
            st.balloons()

# ---------------- 4. CHEQUE BOOK ----------------
elif menu == "📒 Cheque Book":
    st.title("📒 Cheque Book Request")
    st.image("https://images.unsplash.com/photo-1554224155-6726b3ff858f?w=1000", use_container_width=True)
    st.dataframe(st.session_state.cheque, use_container_width=True)
    with st.form("chq_form"):
        name = st.selectbox("Customer", names)
        acc = st.text_input("Account No", value="1234567890")
        leaves = st.selectbox("No. of Leaves", [20, 50, 100])
        if st.form_submit_button("Request Cheque Book"):
            new = pd.DataFrame([[name, acc, leaves, "Issued", datetime.now().strftime("%Y-%m-%d")]], columns=st.session_state.cheque.columns)
            st.session_state.cheque = pd.concat([st.session_state.cheque, new], ignore_index=True)
            st.success(f"Cheque Book Issued! {leaves} Leaves for {name}")
            st.balloons()

# ---------------- 5. UPI ----------------
elif menu == "📱 UPI / Net Banking":
    st.title("📱 UPI / Net Banking")
    st.image("https://images.unsplash.com/photo-1556740738-b6a63e27c4df?w=1000", use_container_width=True)
    st.dataframe(st.session_state.upi, use_container_width=True)
    with st.form("upi_form"):
        name = st.selectbox("Customer", names)
        mobile = st.text_input("Mobile Number")
        if st.form_submit_button("Create UPI ID"):
            if mobile:
                upi_id = f"{name.lower().replace(' ','')}@oknova"
                new = pd.DataFrame([[name, upi_id, mobile, "Active"]], columns=st.session_state.upi.columns)
                st.session_state.upi = pd.concat([st.session_state.upi, new], ignore_index=True)
                st.success(f"UPI Created: {upi_id}")
                st.balloons()
            else:
                st.error("Enter Mobile Number!")

st.sidebar.markdown("---")
st.sidebar.caption("NovaBank © 2026 | Radhika Mandala")
