from fastapi import FastAPI, HTTPException
import httpx
import torch
import torch.nn as nn
import numpy as np
from langchain_ollama import ChatOllama
from langchain_google_genai import ChatGoogleGenerativeAI
app = FastAPI(title="BH4 AI Inference Engine")

from model import HospitalDemandForecaster

# Initialize matching the parameters from training
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model = HospitalDemandForecaster(input_size=7, hidden_size=64, num_layers=2, num_departments=4, forecast_horizon=3, dropout=0.2)
model.load_state_dict(torch.load(r'models\model_synthetic_alpha.pth', map_location=device))
model.eval() # Ensure it's in evaluation mode
model.to(device)
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
import os
import json
from dotenv import load_dotenv
load_dotenv()

os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")

# ... [Keep all your existing PyTorch Model definition and initialization here] ...

DEPARTMENTS = ["Surgery", "General_Medicine", "Emergency", "ICU"]
MAX_CAPACITIES = {
    "Surgery": 150, 
    "General_Medicine": 336, 
    "Emergency": 93, 
    "ICU": 61
}
HOSPITAL_API_URL = "http://localhost:8000/api/occupancy/last-14-days"

# --- New Agent Logic in the Backend ---
def analyze_bottlenecks(forecast_dict):
    bottlenecks = []
    for day, depts in forecast_dict.items():
        for dept_name, predicted_beds in depts.items():
            limit = MAX_CAPACITIES[dept_name]
            if predicted_beds >= (limit * 0.90):
                bottlenecks.append(f"{dept_name.replace('_', ' ')} on {day.replace('_', ' ')}: {predicted_beds}/{limit} beds")
    return bottlenecks



def get_staffing_agent_response(bottlenecks):
    if not bottlenecks:
        return {"status": "Safe", "reallocations": []}
    
#     llm = ChatOllama(
#     model="llama3.1:8b",
#     temperature=0.1,
#     num_gpu=0  # This forces the model to load into System RAM, not VRAM
# )
    #llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.1)
    #llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.1)
    llm = ChatOllama(model="llama3.2:3b", temperature=0.1)
    system_prompt = """
    You are the Chief Nursing Officer AI for Barts Health NHS Trust. 
    Review the upcoming bed bottlenecks and recommend shift reallocations. 
    
    CURRENT STAFFING ROSTER (Total Nurses: 140)
    - Surgery: 35
    - General Medicine: 60
    - Emergency: 25
    - ICU: 20
    
    RULES:
    1. You MUST output your response in valid JSON format.
    2. Do not include any text outside of the JSON object.
    
    JSON SCHEMA:
    {
      "status": "Critical Intervention Required",
      "reallocations": [
        {
          "from_dept": "Department Name",
          "to_dept": "Department Name",
          "nurses_moved": 3,
          "reason": "Brief, data-driven explanation of why this specific move is necessary."
        }
      ]
    }
    """
    
    user_prompt = f"Projected Bottlenecks:\n{chr(10).join(bottlenecks)}"
    
    response = llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)])
    
    # Parse the text response into a Python dictionary
    try:
        # Sometimes LLMs wrap JSON in markdown blocks (```json ... ```)
        clean_text = response.content.replace("```json", "").replace("```", "").strip()
        return json.loads(clean_text)
    except json.JSONDecodeError:
        return {"status": "Error", "reallocations": [], "raw_text": response.content}

# --- The Updated Endpoint ---
@app.get("/api/forecast")
async def generate_forecast():
    # 1. Fetch from mock DB
    async with httpx.AsyncClient() as client:
        response = await client.get(HOSPITAL_API_URL)
        hospital_data = response.json()["data"]

    # Step 2: Scale data down using BARTS HEALTH maximums
    tensor_data = [[
        d["Surgery"] / 150.0,             # CHANGED from 50.0
        d["General_Medicine"] / 336.0,    # CHANGED from 100.0
        d["Emergency"] / 93.0,            # CHANGED from 40.0
        d["ICU"] / 61.0,                  # CHANGED from 20.0
        d["day_of_week"] / 6.0, 
        d["month"] / 12.0, 
        d["scheduled_procedures"] / 15.0
    ] for d in hospital_data]
    tensor_x = torch.tensor(tensor_data, dtype=torch.float32).unsqueeze(0).to(device)

    # 3. Run PyTorch Inference
    with torch.no_grad():
        forecast_array = model(tensor_x).squeeze(0).cpu().numpy()
    
    # Step 4: Format Predictions and Apply Guardrails
    forecast_dict = {}
    for day_idx in range(3):
        day_label = f"Day_{day_idx + 1}"
        forecast_dict[day_label] = {}
        for dept_idx, dept_name in enumerate(DEPARTMENTS):
            
            # The model's raw output (e.g., 4.19)
            raw_val = forecast_array[day_idx][dept_idx]
            
            # THE GUARDRAIL: Force the decimal to stay between 0.50 (50% full) and 1.10 (110% full)
            # This prevents the 400% capacity explosions caused by Data Drift.
            #safe_decimal = max(0.50, min(raw_val, 1.10))
            
            # Because we divided by (MAX * 1.5) earlier, we multiply by (MAX * 1.5) to restore it
            actual_beds = raw_val * (MAX_CAPACITIES[dept_name] * 1.5)
            
            forecast_dict[day_label][dept_name] = int(round(actual_beds, 1))
            # Multiply by the Barts capacities using the safe decimal
            # actual_beds = safe_decimal * MAX_CAPACITIES[dept_name]
            # #forecast_dict[day_label][dept_name] = int(actual_beds)
            # forecast_dict[day_label][dept_name] = float(round(actual_beds, 1))
    # 5. Run the AI Agent workflow entirely on the server
    bottlenecks = analyze_bottlenecks(forecast_dict)
    staffing_strategy = get_staffing_agent_response(bottlenecks)

    # 6. Return the ultimate, completed JSON
    return {
        "status": "success",
        "predictions": forecast_dict,
        "alerts": bottlenecks,
        "staffing_recommendation": staffing_strategy
    }
