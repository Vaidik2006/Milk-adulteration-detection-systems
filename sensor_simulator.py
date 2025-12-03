import time
import random
import json
import os

# File where we will store the latest reading
DATA_FILE = "sensor_data.json"

# --- CONFIGURATION ---
PURE_MILK_BASE = {
    "ph": 6.7,
    "conductivity": 5.0,  # mS/cm
    "turbidity": 450,     # NTU
    "temperature": 25.0   # Celsius
}

SENSOR_NOISE = 0.05

# --- SIMULATION LOGIC ---
def get_reading(mode):
    reading = {}
    
    # Base noise
    for key, value in PURE_MILK_BASE.items():
        noise = value * SENSOR_NOISE * random.uniform(-1, 1)
        reading[key] = round(value + noise, 2)
    
    # Apply adulteration effects
    if mode == "water":
        reading['conductivity'] *= random.uniform(0.6, 0.8) 
        reading['turbidity'] *= random.uniform(0.7, 0.9)
        reading['adulterant'] = 'Water'
    elif mode == "urea":
        reading['ph'] += random.uniform(0.3, 0.6)
        reading['conductivity'] *= random.uniform(1.1, 1.3)
        reading['adulterant'] = 'Urea'
    else:
        reading['adulterant'] = 'None (Pure)'
        
    reading['timestamp'] = time.time()
    return reading

# --- MAIN LOOP ---
if __name__ == "__main__":
    print(f"Simulator running... Writing to {DATA_FILE}")
    
    modes = ["pure", "water", "urea"]
    current_mode_index = 0
    last_switch = time.time()
    
    try:
        while True:
            # Switch modes every 15 seconds
            if time.time() - last_switch > 15:
                current_mode_index = (current_mode_index + 1) % len(modes)
                last_switch = time.time()
                print(f"--- Switching to: {modes[current_mode_index]} ---")

            # Generate data
            data = get_reading(modes[current_mode_index])
            
            # Save to file (This acts as our Database)
            with open(DATA_FILE, 'w') as f:
                json.dump(data, f)
            
            print(f"Saved: {data}")
            time.sleep(10)
            
    except KeyboardInterrupt:
        print("Stopped.")