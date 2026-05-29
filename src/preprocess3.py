from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler

def create_preprocess_pipeline():

    numeric_features = [
        "distance_traveled",
        "trip_duration",
        "num_of_passengers",
        "surge_applied",
        "Luggage_Charge_INR",
        "Fuel_Price_per_L",
        "Inflation_Rate_percent",
        "Year",
    ]

    preprocess = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numeric_features)
        ]
    )

    return preprocess

