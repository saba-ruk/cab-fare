# pages/Data_Visualization.py
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="Fare Visualization",
    layout="wide",
    initial_sidebar_state="collapsed"  # Sidebar collapsed initially
)
st.markdown("""
<style>
div[data-testid="stPlotlyChart"] {
    border-radius: 14px;
    box-shadow: 0 6px 18px rgba(0,0,0,0.15);
    background: white;
    padding: 5px;
    margin-bottom: 20px;
}
</style>
""", unsafe_allow_html=True)

# ------------------ Load CSS ------------------
def load_css():
    css_path = Path(__file__).parent / "styling.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text()}</style>", unsafe_allow_html=True)
    else:
        st.warning("styling.css not found!")

load_css()


st.markdown('<div class="hero"><h1>🚖 Cab Fare Dashboard </h1></div>', unsafe_allow_html=True)

# ---------------- Load dataset ----------------
df = pd.read_csv("data/auto_fare_bhatkal_2015_2024.csv")

# ---------------- Fix / generate columns ----------------
if 'Date' in df.columns:
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    df['Year'] = df['Date'].dt.year
else:
    df['Year'] = 2024

if 'Auto_Fare_per_km' not in df.columns:
    df['Auto_Fare_per_km'] = df['total_fare'] / df['distance_traveled'].replace(0, 1)

if 'Luggage_Charge_INR' not in df.columns:
    df['Luggage_Charge_INR'] = 0

if 'Fuel_Price_per_L' not in df.columns:
    df['Fuel_Price_per_L'] = 100 + (df['Year'] - df['Year'].min())*5

if 'Inflation_Rate_percent' not in df.columns:
    df['Inflation_Rate_percent'] = 5 + (df['Year'] - df['Year'].min())*0.5

# ---------------- Sidebar Filters ----------------
st.sidebar.header("Filters")
years = sorted(df['Year'].unique())
selected_year = st.sidebar.selectbox("Select Year", years)
df_year = df[df['Year'] == selected_year]

# ---------------- Metric Cards ----------------
st.markdown('<h3 class="sub">Key Metrics</h3>', unsafe_allow_html=True)
metrics_col1, metrics_col2, metrics_col3, metrics_col4, metrics_col5, metrics_col6 = st.columns(6, gap="small")

total_sales = df_year['total_fare'].sum() / 1e5
metrics_col1.metric("Total Sales (₹ x1e5)", f"{total_sales:.2f}")

win_rate = 100 * len(df_year[df_year['Auto_Fare_per_km']>15]) / len(df_year)
metrics_col2.metric("High Fare Rate (%)", f"{win_rate:.2f}%")

close_rate = 100 * len(df_year[df_year['total_fare']>50]) / len(df_year)
metrics_col3.metric("Close Rate (%)", f"{close_rate:.2f}%")

avg_days = df_year['trip_duration'].mean() / 60  # approx in hours
metrics_col4.metric("Avg Hours per Trip", f"{avg_days:.2f}")

pipeline_value = df_year['total_fare'].sum() / 1e4
metrics_col5.metric("Pipeline Value (₹ x1e4)", f"{pipeline_value:.2f}")

weighted_value = (df_year['total_fare'] * (df_year['surge_applied']+1)).sum() / 1e4
metrics_col6.metric("Weighted Value (₹ x1e4)", f"{weighted_value:.2f}")

# ---------------- Charts in Grid Layout ----------------
col1, col2 = st.columns(2, gap="medium")

with col1:
    st.markdown('<h3 class="sub">Fare Trend Over Months</h3>', unsafe_allow_html=True)
    df_monthly = df_year.groupby(df_year['Date'].dt.month).agg(
        total_fare=('total_fare', 'sum'),
        avg_fare_per_km=('Auto_Fare_per_km', 'mean')
    ).reset_index()
    df_monthly.rename(columns={'Date':'Month'}, inplace=True)

    fig_fare = go.Figure()
    fig_fare.add_trace(go.Scatter(
        x=df_monthly['Month'],
        y=df_monthly['total_fare'],
        name="Total Fare",
        mode="lines+markers"
    ))
    fig_fare.add_trace(go.Scatter(
        x=df_monthly['Month'],
        y=df_monthly['avg_fare_per_km'],
        name="Avg Fare per km",
        mode="lines+markers"
    ))
    fig_fare.update_layout(yaxis_title="Fare (₹)", xaxis_title="Month", height=300)
    st.plotly_chart(fig_fare, use_container_width=True)

with col2:
    st.markdown('<h3 class="sub">Fare Distribution</h3>', unsafe_allow_html=True)
    bins = [0,5,10,15,20,25,30,50,100]
    labels = ["0-5","5-10","10-15","15-20","20-25","25-30","30-50","50+"]
    df_year['Fare_bin'] = pd.cut(df_year['Auto_Fare_per_km'], bins=bins, labels=labels, include_lowest=True)

    fare_dist = df_year['Fare_bin'].value_counts().reset_index()
    fare_dist.columns = ['Fare Range', 'Count']

    fig_pie = px.pie(
        fare_dist,
        names='Fare Range',
        values='Count',
        hole=0.4,
        title=""
    )
    fig_pie.update_layout(height=300)
    st.plotly_chart(fig_pie, use_container_width=True)

col3, col4 = st.columns(2, gap="medium")

with col3:
    st.markdown('<h3 class="sub">Fuel Price & Inflation Trend</h3>', unsafe_allow_html=True)
    df_trend = df.groupby('Year').agg(
        avg_fuel=('Fuel_Price_per_L','mean'),
        avg_inflation=('Inflation_Rate_percent','mean')
    ).reset_index()

    fig_trend = go.Figure()
    fig_trend.add_trace(go.Scatter(
        x=df_trend['Year'],
        y=df_trend['avg_fuel'],
        name='Avg Fuel Price',
        mode='lines+markers'
    ))
    fig_trend.add_trace(go.Scatter(
        x=df_trend['Year'],
        y=df_trend['avg_inflation'],
        name='Avg Inflation',
        mode='lines+markers'
    ))
    fig_trend.update_layout(yaxis_title="₹ / %", xaxis_title="Year", height=300)
    st.plotly_chart(fig_trend, use_container_width=True)

with col4:
    st.markdown('<h3 class="sub">Future Fare Projection (Next 12 Months)</h3>', unsafe_allow_html=True)

    future_months = pd.date_range(start=pd.Timestamp.today() + pd.offsets.MonthBegin(1), periods=12, freq='M')
    avg_monthly_fare = df_year['total_fare'].mean()
    projected_fare = np.linspace(avg_monthly_fare*0.9, avg_monthly_fare*1.3, 12)
    avg_deals = df_year.shape[0] / 12
    projected_deals = np.random.randint(int(avg_deals*0.8), int(avg_deals*1.2), 12)

    df_future = pd.DataFrame({
        'Month': future_months.strftime('%b %Y'),
        'Projected Fare (₹)': projected_fare,
        'Projected Deals': projected_deals
    })

    fig_proj = go.Figure()
    fig_proj.add_trace(go.Scatter(
        x=df_future['Month'],
        y=df_future['Projected Fare (₹)'],
        name='Projected Fare (₹)',
        mode='lines+markers'
    ))
    fig_proj.add_trace(go.Scatter(
        x=df_future['Month'],
        y=df_future['Projected Deals'],
        name='Projected Deals',
        mode='lines+markers'
    ))
    fig_proj.update_layout(
        yaxis_title="Fare / Deals",
        xaxis_title="Month",
        height=300,
        xaxis_tickangle=-45
    )

    st.plotly_chart(fig_proj, use_container_width=True)

# ---------------- Home Button ----------------
if st.button("📊 Home"):
    try:
        st.switch_page("./home.py")
    except Exception:
        st.warning("Navigation failed. Ensure ./home.py exists.")
