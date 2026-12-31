
import streamlit as st
import pandas as pd
import joblib
from datetime import date
from supabase import create_client

st.set_page_config(
    page_title="Smart Finance Assistant",
    page_icon="💰",
    layout="wide"
)

@st.cache_resource
def load_model():
    return joblib.load("smart_finance_final_model.pkl")

model = load_model()

# Initialize session state
defaults = {
    "access_token": None,
    "refresh_token": None,
    "transactions": [],
    "goal": 0.0,
    "saved_amount": 0.0,
    "monthly_budget": 30000.0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# Supabase connection
try:
    supabase = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )
except Exception:
    st.error("Supabase connection failed. Check Streamlit Secrets.")
    st.stop()

# Restore authenticated session
if st.session_state.access_token and st.session_state.refresh_token:
    try:
        session = supabase.auth.set_session(
            st.session_state.access_token,
            st.session_state.refresh_token
        )
        if session.session:
            st.session_state.access_token = session.session.access_token
            st.session_state.refresh_token = session.session.refresh_token
    except Exception:
        st.session_state.access_token = None
        st.session_state.refresh_token = None

# Login / Sign Up
if not st.session_state.access_token:

    st.title("💰 Smart Finance Assistant")
    st.subheader("AI-Based Personal Finance Management")
    st.write("Please login or create an account to continue.")

    mode = st.radio(
        "Choose an option",
        ["Login", "Sign Up"],
        horizontal=True
    )

    with st.form("auth_form"):
        email = st.text_input("Email address")
        password = st.text_input("Password", type="password")

        submit = st.form_submit_button(
            "Login" if mode == "Login" else "Create Account",
            use_container_width=True
        )

        if submit:
            if not email or not password:
                st.warning("Please enter your email and password.")
            else:
                try:
                    if mode == "Login":
                        response = supabase.auth.sign_in_with_password({
                            "email": email,
                            "password": password
                        })
                    else:
                        response = supabase.auth.sign_up({
                            "email": email,
                            "password": password
                        })

                    if response.session:
                        st.session_state.access_token = (
                            response.session.access_token
                        )
                        st.session_state.refresh_token = (
                            response.session.refresh_token
                        )
                        st.rerun()

                    elif mode == "Sign Up":
                        st.success(
                            "Account created. Please login with your details."
                        )
                    else:
                        st.error("Login was not completed.")

                except Exception as e:
                    st.error(f"Authentication error: {e}")

    st.stop()

# Restore current user session
try:
    supabase.auth.set_session(
        st.session_state.access_token,
        st.session_state.refresh_token
    )
    current_user = supabase.auth.get_user().user

except Exception:
    st.session_state.access_token = None
    st.session_state.refresh_token = None
    st.rerun()

user_id = str(current_user.id)

# Load transactions
try:
    result = (
        supabase.table("transactions")
        .select("*")
        .eq("user_id", user_id)
        .order("transaction_date", desc=False)
        .execute()
    )

    st.session_state.transactions = [
        {
            "Date": pd.to_datetime(row["transaction_date"]).date(),
            "Type": row["transaction_type"],
            "Category": row["category"],
            "Amount": float(row["amount"])
        }
        for row in result.data
    ]

except Exception as e:
    st.error(f"Could not load transactions: {e}")
    st.stop()

# Load savings and budget data
try:
    savings_result = (
        supabase.table("savings_goals")
        .select("*")
        .eq("user_id", user_id)
        .limit(1)
        .execute()
    )

    if savings_result.data:
        savings_data = savings_result.data[0]

        st.session_state.goal = float(
            savings_data["goal_amount"]
        )
        st.session_state.saved_amount = float(
            savings_data["saved_amount"]
        )
        st.session_state.monthly_budget = float(
            savings_data["monthly_budget"]
        )

    else:
        st.session_state.goal = 0.0
        st.session_state.saved_amount = 0.0
        st.session_state.monthly_budget = 30000.0

except Exception as e:
    st.error(f"Could not load savings data: {e}")
    st.stop()

# Save savings and budget
def save_financial_settings(goal, saved, budget):
    try:
        supabase.table("savings_goals").upsert(
            {
                "user_id": user_id,
                "goal_amount": goal,
                "saved_amount": saved,
                "monthly_budget": budget
            },
            on_conflict="user_id"
        ).execute()

        st.session_state.goal = goal
        st.session_state.saved_amount = saved
        st.session_state.monthly_budget = budget

        return True

    except Exception as e:
        st.error(f"Could not save settings: {e}")
        return False

# Main header
st.title("💰 Smart Finance Assistant")
st.subheader("AI-Based Personal Finance Management")
st.caption("Manage your money smarter with AI.")

st.write(f"Logged in as: {current_user.email}")

if st.button("Logout"):
    try:
        supabase.auth.sign_out()
    except Exception:
        pass

    for key in [
        "access_token",
        "refresh_token",
        "transactions",
        "goal",
        "saved_amount",
        "monthly_budget"
    ]:
        st.session_state[key] = defaults[key]

    st.rerun()

if "selected_page" not in st.session_state:
    st.session_state.selected_page = "🏠 Dashboard"

pages = [
    "🏠 Dashboard",
    "💰 Transactions",
    "🤖 AI Prediction",
    "📊 Analytics",
    "🎯 Budget Planner",
    "💎 Savings Goals"
]

nav_cols = st.columns(6)

for i, page in enumerate(pages):
  if nav_cols[i].button(page, use_container_width=True, key=f"nav_{i}"):
        st.session_state.selected_page = page
        st.rerun()

# Dashboard
if st.session_state.selected_page == "🏠 Dashboard":
    st.header("Financial Dashboard")
st.subheader("🚀 Quick Access")

q1, q2, q3 = st.columns(3)

if q1.button("💰 Transactions", use_container_width=True, key="quick_transactions"):
    st.session_state.selected_page = "💰 Transactions"
    st.rerun()

if q2.button("🤖 AI Prediction", use_container_width=True, key="quick_ai"):
    st.session_state.selected_page = "🤖 AI Prediction"
    st.rerun()

if q3.button("📊 Analytics", use_container_width=True, key="quick_analytics"):
    st.session_state.selected_page = "📊 Analytics"
    st.rerun()

q4, q5 = st.columns(2)

if q4.button("🎯 Budget Planner", use_container_width=True, key="quick_budget"):
    st.session_state.selected_page = "🎯 Budget Planner"
    st.rerun()

if q5.button("💎 Savings Goals", use_container_width=True, key="quick_savings"):
    st.session_state.selected_page = "💎 Savings Goals"
    st.rerun()



    if not df.empty:
        income = df[df["Type"] == "Income"]["Amount"].sum()
        expenses = df[df["Type"] == "Expense"]["Amount"].sum()
    else:
        income = 0
        expenses = 0

    balance = income - expenses

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Income", f"Rs. {income:,.2f}")
    c2.metric("Total Expenses", f"Rs. {expenses:,.2f}")
    c3.metric("Current Balance", f"Rs. {balance:,.2f}")

    st.info("Add your income and expenses in the Transactions tab.")

    if not df.empty:
        st.subheader("Recent Transactions")
        st.dataframe(df.tail(5), use_container_width=True)

# Transactions
if st.session_state.selected_page == "💰 Transactions":
    st.header("Income & Expense Tracker")

    with st.form("transaction_form"):
        trans_type = st.selectbox(
            "Transaction Type", ["Income", "Expense"]
        )
        category = st.selectbox(
            "Category",
            ["Salary", "Freelance", "Food", "Transport",
             "Rent", "Utilities", "Shopping", "Other"]
        )
        amount = st.number_input("Amount (Rs.)", min_value=0.0)
        trans_date = st.date_input("Date", value=date.today())

        submitted = st.form_submit_button("Add Transaction")

        if submitted:
            if amount > 0:
                try:
                    supabase.table("transactions").insert({
                        "user_id": user_id,
                        "transaction_type": trans_type,
                        "category": category,
                        "amount": amount,
                        "transaction_date": trans_date.isoformat()
                    }).execute()

                    st.success("Transaction saved permanently!")
                    st.rerun()

                except Exception as e:
                    st.error(f"Could not save transaction: {e}")
            else:
                st.warning("Please enter an amount greater than zero.")

    if st.session_state.transactions:
        st.subheader("Transaction History")
        st.dataframe(
            pd.DataFrame(st.session_state.transactions),
            use_container_width=True
        )

# AI Prediction
if st.session_state.selected_page == "🤖 AI Prediction":
    st.header("🤖 AI Cash Shortfall Prediction")
    st.write("Estimate your risk of running out of money within 7 days.")

    balance_input = st.number_input(
        "Current Balance (Rs.)", value=25000.0
    )
    income_input = st.number_input(
        "Today's Income (Rs.)", value=0.0
    )
    expense_input = st.number_input(
        "Today's Expenses (Rs.)", value=1000.0
    )
    avg_expense = st.number_input(
        "Average Daily Expense - Last 7 Days", value=1000.0
    )
    avg_income = st.number_input(
        "Average Daily Income - Last 7 Days", value=500.0
    )

    if st.button("Predict My Risk"):
        features = pd.DataFrame([{
            "balance": balance_input,
            "Income": income_input,
            "Expense": expense_input,
            "avg_expense_7d": avg_expense,
            "avg_income_7d": avg_income
        }])

        prediction = model.predict(features)[0]

        if prediction == 1:
            st.error(
                "⚠️ High Risk: You may face a cash shortfall within 7 days."
            )
            st.write("Consider reducing unnecessary expenses.")
        else:
            st.success(
                "✅ Low Risk: Your predicted shortfall risk is low."
            )

        st.caption(
            "This is an AI estimate based on a model trained using "
            "synthetic data. It is not a financial guarantee."
        )

# Analytics
if st.session_state.selected_page == "📊 Analytics":
    st.header("📊 Financial Analytics")

    df = pd.DataFrame(st.session_state.transactions)

    if not df.empty:
        df["Date"] = pd.to_datetime(df["Date"])

        income_df = df[df["Type"] == "Income"]
        expense_df = df[df["Type"] == "Expense"]

        total_income = income_df["Amount"].sum()
        total_expenses = expense_df["Amount"].sum()
        savings = total_income - total_expenses

        st.subheader("💰 Savings Summary")

        c1, c2, c3 = st.columns(3)
        c1.metric("Income", f"Rs. {total_income:,.0f}")
        c2.metric("Expenses", f"Rs. {total_expenses:,.0f}")
        c3.metric("Savings", f"Rs. {savings:,.0f}")

        if total_income > 0:
            savings_rate = (savings / total_income) * 100
            st.write(f"Savings Rate: {savings_rate:.1f}%")

        st.divider()
        st.subheader("📊 Monthly Income vs Expenses")

        df["Month"] = df["Date"].dt.to_period("M").astype(str)

        monthly = df.pivot_table(
            index="Month",
            columns="Type",
            values="Amount",
            aggfunc="sum",
            fill_value=0
        )

        for col in ["Income", "Expense"]:
            if col not in monthly.columns:
                monthly[col] = 0

        st.bar_chart(monthly[["Income", "Expense"]])

        st.divider()
        st.subheader("📈 Daily Spending Trend")

        if not expense_df.empty:
            daily = expense_df.groupby(
                expense_df["Date"].dt.date
            )["Amount"].sum()
            st.line_chart(daily)
        else:
            st.info("Add expenses to view daily spending.")

        st.divider()
        st.subheader("🍔 Expenses by Category")

        if not expense_df.empty:
            category_data = expense_df.groupby(
                "Category"
            )["Amount"].sum()
            st.bar_chart(category_data)
        else:
            st.info("No expense data available yet.")

        st.divider()
        st.subheader("📥 Download Your Transactions")

        csv = df.drop(
            columns=["Month"], errors="ignore"
        ).to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download Transactions CSV",
            data=csv,
            file_name="my_transactions.csv",
            mime="text/csv"
        )

        st.subheader("All Transactions")
        st.dataframe(df, use_container_width=True)

    else:
        st.info("Add transactions to view your financial analytics.")

# Budget Planner
if st.session_state.selected_page == "🎯 Budget Planner":
    st.header("🎯 Monthly Budget Planner")

    budget = st.number_input(
        "Set Your Monthly Budget (Rs.)",
        min_value=0.0,
        value=st.session_state.monthly_budget,
        key="budget_input"
    )

    df = pd.DataFrame(st.session_state.transactions)

    if not df.empty:
        current_month = pd.Timestamp.today().strftime("%Y-%m")
        df["Date"] = pd.to_datetime(df["Date"])
        month_expenses = df[
            (df["Type"] == "Expense") &
            (df["Date"].dt.strftime("%Y-%m") == current_month)
        ]["Amount"].sum()
    else:
        month_expenses = 0

    remaining = budget - month_expenses

    st.metric("Monthly Budget", f"Rs. {budget:,.2f}")
    st.metric("Expenses Recorded", f"Rs. {month_expenses:,.2f}")
    st.metric("Remaining Budget", f"Rs. {remaining:,.2f}")

    if remaining < 0:
        st.warning("You have exceeded your budget!")
    else:
        st.success("You are within your budget.")

    if st.button("Save Monthly Budget"):
        if save_financial_settings(
            st.session_state.goal,
            st.session_state.saved_amount,
            budget
        ):
            st.success("Monthly budget saved permanently!")

# Savings Goals
if st.session_state.selected_page == "💎 Savings Goals":
    st.header("💎 Savings Goal Tracker")

    goal = st.number_input(
        "Your Savings Goal (Rs.)",
        min_value=0.0,
        value=st.session_state.goal,
        key="goal_input"
    )

    saved = st.number_input(
        "Amount Saved So Far (Rs.)",
        min_value=0.0,
        value=st.session_state.saved_amount,
        key="saved_input"
    )

    if goal > 0:
        progress = min(saved / goal, 1.0)
    else:
        progress = 0.0

    st.progress(progress)
    st.write(f"Progress: {progress * 100:.1f}%")
    st.write(f"Remaining: Rs. {max(goal - saved, 0):,.2f}")

    if goal > 0 and saved >= goal:
        st.success("Congratulations! You reached your savings goal!")

    if st.button("Save Savings Goal"):
        if save_financial_settings(
            goal,
            saved,
            st.session_state.monthly_budget
        ):
            st.success("Savings goal saved permanently!")

st.divider()
st.caption("Smart Finance Assistant | AI Final Project")
