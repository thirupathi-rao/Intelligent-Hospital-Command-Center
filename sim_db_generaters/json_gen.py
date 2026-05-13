import json
import math
import random
from datetime import datetime, timedelta

def generate_wave_history():
    history = []
    base_date = datetime.today() - timedelta(days=100)
    
    for i in range(100):
        current_date = base_date + timedelta(days=i)
        
        # Creates a smooth wave that peaks every 7 days, plus a tiny bit of random noise
        # This keeps the capacities undulating between roughly 75% and 100%
        wave = math.sin(i * (math.pi * 2 / 7))
        multiplier = 0.85 + (0.10 * wave) + random.uniform(-0.04, 0.04)
        
        day_data = {
            "date": current_date.strftime("%Y-%m-%d"),
            "Surgery": int(150 * multiplier),
            "General_Medicine": int(336 * multiplier),
            "Emergency": int(93 * multiplier),
            "ICU": int(61 * multiplier),
            "day_of_week": current_date.weekday(),
            "month": current_date.month,
            "scheduled_procedures": int(15 * multiplier)
        }
        history.append(day_data)
        
    with open(r'sim_db\barts_100_day_wave.json', 'w') as f:
        json.dump(history, f, indent=4)
        
    print("✅ Created barts_100_day_wave.json with natural ups and downs.")

generate_wave_history()