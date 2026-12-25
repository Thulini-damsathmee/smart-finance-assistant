
import streamlit as st
import pandas as pd
import joblib

# Page configuration
st.set_page_config(
    page_title="Smart Finance Assistant",
    page_icon="💰",
    layout="centered"
)

# Load trained AI model
@st.cache_resource
def load_model():
    return joblib.load("smart_finance_final_model.pkl")

model = load_model()

# App title
st.title("💰 Smart Finance Assistant")
st.subheader("AI-Based Cash Shortfall Prediction")

st.write(
    "Predict your risk of running out of money "
    "within the next 7 days."
)

st.info(
    "Enter your current financial information below. "
    "The AI model will estimate your shortfall risk."
)

# User inputs
st.header("📊 Your Financial Information")

with st.form("finance_form"):

    balance = st.number_input(
        "Current Balance (Rs.)",
        min_value=0.0,
        value=10000.0
    )

    income = st.number_input(
        "Today's Income (Rs.)",
        min_value=0.0,
        value=0.0
    )

    expense = st.number_input(
        "Today's Expenses (Rs.)",
        min_value=0.0,
        value=500.0
    )

    avg_expense = st.number_input(
        "Average Daily Expense - Last 7 Days (Rs.)",
        min_value=0.0,
        value=500.0
    )

    avg_income = st.number_input(
        "Average Daily Income - Last 7 Days (Rs.)",
        min_value=0.0,
        value=1000.0
    )

    submitted = st.form_submit_button(
        "🔍 Predict My Financial Risk"
    )

# Prediction
if submitted:

    input_data = pd.DataFrame([{
        "balance": balance,
        "Income": income,
        "Expense": expense,
        "avg_expense_7d": avg_expense,
        "avg_income_7d": avg_income
    }])

    prediction = model.predict(input_data)[0]

    st.header("📌 Prediction Result")

    if prediction == 1:
        st.error(
            "⚠️ HIGH RISK: You may face a cash shortfall "
            "within the next 7 days."
        )
        st.write(
            "Consider reducing unnecessary expenses "
            "and planning your upcoming payments."
        )

    else:
        st.success(
            "✅ LOW RISK: The model does not predict "
            "a cash shortfall within the next 7 days."
        )

    st.caption(
        "This is an AI-based estimate, not a financial guarantee. "
        "The model was trained using synthetic data."
    )

st.divider()

st.caption("Smart Finance Assistant | AI Final Project")
