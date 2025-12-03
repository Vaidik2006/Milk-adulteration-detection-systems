from flask import Flask, render_template_string
import random
import joblib
import pandas as pd
import numpy as np

app = Flask(__name__)

# -------------------------------------------
# LOAD ML MODEL + SCALER
# -------------------------------------------
model = joblib.load("rf_clean70.pkl")              # <-- use RF or SVM
scaler = joblib.load("rf_clean70_scaler.pkl")

# -------------------------------------------
# PREDICTION FUNCTION
# -------------------------------------------
def predict_sample(pH, turb, tds, temp):
    x = pd.DataFrame([[pH, turb, tds, temp]], columns=["pH", "turb", "tds", "temp"])
    x_scaled = scaler.transform(x)
    pred = model.predict(x_scaled)[0]
    return pred

# -------------------------------------------
# HTML TEMPLATE WITH DYNAMIC COLORED CARDS
# -------------------------------------------
html_template = """
<!DOCTYPE html>
<html>
<head>
    <title>Milk Sensor Live Dashboard</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600&display=swap" rel="stylesheet">

    <style>
        body {
            font-family: 'Poppins', sans-serif;
            background: #eef2f3;
            padding: 0;
            margin: 0;
        }

        /* HEADER */
        .header {
            background: linear-gradient(90deg, #005bea, #00c6fb);
            padding: 25px;
            text-align: center;
            color: white;
            font-size: 32px;
            font-weight: 600;
            margin-bottom: 30px;
            box-shadow: 0 3px 10px rgba(0,0,0,0.2);
        }

        /* CARD LAYOUT */
        .container {
            display: flex;
            justify-content: center;
            gap: 25px;
            margin-bottom: 35px;
            flex-wrap: wrap;
        }

        .card {
            width: 200px;
            padding: 24px;
            border-radius: 16px;
            color: white;
            text-align: center;
            font-size: 22px;
            font-weight: 600;
            box-shadow: 0px 4px 15px rgba(0,0,0,0.2);
            transition: transform 0.2s ease;
        }

        .card:hover {
            transform: scale(1.05);
        }

        /* PREDICTION BOX */
        .result {
            background: #1c1c1c;
            color: #00eaff;
            padding: 25px;
            border-radius: 14px;
            max-width: 600px;
            margin: 0 auto 30px auto;
            text-align: center;
            font-size: 26px;
            font-weight: 600;
            box-shadow: 0 3px 10px rgba(0,0,0,0.3);
        }

        /* SUMMARY SECTION */
        .summary {
            background: white;
            padding: 25px;
            border-radius: 14px;
            max-width: 750px;
            margin: 0 auto 40px auto;
            font-size: 18px;
            line-height: 1.7;
            box-shadow: 0 3px 12px rgba(0,0,0,0.15);
        }

        .summary h3 {
            margin-top: 0;
            font-weight: 600;
            font-size: 22px;
        }
    </style>
</head>
<body>

<div class="header">Milk Adulteration Live Sensor Dashboard</div>

<div class="container">
    <div class="card" style="background: {{ pH_color }}">pH<br>{{ pH }}</div>
    <div class="card" style="background: {{ turb_color }}">Turbidity<br>{{ turb }}</div>
    <div class="card" style="background: {{ tds_color }}">TDS<br>{{ tds }}</div>
    <div class="card" style="background: {{ temp_color }}">Temp<br>{{ temp }}°C</div>
</div>

<div class="result">
    Predicted Adulterant: {{ prediction }}
</div>

<div class="summary">
    <h3>Summary & Safety Assessment</h3>
    <p>{{ summary }}</p>
</div>

</body>
</html>
"""

# -------------------------------------------
# COLOR LOGIC BASED ON RANGE
# -------------------------------------------
def get_color(value, min_val, max_val):
    if value < min_val:
        return "orange"  # low warning
    elif value > max_val:
        return "red"      # high danger
    else:
        return "green"    # safe

# -------------------------------------------
# SUMMARY GENERATOR
# -------------------------------------------
def generate_summary(pH, turb, tds, temp):
    text = []

    if pH < 6.5:
        text.append("pH is lower than normal — possible acidic contamination.")
    elif pH > 7.2:
        text.append("pH is too high — could indicate detergent or chemical adulteration.")

    if turb > 1200:
        text.append("High turbidity — indicates presence of starch or dissolved solids.")

    if tds > 1000:
        text.append("Very high TDS — possible urea or detergent mixing.")

    if temp > 30:
        text.append("Milk temperature is high — risk of spoilage.")

    if not text:
        return "Milk parameters are within ideal range. No harmful adulteration detected."
    else:
        return "<br>".join(text)

# -------------------------------------------
# MAIN ROUTE
# -------------------------------------------
@app.route('/')
def index():
    # Simulating live sensor values for now
    pH = round(random.uniform(6.2, 7.4), 2)
    turb = round(random.uniform(400, 1200), 2)
    tds = round(random.uniform(300, 1000), 2)
    temp = round(random.uniform(20, 35), 2)

    # ML prediction
    prediction = predict_sample(pH, turb, tds, temp)

    summary = generate_summary(pH, turb, tds, temp)

    return render_template_string(
        html_template,
        pH=pH,
        turb=turb,
        tds=tds,
        temp=temp,
        pH_color=get_color(pH, 6.5, 7.2),
        turb_color=get_color(turb, 500, 1200),
        tds_color=get_color(tds, 400, 1000),
        temp_color=get_color(temp, 22, 30),
        summary=summary,
        prediction=prediction
    )

if __name__ == '__main__':
    app.run(debug=True)
