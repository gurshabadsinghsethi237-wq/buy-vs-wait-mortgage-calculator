import streamlit as st
import pandas as pd

st.set_page_config(page_title="Buy vs. Wait Mortgage Calculator", page_icon="🏠", layout="wide")

st.title("🏠 Buy vs. Wait Mortgage Calculator")
st.markdown("Compare the financial impact of **buying a home today** versus **waiting** for interest rates or prices to change.")

st.sidebar.header("1. Property & Loan Details")
home_price = st.sidebar.number_input("Current Home Price (₹ / $)", min_value=50000, max_value=50000000, value=5000000, step=100000)
down_payment_pct = st.sidebar.slider("Down Payment (%)", min_value=5, max_value=80, value=20)
loan_term = st.sidebar.selectbox("Loan Term (Years)", [15, 20, 25, 30], index=1)

st.sidebar.header("2. Buy Now vs. Wait Assumptions")
rate_now = st.sidebar.number_input("Current Interest Rate (%)", min_value=1.0, max_value=20.0, value=8.5, step=0.1)
rate_future = st.sidebar.number_input("Expected Rate After Waiting (%)", min_value=1.0, max_value=20.0, value=7.5, step=0.1)
wait_years = st.sidebar.slider("Years to Wait", min_value=1, max_value=5, value=2)
appreciation_rate = st.sidebar.number_input("Annual Home Price Growth (%)", min_value=-10.0, max_value=20.0, value=5.0, step=0.5)
monthly_rent = st.sidebar.number_input("Monthly Rent While Waiting (₹ / $)", min_value=0, max_value=500000, value=25000, step=1000)

def calculate_emi(principal, annual_rate, years):
    r = (annual_rate / 100) / 12
    n = years * 12
    if r == 0:
        return principal / n
    return principal * (r * (1 + r) ** n) / ((1 + r) ** n - 1)

# Scenario A: Buy Today
down_payment_now = home_price * (down_payment_pct / 100)
loan_now = home_price - down_payment_now
emi_now = calculate_emi(loan_now, rate_now, loan_term)
total_paid_now = down_payment_now + (emi_now * loan_term * 12)

# Scenario B: Wait
future_home_price = home_price * ((1 + appreciation_rate / 100) ** wait_years)
down_payment_future = future_home_price * (down_payment_pct / 100)
loan_future = future_home_price - down_payment_future
emi_future = calculate_emi(loan_future, rate_future, loan_term)
rent_spent = monthly_rent * 12 * wait_years
total_paid_future = rent_spent + down_payment_future + (emi_future * loan_term * 12)

col1, col2, col3 = st.columns(3)
col1.metric("Monthly EMI (Buy Now)", f"{emi_now:,.0f}")
col2.metric(f"Monthly EMI (Wait {wait_years} Yr)", f"{emi_future:,.0f}", delta=f"{emi_future - emi_now:,.0f}", delta_color="inverse")
col3.metric("Rent Spent While Waiting", f"{rent_spent:,.0f}")

st.divider()

comparison_df = pd.DataFrame({
    "Metric": [
        "Home Purchase Price",
        "Down Payment Required",
        "Loan Amount",
        "Interest Rate (%)",
        "Monthly EMI",
        "Rent Paid During Wait",
        "Total Lifetime Outflow"
    ],
    "Buy Now": [
        f"{home_price:,.0f}",
        f"{down_payment_now:,.0f}",
        f"{loan_now:,.0f}",
        f"{rate_now:.2f}%",
        f"{emi_now:,.0f}",
        "0",
        f"{total_paid_now:,.0f}"
    ],
    f"Wait {wait_years} Year(s)": [
        f"{future_home_price:,.0f}",
        f"{down_payment_future:,.0f}",
        f"{loan_future:,.0f}",
        f"{rate_future:.2f}%",
        f"{emi_future:,.0f}",
        f"{rent_spent:,.0f}",
        f"{total_paid_future:,.0f}"
    ]
})

st.subheader("Side-by-Side Comparison")
st.dataframe(comparison_df, use_container_width=True, hide_index=True)

net_diff = total_paid_future - total_paid_now
if net_diff > 0:
    st.success(f"**Buying Now** saves approximately **{net_diff:,.0f}** over the full loan lifecycle compared to waiting.")
else:
    st.info(f"**Waiting {wait_years} year(s)** saves approximately **{abs(net_diff):,.0f}** over the full loan lifecycle compared to buying now.")
