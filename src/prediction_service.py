# prediction_service.py

import joblib
import pandas as pd

try:
    model = joblib.load("data/fare_model.pkl")
except:
    try:
        model = joblib.load("models/fare_model.pkl")
    except:
        model = None

def predict_per_km_from_dynamic(fuel, inflation, luggage):
    if model is None:
        return 10 + fuel*0.05 + inflation*0.1 + luggage*0.01

    try:
        return float(model.predict([[fuel, inflation, luggage]])[0])
    except:
        return 10 + fuel*0.05 + inflation*0.1 + luggage*0.01
