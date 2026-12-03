[22:05, 03/12/2026] Gurshabad Singh Sethi: import streamlit as st
import pandas as pd

st.set_page_config(page_title="Buy Now vs. Wait (2027) Calculator", layout="wide")

st.title("🏡 Buy Now vs. Wait Until 2027: Affordability Calculator")
st.markdown(
    "Compare the financial impact of purchasing a home today versus waiting until 2027 "
    "based on interest rates, home price appreciation, and down payment growth."
)

# --- Sidebar Inputs ---
st.sidebar.header("1. Current Market (Buy Now)")
home_price_now = st.sidebar.number_input("Current Home Price ($)", min_value=50000, value=600000, step=10000)
down_payment_now = st.sidebar.number_input("Current Down Payment ($)", min_value=5000, value=120000, step=5000)
rate_now = st.sidebar.slider("Current Mortgage Rate (%)", min_value=1.0, max_value=12.0, v…
[22:34, 03/12/2026] Gurshabad Singh Sethi: import streamlit as st
import pandas as pd

# Page configuration
st.set_page_config(
    page_title="Buy Now vs. Wait Until 2027 | Mortgage Calculator",
    page_icon="🏡",
    layout="wide"
)

st.title("🏡 Buy Now vs. Wait Until 2027: Mortgage Affordability Calculator")
st.markdown(
    "Compare the real 5-year financial impact of buying a home today versus waiting until 2027, "
    "accounting for interest rate shifts, home price changes, rent paid while waiting, and down payment growth."
)

# --- Sidebar Inputs ---
st.sidebar.header("1. Buy Now (2026 Market)")
home_price_now = st.sidebar.number_input("Current Home Price ($)", min_value=50000, value=650000, step=10000)
down_payment_now = st.sidebar.number_input("Current Down Payment ($)", min_value=5000, value=130000, step=5000)
rate_now = st.sidebar.slider("Current Mortgage Rate (%)", min_value=1.0, max_value=12.0, value=4.85, step=0.05)
amortization_years = st.sidebar.selectbox("Amortization Period (Years)", [15, 20, 25, 30], index=2)
compounding_mode = st.sidebar.radio(
    "Compounding Standard",
    ["Canadian (Semi-Annual)", "US / Standard (Monthly)"],
    index=0
)

st.sidebar.header("2. Wait Until 2027 Projections")
price_change_pct = st.sidebar.slider("Expected Home Price Change by 2027 (%)", min_value=-15.0, max_value=20.0, value=2.5, step=0.5)
rate_2027 = st.sidebar.slider("Projected 2027 Mortgage Rate (%)", min_value=1.0, max_value=12.0, value=4.25, step=0.05)
extra_monthly_savings = st.sidebar.number_input("Extra Monthly Savings While Waiting ($)", min_value=0, value=1000, step=100)
monthly_rent = st.sidebar.number_input("Current Monthly Rent ($)", min_value=0, value=2300, step=100)
savings_yield_pct = st.sidebar.slider("Annual Return on Saved Cash (%)", min_value=0.0, max_value=10.0, value=3.75, step=0.25)

# --- Calculation Functions ---
def get_effective_monthly_rate(annual_rate_pct, mode):
    annual_rate = annual_rate_pct / 100
    if annual_rate == 0:
        return 0.0
    if mode == "Canadian (Semi-Annual)":
        # Canadian fixed mortgages compound semi-annually by law
        return (1 + annual_rate / 2) ** (1 / 6) - 1
    else:
        return annual_rate / 12

def calculate_monthly_payment(principal, annual_rate_pct, years, mode):
    if principal <= 0:
        return 0.0
    r = get_effective_monthly_rate(annual_rate_pct, mode)
    n = years * 12
    if r == 0:
        return principal / n
    return principal * (r * (1 + r) * n) / ((1 + r) * n - 1)

def calculate_remaining_balance(principal, annual_rate_pct, years, months_paid, mode):
    if principal <= 0:
        return 0.0
    r = get_effective_monthly_rate(annual_rate_pct, mode)
    n = years * 12
    if r == 0:
        return max(0.0, principal * (1 - months_paid / n))
    factor = (1 + r) ** n
    paid_factor = (1 + r) ** months_paid
    return principal * (factor - paid_factor) / (factor - 1)

# --- Scenario A: Buy Now (2026) ---
loan_now = max(0.0, home_price_now - down_payment_now)
pmt_now = calculate_monthly_payment(loan_now, rate_now, amortization_years, compounding_mode)

bal_5yr_now = calculate_remaining_balance(loan_now, rate_now, amortization_years, 60, compounding_mode)
principal_5yr_now = loan_now - bal_5yr_now
interest_5yr_now = (pmt_now * 60) - principal_5yr_now

# --- Scenario B: Wait 1 Year (Until 2027) ---
home_price_2027 = home_price_now * (1 + price_change_pct / 100)
down_payment_2027 = (
    down_payment_now * (1 + savings_yield_pct / 100)
    + (extra_monthly_savings * 12)
)
loan_2027 = max(0.0, home_price_2027 - down_payment_2027)
pmt_2027 = calculate_monthly_payment(loan_2027, rate_2027, amortization_years, compounding_mode)

# 5-Year Horizon = 12 months renting + 48 months owning
rent_yr1 = monthly_rent * 12
bal_4yr_wait = calculate_remaining_balance(loan_2027, rate_2027, amortization_years, 48, compounding_mode)
principal_4yr_wait = loan_2027 - bal_4yr_wait
interest_4yr_wait = (pmt_2027 * 48) - principal_4yr_wait
total_unrecoverable_wait = rent_yr1 + interest_4yr_wait

# --- Top KPI Cards ---
col1, col2, col3 = st.columns(3)

pmt_diff = pmt_2027 - pmt_now
col1.metric(
    label="Monthly Mortgage Payment (2027 vs. Now)",
    value=f"${pmt_2027:,.0f}/mo",
    delta=f"${pmt_diff:,.0f}/mo vs. ${pmt_now:,.0f} now",
    delta_color="inverse"
)

price_diff = home_price_2027 - home_price_now
col2.metric(
    label="Projected 2027 Home Price",
    value=f"${home_price_2027:,.0f}",
    delta=f"${price_diff:,.0f} ({price_change_pct:+.1f}%)",
    delta_color="inverse"
)

dp_diff = down_payment_2027 - down_payment_now
col3.metric(
    label="2027 Down Payment Pool",
    value=f"${down_payment_2027:,.0f}",
    delta=f"+${dp_diff:,.0f} saved"
)

st.divider()

# --- Detailed 5-Year Comparison Table ---
st.subheader("📊 5-Year Side-by-Side Breakdown")

comparison_df = pd.DataFrame({
    "Financial Metric": [
        "Home Purchase Price",
        "Down Payment",
        "Starting Mortgage Loan",
        "Mortgage Interest Rate",
        "Monthly Mortgage Payment",
        "Rent Paid (Year 1)",
        "Mortgage Interest Paid (Over 5 Yrs)",
        "Total Unrecoverable Cost (Rent + Interest)",
        "Home Equity Built via Principal (Over 5 Yrs)"
    ],
    "Buy Now (2026)": [
        f"${home_price_now:,.0f}",
        f"${down_payment_now:,.0f}",
        f"${loan_now:,.0f}",
        f"{rate_now:.2f}%",
        f"${pmt_now:,.0f}",
        "$0",
        f"${interest_5yr_now:,.0f}",
        f"${interest_5yr_now:,.0f}",
        f"${principal_5yr_now:,.0f}"
    ],
    "Wait Until 2027": [
        f"${home_price_2027:,.0f}",
        f"${down_payment_2027:,.0f}",
        f"${loan_2027:,.0f}",
        f"{rate_2027:.2f}%",
        f"${pmt_2027:,.0f}",
        f"${rent_yr1:,.0f}",
        f"${interest_4yr_wait:,.0f}",
        f"${total_unrecoverable_wait:,.0f}",
        f"${principal_4yr_wait:,.0f}"
    ]
})

st.table(comparison_df)

# --- Automated Verdict ---
st.subheader("💡 Bottom-Line Takeaway")
net_savings = interest_5yr_now - total_unrecoverable_wait

if net_savings > 0:
    st.success(
        f"*Waiting until 2027 saves ~${net_savings:,.0f}* in unrecoverable housing costs (rent + mortgage interest) "
        f"over the next 5 years, and lowers your monthly payment by *${abs(pmt_diff):,.0f}/mo*."
    )
else:
    st.info(
        f"*Buying now saves ~${abs(net_savings):,.0f}* in unrecoverable housing costs over 5 years, "
        f"and builds *${principal_5yr_now - principal_4yr_wait:,.0f}* more in home equity through principal paydown."
    )
