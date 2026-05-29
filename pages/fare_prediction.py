import streamlit as st
import pandas as pd
import pickle
import requests
import folium
from streamlit_folium import st_folium
from datetime import datetime
import math
import streamlit as st
from pathlib import Path

# ---------------- Load model & dataset ----------------
st.set_page_config(
    page_title="Fare Prediction",
    layout="wide",
    initial_sidebar_state="collapsed"  # Sidebar collapsed initially
)
def load_css():
    css_path = Path(__file__).parent / "styless.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text()}</style>", unsafe_allow_html=True)
    else:
        st.warning("styless.css not found!")

load_css()
st.markdown(
    """
    <div class="hero"><h1>
        🚖 Cab Fare Calculator – Bhatkal</h1>
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown("""
<style>
/* TARGET ONLY FORM SUBMIT BUTTON */
div[data-testid="stFormSubmitButton"] > button {
    background: linear-gradient(135deg, #1e90ff 0%, #4169e1 100%) !important;
    color: white !important;
    font-size: 18px !important;
    font-weight: 700 !important;
    padding: 14px 36px !important;
    border-radius: 50px !important;
    border: none !important;
    box-shadow: 0 8px 20px rgba(0,0,0,0.25) !important;
    cursor: pointer !important;
    display: block !important;
    margin: 20px auto 0 auto !important;
}

/* Hover */
div[data-testid="stFormSubmitButton"] > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 25px rgba(0,0,0,0.35);
}

/* Keep input text white */
input {
    color: white !important;
}
</style>
""", unsafe_allow_html=True)

try:
    model = pickle.load(open("data/fare_model.pkl", "rb"))
except Exception as e:
    st.error(f"Error loading model: {e}")
    st.stop()

try:
    df = pd.read_csv("data/auto_fare_bhatkal_2015_2024.csv")
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

latest_fuel_price = df['Fuel_Price_per_L'].iloc[-1] if 'Fuel_Price_per_L' in df else 100.0
latest_inflation = df['Inflation_Rate_percent'].iloc[-1] if 'Inflation_Rate_percent' in df else 6.0
current_year = datetime.now().year

default_map = folium.Map(location=[13.9850, 74.5200], zoom_start=12)

# ---------------- Session state ----------------
for key in ["start_c", "end_c", "route_coords", "distance_km", "duration_min", "start", "end"]:
    if key not in st.session_state:
        st.session_state[key] = None

# ---------------- Haversine distance fallback ----------------
def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371  # km
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

# ---------------- Working geocode & routing ----------------
API_KEY = "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6ImQ3ZjQ0ZDg5NzU0OWM5NWUzMzFmNGM5ZjE5NjU5YTQwZjc0OWM5MjYwNzE3ZmYwNmViYWM3MzA5IiwiaCI6Im11cm11cjY0In0="

def geocode(location):
    try:
        resp = requests.get(
            f"https://api.openrouteservice.org/geocode/search?api_key={API_KEY}&text={location}"
        ).json()
        coords = resp['features'][0]['geometry']['coordinates']  # [lon, lat]
        return [coords[1], coords[0]]  # return [lat, lon]
    except:
        return None

def get_route(start, end):
    try:
        resp = requests.get(
            f"https://api.openrouteservice.org/v2/directions/driving-car?api_key={API_KEY}&start={start[1]},{start[0]}&end={end[1]},{end[0]}"
        ).json()
        seg = resp['features'][0]['properties']['segments'][0]
        distance = round(seg['distance']/1000, 2)
        duration = round(seg['duration']/60, 1)
        coords = [[c[1], c[0]] for c in resp['features'][0]['geometry']['coordinates']]
        return distance, duration, coords
    except:
        # fallback to straight line
        distance = haversine_distance(start[0], start[1], end[0], end[1])
        duration = distance / 40 * 60  # assume 40 km/h
        return round(distance,2), round(duration,1), [start, end]

# ---------------- Sidebar ----------------
with st.sidebar:
    st.header("Economic Factors Used")
    st.metric("Latest Fuel Price (₹/L)", f"₹{latest_fuel_price:.2f}")
    st.metric("Latest Inflation Rate (%)", f"{latest_inflation:.2f}%")

# ---------------- Input form ----------------
with st.form("route_form"):
    start_input = st.text_input("🟢 Starting Point", placeholder="Bangalore, Karnataka", value=st.session_state.start or "")
    via_input = st.text_input("🟡 Via Points (optional)", placeholder="Mysore, Karnataka")
    end_input = st.text_input("🔴 Destination Point", placeholder="Mumbai, Maharashtra", value=st.session_state.end or "")
    submit = st.form_submit_button("💼 Check Route")

if submit:
    if not start_input or not end_input:
        st.warning("⚠️ Enter both start and destination locations.")
    else:
        start_c = geocode(start_input)
        end_c = geocode(end_input)
        
        # Geocode via points
        via_points = []
        if via_input:
            via_list = [v.strip() for v in via_input.split(",")]
            for v in via_list:
                coords = geocode(v)
                if coords:
                    via_points.append(coords)
        
        if not start_c or not end_c:
            st.error("⚠️ Invalid start or end location. Try full city+state names.")
        else:
            # Build full route including via points
            full_coords = [start_c] + via_points + [end_c]
            
            # Compute distance/duration cumulatively
            total_distance = 0
            total_duration = 0
            route_coords = []
            for i in range(len(full_coords)-1):
                d, dur, segment_coords = get_route(full_coords[i], full_coords[i+1])
                total_distance += d
                total_duration += dur
                # Avoid duplicate points in polyline
                if i > 0:
                    segment_coords = segment_coords[1:]
                route_coords.extend(segment_coords)
            
            st.session_state.start_c = start_c
            st.session_state.end_c = end_c
            st.session_state.route_coords = route_coords
            st.session_state.distance_km = round(total_distance, 2)
            st.session_state.duration_min = round(total_duration, 1)
            st.session_state.start = start_input
            st.session_state.end = end_input


# ---------------- Display route ----------------
if st.session_state.distance_km and st.session_state.duration_min:
    st.info(f"🟢 Start: **{st.session_state.start}**  ➡️ 🔴 End: **{st.session_state.end}**")
    st.success(f"📏 Distance: {st.session_state.distance_km} km | 🕒 Duration: {st.session_state.duration_min} min")

# ---------------- Map ----------------
if st.session_state.route_coords:
    m = folium.Map(location=st.session_state.start_c, zoom_start=12)
    folium.PolyLine(st.session_state.route_coords, color="blue", weight=5).add_to(m)
    folium.Marker(st.session_state.start_c, icon=folium.Icon(color="green"), popup=st.session_state.start).add_to(m)
    folium.Marker(st.session_state.end_c, icon=folium.Icon(color="red"), popup=st.session_state.end).add_to(m)
    m.fit_bounds([st.session_state.start_c, st.session_state.end_c])
    st_folium(m, width="100%", height=400)
else:
    st_folium(default_map, width="100%", height=400)
# ---------------- Trip Details ----------------
col1, col2 = st.columns(2)

with col1:
    num_passengers = st.number_input("👥 Number of Passengers", min_value=1, value=1, step=1)

with col2:
    travel_time = st.radio(
        "Travel time",
        ["Day", "Night"],
        horizontal=True,   # ✅ makes them side by side
        key="travel_time"
    )
    night_multiplier = 1.2 if travel_time == "Night" else 1.0


# ---------------- Travel Date ----------------
if "travel_date" not in st.session_state:
    st.session_state["travel_date"] = datetime.today()

travel_date = st.date_input(
    "📅 Select Travel Date",
    value=st.session_state["travel_date"]
)
st.session_state["travel_date"] = travel_date

# Weekday/weekend fare modifier
fare_modifier = 20 if st.session_state["travel_date"].weekday() >= 5 else -10

# ---------------- Fare prediction function ----------------
def predict_fare(distance_traveled, trip_duration, num_of_passengers,
                 surge_applied, fuel_price, inflation_rate, current_year, fare_modifier):

    input_data = pd.DataFrame([[distance_traveled, trip_duration, num_of_passengers,
                                surge_applied, 0,   # Luggage_Charge_INR placeholder
                                fuel_price, inflation_rate, current_year]],
        columns=["distance_traveled", "trip_duration", "num_of_passengers",
                 "surge_applied", "Luggage_Charge_INR",
                 "Fuel_Price_per_L", "Inflation_Rate_percent", "Year"])
    
    rate = model.predict(input_data)[0]
    total = rate * distance_traveled + fare_modifier
    return rate, total

# ---------------- Predict button ----------------
if st.button("💰 Predict Total Fare"):
    if not st.session_state.distance_km:
        st.warning("⚠️ Enter route first.")
    else:
        rate, total_fare = predict_fare(
            st.session_state.distance_km,
            st.session_state.duration_min * 60,
            num_passengers,
            night_multiplier,
            latest_fuel_price,
            latest_inflation,
            current_year,
            fare_modifier
        )
        # Save to session_state for breakdown
        st.session_state["rate"] = rate
        st.session_state["total_fare"] = total_fare
        st.session_state["num_passengers"] = num_passengers

# ---------------- Fare Breakdown ----------------
if st.session_state.get("total_fare"):
    st.markdown("### 🧾 Fare Breakdown")
    st.write(f"**Travel Date:** {st.session_state['travel_date'].strftime('%A, %d %b %Y')}")
    st.write(f"**Day Type:** {'Weekend (Extra Fare Applied)' if fare_modifier > 0 else 'Weekday (Discount Applied)'}")
    st.write(f"**Per-Km Rate from Model:** ₹{st.session_state['rate']:.2f}")
    st.write(f"**Distance Travelled:** {st.session_state.distance_km} km")
    st.write(f"**Distance Fare:** ₹{st.session_state['rate'] * st.session_state.distance_km:.2f}")
    st.write(f"**Night/Surge Multiplier Applied:** ×{night_multiplier}")
    st.write(f"**Fuel Price Used:** ₹{latest_fuel_price}")
    st.write(f"**Inflation Rate Used:** {latest_inflation}%")
    st.write(f"**Number of Passengers:** {st.session_state['num_passengers']}")
    st.write(f"**Fare per Person:** ₹{st.session_state['total_fare'] / st.session_state['num_passengers']:.2f}")

# ---------------- Navigation ----------------
if st.button("📊 Know More"):
    try:
        st.switch_page("pages/insights.py")
    except Exception:
        st.warning("Navigation failed. Ensure pages/insights.py exists.")

