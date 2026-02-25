import streamlit as st
import pandas as pd
from database import connect, create_tables

create_tables()
conn = connect()
cur = conn.cursor()

st.set_page_config(page_title="Fake Account Detector", layout="wide")
st.title("🚨 Social Media Fake Account Detection System")

# -------- FAKE DETECTION FUNCTION --------
def detect_fake(email, phone, followers, posts, age):
    temp_domains = ["tempmail.com", "10minmail.com", "mailinator.com"]

    # temp email
    if any(domain in email.lower() for domain in temp_domains):
        return "Fake"

    # repeated digit phone (9999999999)
    if phone and phone.count(phone[0]) == len(phone):
        return "Fake"

    # duplicate phone
    existing = pd.read_sql("SELECT phone FROM accounts", conn)
    if phone in existing["phone"].values:
        return "Suspicious"

    # behavioral rules
    if followers < 50 and posts < 5 and age < 7:
        return "Fake"

    if followers > 10000 and posts < 10:
        return "Suspicious"

    return "Real"

# -------- MENU --------
menu = st.sidebar.selectbox("Menu", [
    "Add Account",
    "View Accounts",
    "Reports"
])

# -------- ADD ACCOUNT --------
if menu == "Add Account":
    st.header("Add Social Media Account")

    username = st.text_input("Username")
    email = st.text_input("Email")
    phone = st.text_input("Phone Number")
    platform = st.selectbox("Platform", ["Instagram", "Twitter", "Facebook"])
    followers = st.number_input("Followers", min_value=0)
    posts = st.number_input("Number of Posts", min_value=0)
    age = st.number_input("Account Age (days)", min_value=0)

    if st.button("Analyze & Save"):
        if username and email and phone:
            status = detect_fake(email, phone, followers, posts, age)

            cur.execute("""
                INSERT INTO accounts(username,email,phone,platform,followers,posts,account_age,status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (username, email, phone, platform, followers, posts, age, status))

            conn.commit()
            st.success(f"Account stored! Detected as: {status}")
        else:
            st.warning("Please fill all fields")

# -------- VIEW ACCOUNTS --------
elif menu == "View Accounts":
    st.header("All Accounts")

    df = pd.read_sql("SELECT * FROM accounts", conn)
    if not df.empty:
        st.dataframe(df)
    else:
        st.info("No accounts yet.")

# -------- REPORTS --------
elif menu == "Reports":
    st.header("Detection Reports")

    df = pd.read_sql("SELECT status, COUNT(*) as count FROM accounts GROUP BY status", conn)

    if not df.empty:
        st.subheader("Fake vs Real Distribution")
        st.bar_chart(df.set_index("status"))

        st.subheader("Detailed Data")
        full = pd.read_sql("SELECT username, email, phone, platform, status FROM accounts", conn)
        st.dataframe(full)
    else:
        st.info("No data available.")
        