import streamlit as st

st.set_page_config(
    page_title="Auto Fare Prediction Home",
    layout="wide",
    initial_sidebar_state="collapsed"  # Sidebar collapsed initially
)

# -------------------- Load External CSS --------------------
def load_css():
    try:
        with open("style.css") as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    except FileNotFoundError:
        st.markdown("""
        <style>
        header, footer, .css-18e3th9 { visibility: hidden; height: 0; padding: 0; margin: 0; }
        .stApp { background-color: #FFA500; color: #fff; }
        </style>
        """, unsafe_allow_html=True)

load_css()

# -------------------- Hero Section --------------------
st.markdown("""
<div class="hero">
    <h1>🚖 Cab Fare Prediction</h1>
    <p>Smart fare estimation based on distance, passengers & travel day</p>
</div>
""", unsafe_allow_html=True)

# -------------------- Button --------------------
# Simple container for the button
st.markdown('<div class="button-container">', unsafe_allow_html=True)

clicked = st.button("🚖 ⚡ Predict Your Fare", 
                   type="primary", 
                   use_container_width=False,
                   key="main_nav_button")

if clicked:
    st.switch_page("pages/fare_prediction.py")

st.markdown('</div>', unsafe_allow_html=True)