# from fastapi import FastAPI
# import random
# from datetime import datetime, timedelta

# app = FastAPI(title="Mock Hospital HIS/EHR API")

# DEPARTMENTS = ["Surgery", "General_Medicine", "Emergency", "ICU"]

# @app.get("/api/occupancy/last-14-days")
# def get_historical_occupancy():
#     """
#     Simulates querying the hospital database for the last 14 days of data.
#     Returns a list of 14 dictionaries, each containing the 7 features required by the model.
#     """
#     data_timeline = []
#     today = datetime.today()

#     for i in range(14, 0, -1):
#         target_date = today - timedelta(days=i)
        
#         # Simulate the 7 features needed for our PyTorch tensor
#         daily_record = {
#             "date": target_date.strftime("%Y-%m-%d"),
#             "Surgery": random.randint(30, 50),
#             "General_Medicine": random.randint(70, 100),
#             "Emergency": random.randint(20, 40),
#             "ICU": random.randint(10, 20),
#             "day_of_week": target_date.weekday(), # Feature 5
#             "month": target_date.month,           # Feature 6
#             "scheduled_procedures": random.randint(5, 15) # Feature 7
#         }
#         data_timeline.append(daily_record)

#     return {"status": "success", "days_returned": 14, "data": data_timeline}

# # To run: uvicorn mock_hospital_api:app --port 8000 --reload
from fastapi import FastAPI
import json
import os
import time

app = FastAPI(title="Mock Hospital HIS/EHR API")

@app.get("/api/occupancy/last-14-days")
def get_historical_occupancy():
    #file_path = r'sim_db\barts_100_day_wave.json'
    #file_path = r'sim_db\barts_calm_scenario.json'
    file_path = r'sim_db\barts_surge_scenario.json'
    if not os.path.exists(file_path):
        return {"status": "error", "detail": "Database file not found."}
        
    with open(file_path, 'r') as f:
        full_db = json.load(f)
        
    # THE MAGIC TRICK: Slide the window forward by 1 day every 10 seconds
    # This creates a continuous loop through the 100 days of data
    shift_index = int(time.time() / 10) % (len(full_db) - 14)
    
    # Grab the 14-day slice based on the current time
    sliding_window = full_db[shift_index : shift_index + 14]

    return {"status": "success", "days_returned": len(sliding_window), "data": sliding_window}