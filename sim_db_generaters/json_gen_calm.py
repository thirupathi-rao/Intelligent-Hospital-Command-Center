import json
import math
import random
from datetime import datetime, timedelta

def generate_calm_scenario():
    history = []
    base_date = datetime.today() - timedelta(days=100)
    
    for i in range(100):
        current_date = base_date + timedelta(days=i)
        
        # A very gentle wave oscillating between ~60% and ~70% capacity
        wave = math.sin(i * (math.pi * 2 / 14)) # Slower, 14-day cycle
        multiplier = 0.5 + (0.05 * wave) + random.uniform(-0.02, 0.02)
        
        day_data = {
            "date": current_date.strftime("%Y-%m-%d"),
            "Surgery": int(150 * multiplier),
            "General_Medicine": int(336 * multiplier),
            "Emergency": int(93 * multiplier),
            "ICU": int(61 * multiplier),
            "day_of_week": current_date.weekday(),
            "month": current_date.month,
            "scheduled_procedures": int(10 * multiplier) # Fewer surgeries during calm weeks
        }
        history.append(day_data)
        
    with open(r'sim_db\barts_calm_scenario.json', 'w') as f:
        json.dump(history, f, indent=4)
        
    print("✅ Created barts_calm_scenario.json (Low Capacity Scenario).")

generate_calm_scenario()