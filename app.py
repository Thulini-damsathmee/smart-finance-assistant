
import streamlit as st
import pandas as pd
import joblib
from datetime import date

st.set_page_config(
    page_title="Smart Finance Assistant",
    page_icon="💰",
    layout="wide"
)

@st.cache_resource
def load_model():
    return joblib.load("smart_finance_final_model.pkl")

model = load_model()

if "transactions" not in st.session_state:
    st.session_state.transactions = []

if "goal" not in st.session_state:
    st.session_state.goal = 0.0

st.title("💰 Smart Finance Assistant")
st.subheader("AI-Based Personal Finance Management")
st.caption("Manage your money smarter with AI.")

tabs = st.tabs([
    "🏠 Dashboard",
    "💰 Transactions",
    "🤖 AI Prediction",
    "📊 Analytics",
    "🎯 Budget Planner",
    "💎 Savings Goals"
])

# Dashboard
with tabs[0]:
    st.header("Financial Dashboard")

    df = pd.DataFrame(st.session_state.transactions)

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
with tabs[1]:
    st.header("Income & Expense Tracker")

    with st.form("transaction_form"):
        trans_type = st.selectbox("Transaction Type", ["Income", "Expense"])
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
                st.session_state.transactions.append({
                    "Date": trans_date,
                    "Type": trans_type,
                    "Category": category,
                    "Amount": amount
                })
                st.success("Transaction added successfully!")
            else:
                st.warning("Please enter an amount greater than zero.")

    if st.session_state.transactions:
        st.subheader("Transaction History")
        st.dataframe(
            pd.DataFrame(st.session_state.transactions),
            use_container_width=True
        )

# AI Prediction
with tabs[2]:
    st.header("🤖 AI Cash Shortfall Prediction")
    st.write("Estimate your risk of running out of money within 7 days.")

    balance_input = st.number_input("Current Balance (Rs.)", value=25000.0)
    income_input = st.number_input("Today's Income (Rs.)", value=0.0)
    expense_input = st.number_input("Today's Expenses (Rs.)", value=1000.0)
    avg_expense = st.number_input("Average Daily Expense - Last 7 Days", value=1000.0)
    avg_income = st.number_input("Average Daily Income - Last 7 Days", value=500.0)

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
            st.error("⚠️ High Risk: You may face a cash shortfall within 7 days.")
            st.write("Consider reducing unnecessary expenses.")
        else:
            st.success("✅ Low Risk: Your predicted shortfall risk is low.")

        st.caption("This is an AI estimate based on a model trained using synthetic data. It is not a financial guarantee.")


# Analytics
with tabs[3]:
    st.header("📊 Financial Analytics")

    df = pd.DataFrame(st.session_state.transactions)

    if not df.empty:
        df["Date"] = pd.to_datetime(df["Date"])

        income_df = df[df["Type"] == "Income"]
        expense_df = df[df["Type"] == "Expense"]

        total_income = income_df["Amount"].sum()
        total_expenses = expense_df["Amount"].sum()
        savings = total_income - total_expenses

        # Savings Summary
        st.subheader("💰 Savings Summary")

        c1, c2, c3 = st.columns(3)
        c1.metric("Income", f"Rs. {total_income:,.0f}")
        c2.metric("Expenses", f"Rs. {total_expenses:,.0f}")
        c3.metric("Savings", f"Rs. {savings:,.0f}")

        if total_income > 0:
            savings_rate = (savings / total_income) * 100
            st.write(f"Savings Rate: {savings_rate:.1f}%")

        st.divider()

        # Monthly Income vs Expenses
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

        # Daily Spending Trend
        st.subheader("📈 Daily Spending Trend")

        if not expense_df.empty:
            daily = expense_df.groupby(
                expense_df["Date"].dt.date
            )["Amount"].sum()

            st.line_chart(daily)
        else:
            st.info("Add expenses to view daily spending.")

        st.divider()

        # Category Analysis
        st.subheader("🍔 Expenses by Category")

        if not expense_df.empty:
            category_data = expense_df.groupby(
                "Category"
            )["Amount"].sum()

            st.bar_chart(category_data)
        else:
            st.info("No expense data available yet.")

        st.divider()

        # CSV Download
        st.subheader("📥 Download Your Transactions")

        csv = df.drop(columns=["Month"], errors="ignore").to_csv(
            index=False
        ).encode("utf-8")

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
with tabs[4]:
    st.header("🎯 Monthly Budget Planner")

    budget = st.number_input(
        "Set Your Monthly Budget (Rs.)",
        min_value=0.0,
        value=30000.0
    )

    df = pd.DataFrame(st.session_state.transactions)

    if not df.empty:
        expenses = df[df["Type"] == "Expense"]["Amount"].sum()
    else:
        expenses = 0

    remaining = budget - expenses

    st.metric("Monthly Budget", f"Rs. {budget:,.2f}")
    st.metric("Expenses Recorded", f"Rs. {expenses:,.2f}")
    st.metric("Remaining Budget", f"Rs. {remaining:,.2f}")

    if remaining < 0:
        st.warning("You have exceeded your budget!")
    else:
        st.success("You are within your budget.")

# Savings Goals
with tabs[5]:
    st.header("💎 Savings Goal Tracker")

    goal = st.number_input(
        "Your Savings Goal (Rs.)",
        min_value=0.0,
        value=st.session_state.goal
    )
    st.session_state.goal = goal

    saved = st.number_input(
        "Amount Saved So Far (Rs.)",
        min_value=0.0,
        value=0.0
    )

    if goal > 0:
        progress = min(saved / goal, 1.0)
        st.progress(progress)
        st.write(f"Progress: {progress * 100:.1f}%")
        st.write(f"Remaining: Rs. {max(goal - saved, 0):,.2f}")

        if saved >= goal:
            st.success("Congratulations! You reached your savings goal!")
    else:
        st.info("Enter a savings goal to get started.")

st.divider()
st.caption("Smart Finance Assistant | AI Final Project")

    
