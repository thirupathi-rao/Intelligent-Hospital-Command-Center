import json
import math
import random
from datetime import datetime, timedelta

def generate_surge_scenario():
    history = []
    base_date = datetime.today() - timedelta(days=100)
    
    for i in range(100):
        current_date = base_date + timedelta(days=i)
        
        # Days 0 to 80: Normal hospital operations (70% - 85% capacity)
        if i < 80:
            wave = math.sin(i * (math.pi * 2 / 14))
            multiplier = 0.92 + (0.05 * wave) + random.uniform(-0.02, 0.02)
            scheduled = int(12 * multiplier)
            
        # Days 81 to 100: The Crisis Surge (Ramps up to 95% - 105% capacity)
        else:
            days_into_surge = i - 80
            # Rapidly scales up by 1.5% every day during the crisis
            multiplier = 0.98 + (days_into_surge * 0.015) + random.uniform(-0.02, 0.03)
            # Hospital cancels scheduled procedures during a crisis to make room
            scheduled = max(0, 12 - days_into_surge) 
        
        day_data = {
            "date": current_date.strftime("%Y-%m-%d"),
            "Surgery": int(150 * multiplier),
            "General_Medicine": int(336 * multiplier),
            "Emergency": int(93 * multiplier),
            "ICU": int(61 * multiplier),
            "day_of_week": current_date.weekday(),
            "month": current_date.month,
            "scheduled_procedures": scheduled
        }
        history.append(day_data)
        
    with open(r'sim_db\barts_surge_scenario.json', 'w') as f:
        json.dump(history, f, indent=4)
        
    print("🚨 Created barts_surge_scenario.json (High-Capacity Crisis Scenario).")

generate_surge_scenario()