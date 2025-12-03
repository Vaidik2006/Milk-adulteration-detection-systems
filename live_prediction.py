import subprocess
import joblib
import numpy as np

# -----------------------------
# LOAD MODEL + SCALER
# -----------------------------
model = joblib.load("rf_clean70.pkl")     # or svm_clean70.pkl
scaler = joblib.load("rf_clean70_scaler.pkl")

# -----------------------------
# PREDICTION FUNCTION
# -----------------------------
def predict_sample(pH, turb, tds, temp):
    import pandas as pd
    x = pd.DataFrame([[pH, turb, tds, temp]], columns=["pH", "turb", "tds", "temp"])
    x_scaled = scaler.transform(x)
    pred = model.predict(x_scaled)[0]
    return pred

# -----------------------------
# START SENSOR SIMULATOR
# -----------------------------
process = subprocess.Popen(
    ["python", "sensor_simulator.py"],
    stdout=subprocess.PIPE,
    text=True
)

print("Listening to live sensor stream...\n")

# -----------------------------
# READ STREAM CONTINUOUSLY
# -----------------------------
while True:
    line = process.stdout.readline().strip()
    if line:
        pH, turb, tds, temp = map(float, line.split(","))
        print(f"Incoming: pH={pH}, turb={turb}, tds={tds}, temp={temp}")

        result = predict_sample(pH, turb, tds, temp)
        print(f"🧪 Prediction → {result}")
        print("-------------------------------------")
