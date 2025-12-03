import streamlit as st
import pandas as pd
import json
import time
import os

# Configuration
DATA_FILE = "sensor_data.json"

st.set_page_config(page_title="Milk Quality Monitor", layout="wide")

st.title("🥛 IoT Milk Adulteration Detection System")

# Create placeholders for live updates
col1, col2, col3, col4 = st.columns(4)
with col1:
    ph_metric = st.empty()
with col2:
    cond_metric = st.empty()
with col3:
    turb_metric = st.empty()
with col4:
    status_metric = st.empty()

st.subheader("Live Sensor Data")
chart_placeholder = st.empty()

# Initialize a dataframe to store history for the chart
if 'history' not in st.session_state:
    st.session_state['history'] = pd.DataFrame(columns=['timestamp', 'ph', 'conductivity', 'turbidity'])

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r') as f:
                return json.load(f)
        except:
            return None
    return None

# Auto-refresh loop
while True:
    data = load_data()
    
    if data:
        # Update Big Numbers
        ph_metric.metric("pH Level", data['ph'])
        cond_metric.metric("Conductivity", f"{data['conductivity']} mS/cm")
        turb_metric.metric("Turbidity", f"{data['turbidity']} NTU")
        
        # Status Logic
        status = data['adulterant']
        if status == "None (Pure)":
            status_metric.success(f"Status: {status}")
        else:
            status_metric.error(f"Status: {status} DETECTED!")

        # Update Chart History
        new_row = {
            'timestamp': pd.to_datetime(data['timestamp'], unit='s'),
            'ph': data['ph'],
            'conductivity': data['conductivity'],
            'turbidity': data['turbidity']
        }
        
        # Add new row and keep only last 50 readings
        st.session_state['history'] = pd.concat([st.session_state['history'], pd.DataFrame([new_row])], ignore_index=True).tail(50)
        
        # Draw the line chart
        chart_placeholder.line_chart(st.session_state['history'].set_index('timestamp'))
    
    # Wait 2 seconds before refreshing
    time.sleep(2)