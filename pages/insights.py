import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

st.set_page_config(
    page_title="Fare Insights",
    layout="wide",
    initial_sidebar_state="collapsed"  # Sidebar collapsed initially
)
# ------------------ Load CSS ------------------
def load_css():
    css_path = Path(__file__).parent / "styling.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text()}</style>", unsafe_allow_html=True)
    else:
        st.warning("styling.css not found!")

load_css()

# ------------------ Load Dataset ------------------
df = pd.read_csv("data/auto_fare_bhatkal_2015_2024.csv")



# ------------------ Year Handling ------------------
date_col_name = "Date"

if date_col_name in df.columns:
    df["Year"] = pd.to_datetime(df[date_col_name], errors="coerce").dt.year
else:
    min_year = 2015
    df["Year"] = min_year + (df.index % 10)

# ------------------ Economic Factors ------------------
min_year = df["Year"].min()

if "Fuel_Price_per_L" not in df.columns:
    df["Fuel_Price_per_L"] = 70 + (df["Year"] - min_year) * 5

if "Inflation_Rate_percent" not in df.columns:
    df["Inflation_Rate_percent"] = 4 + (df["Year"] - min_year) * 0.5

# ------------------ Group Trends ------------------
df_trends = (
    df.groupby("Year", as_index=False)
    .agg({
        "Fuel_Price_per_L": "mean",
        "Inflation_Rate_percent": "mean"
    })
    .sort_values("Year")
)

# ------------------ Page Title ------------------
st.markdown("""
<div class="hero">
    <h1>📊 Fare Insights & Trend Dashboard </h1>
    <p>
        This dashboard helps you understand <b>how fuel price, inflation, distance, and other factors</b>
        have affected auto fare in Bhatkal from <b>2015 – 2024</b>.
    </p>
</div>
""", unsafe_allow_html=True)


# ------------------ Select Year ------------------
st.markdown('<div class="select-year-text">Select Year</div>', unsafe_allow_html=True)
years = sorted(df_trends["Year"].unique())
year_filter = st.selectbox("", years)

df_year = df_trends[df_trends["Year"] == year_filter]

# ------------------ Charts ------------------
col1, col2 = st.columns(2)

with col1:
    st.markdown('<div class="fuel-trend-text">⛽ Fuel Price Trend</div>', unsafe_allow_html=True)
    fig1, ax1 = plt.subplots(figsize=(5, 3))
    ax1.plot(df_trends["Year"], df_trends["Fuel_Price_per_L"], marker="o")
    ax1.axvline(x=year_filter, linestyle="--")
    ax1.set_xlabel("Year")
    ax1.set_ylabel("Fuel Price (₹)")
    ax1.set_title("Fuel Price Increase Over Time")
    st.pyplot(fig1)

with col2:
    st.markdown('<div class="inflation-trend-text">📉 Inflation Trend</div>', unsafe_allow_html=True)
    fig2, ax2 = plt.subplots(figsize=(5, 3))
    ax2.plot(df_trends["Year"], df_trends["Inflation_Rate_percent"], marker="o")
    ax2.axvline(x=year_filter, linestyle="--")
    ax2.set_xlabel("Year")
    ax2.set_ylabel("Inflation (%)")
    ax2.set_title("Inflation Trend Over Time")
    st.pyplot(fig2)

# ------------------ Summary Statistics ------------------
# ------------------ Summary Statistics ------------------
st.markdown('<div class="summary-text">📌 Summary Statistics for Selected Year</div>', unsafe_allow_html=True)

df_full_year = df[df["Year"] == year_filter]
numeric_cols = df_full_year.select_dtypes(include="number")

if not numeric_cols.empty:
    summary = numeric_cols.describe()
    styled_summary = (
        summary.T.style
        .set_table_styles([
            {"selector": "th",
             "props": [
                 ("background-color", "#1e3a8a"),
                 ("color", "white"),
                 ("font-weight", "600"),
                 ("text-align", "center"),
                 ("padding", "6px 8px")
             ]},
            {"selector": "td",
             "props": [
                 ("background-color", "white"),
                 ("color", "#111827"),
                 ("text-align", "center"),
                 ("padding", "5px 8px")
             ]}
        ])
    )
    st.markdown('<div class="summary-card">', unsafe_allow_html=True)
    st.table(styled_summary)
    st.markdown('</div>', unsafe_allow_html=True)
else:
    st.info("No numeric data available for this year.")

# ------------------ Key Observations ------------------
fuel_last = df_year["Fuel_Price_per_L"].iloc[0]
fuel_first = df_trends["Fuel_Price_per_L"].iloc[0]
infl_last = df_year["Inflation_Rate_percent"].iloc[0]
infl_first = df_trends["Inflation_Rate_percent"].iloc[0]

st.markdown(f"""
<div class="observations-text">
📝 <b>Key Observations</b>
<p>
• Fuel price increased from <b>₹{fuel_first:.2f} → ₹{fuel_last:.2f}</b> up to selected year.<br>
• Inflation increased from <b>{infl_first:.2f}% → {infl_last:.2f}%</b>, affecting fares.<br>
• Distance remains the strongest factor influencing fare calculations.<br>
• Night rides increase fare by <b>20%</b> due to night multiplier.</p>
</div>
""", unsafe_allow_html=True)
if st.button("📊 visualization"):
    try:
        st.switch_page("pages/visualization.py")
    except Exception:
        st.warning("Navigation failed. Ensure pages/visualization.py exists.")