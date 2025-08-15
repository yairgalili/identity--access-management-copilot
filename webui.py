# webui.py
import streamlit as st
from iam_copilot.engine import IAMEngine

# Load data
DATA_PATH = "data/mock_iam_data.json"
engine = IAMEngine.from_path(DATA_PATH)

st.set_page_config(page_title="IAM Copilot", layout="wide")

st.title("🔐 IAM Copilot — Web UI")
st.write("Explore identity insights from the mock IAM dataset.")

# Sidebar navigation
section = st.sidebar.selectbox(
    "Select View",
    [
        "Dashboard",
        "Inactive Users",
        "Never Logged In",
        "No MFA",
        "Weak MFA",
        "Service Accounts",
        "Local Accounts",
        "Recently Joined",
        "Partially Offboarded",
        "User Lookup"
    ]
)

if section == "Dashboard":
    st.subheader("Summary Counts")
    counts = engine.summary_counts()
    st.table([[k, v] for k, v in counts.items()])

elif section == "Inactive Users":
    days = st.sidebar.slider("Inactive for more than N days", 30, 365, 90)
    data = engine.inactive_users(days)
    st.subheader(f"Inactive > {days} days")
    st.dataframe([engine.describe_user(u) for u in data])

elif section == "Never Logged In":
    data = engine.never_logged_in_users()
    st.subheader("Never Logged In")
    st.dataframe([engine.describe_user(u) for u in data])

elif section == "No MFA":
    data = engine.no_mfa_users()
    st.subheader("No MFA")
    st.dataframe([engine.describe_user(u) for u in data])

elif section == "Weak MFA":
    data = engine.weak_mfa_users()
    st.subheader("Weak MFA (sms/email)")
    st.dataframe([engine.describe_user(u) for u in data])

elif section == "Service Accounts":
    data = engine.service_accounts()
    st.subheader("Service Accounts")
    st.dataframe([engine.describe_user(u) for u in data])

elif section == "Local Accounts":
    data = engine.local_accounts()
    st.subheader("Local Accounts")
    st.dataframe([engine.describe_user(u) for u in data])

elif section == "Recently Joined":
    days = st.sidebar.slider("Joined within N days", 1, 180, 30)
    data = engine.recently_joined(days)
    st.subheader(f"Recently Joined ≤ {days} days")
    st.dataframe([engine.describe_user(u) for u in data])

elif section == "Partially Offboarded":
    data = engine.partially_offboarded()
    st.subheader("Partially Offboarded")
    st.dataframe([engine.describe_user(u) for u in data])

elif section == "User Lookup":
    query = st.text_input("Enter user email or name")
    if query:
        user = None
        for u in engine.users:
            if u["email"].lower() == query.lower() or u["name"].lower() == query.lower():
                user = engine.describe_user(u)
                break
        if user:
            st.json(user)
        else:
            st.warning("User not found.")
