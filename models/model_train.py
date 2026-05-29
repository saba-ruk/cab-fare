import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import pickle
import warnings

warnings.filterwarnings('ignore', category=FutureWarning)

# ============================================
# Load the enriched dataset
# ============================================
df = pd.read_csv("../data/auto_fare_bhatkal_2015_2024.csv")

# ============================================
# --- REQUIRED FIXES (Data Preparation) ---
# ============================================

# FIX 1: Generate 'Year'
date_col_name = "Date"
df["Date"] = pd.to_datetime(df[date_col_name], errors="coerce")
df["Year"] = df["Date"].dt.year

# FIX 2: Generate 'Auto_Fare_per_km'
# Remove zero-distance rows (avoid division by zero)
df = df[df["distance_traveled"] > 0].copy()
df["Auto_Fare_per_km"] = df["total_fare"] / df["distance_traveled"]

# FIX 3: Generate 'Luggage_Charge_INR' if not present
if "Luggage_Charge_INR" not in df.columns:
    df["Luggage_Charge_INR"] = 0

# ============================================
# Features and target
# ============================================
X = df[
    [
        "distance_traveled",
        "trip_duration",
        "num_of_passengers",
        "surge_applied",
        "Luggage_Charge_INR",
        "Fuel_Price_per_L",
        "Inflation_Rate_percent",
        "Year",
    ]
]

y = df["Auto_Fare_per_km"]

# ============================================
# Train-test split
# ============================================
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# ============================================
# Train Random Forest Model
# ============================================
rf_model = RandomForestRegressor(
    n_estimators=50,   # Reduced to avoid large file size
    random_state=42,
    n_jobs=-1
)

rf_model.fit(X_train, y_train)

# ============================================
# Predictions
# ============================================
y_pred = rf_model.predict(X_test)

# ============================================
# Evaluation
# ============================================
mae = mean_absolute_error(y_test, y_pred)
rmse = mean_squared_error(y_test, y_pred) ** 0.5
r2 = r2_score(y_test, y_pred)

print("✅ Random Forest Model Evaluation:")
print(f"MAE: {mae:.2f}, RMSE: {rmse:.2f}, R²: {r2:.2f}")

# ============================================
# Save the model
# ============================================
try:
    with open("../data/fare_model.pkl", "wb") as f:
        pickle.dump(rf_model, f)
    print("💾 Model saved successfully as ../data/fare_model.pkl")
except FileNotFoundError:
    print("⚠️ ERROR: Could not save the model. Make sure the '../data/' folder exists.")
