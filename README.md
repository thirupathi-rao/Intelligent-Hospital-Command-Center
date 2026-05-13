BH4: Intelligent Hospital Command Center

--> Executive Summary
The BH4 Live Command Center is a full-stack, AI-driven microservice architecture designed to solve hospital bed shortages and staffing misallocations. By combining deep learning (PyTorch) for predictive time-series forecasting with Generative AI (Groq/Llama-3.3) for semantic reasoning, this system anticipates multi-departmental bottlenecks 24 to 72 hours in advance and automatically generates explainable, data-driven nursing shift reallocations.

--> System Architecture
The project is decoupled into three distinct microservices to ensure security, scalability, and performance.

1. Mock HIS/EHR Database API (Port 8000)
Function: Simulates the hospital's live electronic health record (EHR) system.

Mechanism: Uses a time-based sliding window to read continuous 100-day synthetic hospital flow scenarios, serving the most recent 14-day history.

Tech: FastAPI, Uvicorn, Python time and json libraries.

2. AI Inference Engine (Port 8001)
Function: The core processing backend. Acts as the bridge between raw data, mathematical forecasting, and generative reasoning.

Deep Learning Layer: Ingests the 14-day history, scales the data, and runs it through the PyTorch LSTM to generate a 3-day future capacity forecast.

Agentic Layer: Analyzes the PyTorch output. If capacity breaches the 90% threshold, it triggers a LangChain/Groq agent (acting as the Chief Nursing Officer) to format a structured JSON reallocation strategy.

Tech: FastAPI, PyTorch, LangChain, Groq API (Llama-3.3-70B).

3. Streamlit Command Center (Port 8501)
Function: The "Dumb UI" frontend. Contains no sensitive business logic or API keys.

Features: * Real-time telemetry monitoring with auto-refresh (streamlit-autorefresh).

Plotly-powered interactive capacity trendlines.

Dynamic, auto-generating UI cards displaying the AI Agent's recommended nurse movements and "Explainable AI" dropdowns.

Tech: Streamlit, Pandas, Plotly Express.

--> Machine Learning Pipeline
1. Deep Learning Model (LSTM)
Architecture: Long Short-Term Memory (LSTM) network designed specifically to capture weekly seasonality and rapid surge momentum.

Inputs: 7 Features (4 Departments + Day of Week + Month + Scheduled Procedures).

Outputs: 3-Day Forecast for 4 distinct departments (12 output nodes).

Techniques Used:

Dropout (0.2): Implemented within the LSTM to prevent memorization and overfitting.

Strict Chronological Splitting: Training, validation, and testing sets were strictly isolated by time to prevent data leakage.

Percentage Scaling: All training inputs were normalized to 0.0 - 1.0 allowing the model to generalize across any hospital size (preventing Data Drift).

2. Data Engineering & Augmentation
ETL Pipeline: Raw Kaggle patient logs were pivoted into continuous daily matrices using Pandas.

Synthetic Augmentation: To prevent overfitting, the training data was doubled using Gaussian Noise Injection (altering historical records by +/- 5% to create alternate parallel timelines).

Scenario Generation: Used math.sin() algorithms to generate realistic 100-day "Live Demo" scenarios (e.g., barts_calm_scenario.json and barts_surge_scenario.json).

 -- > Setup & Installation Guide
Prerequisites
Python 3.10 or higher.

A free Groq API Key (for the Llama-3.3 agent).

1. Environment Setup
Clone the repository and install the required dependencies:

Bash
pip install torch pandas numpy fastapi uvicorn httpx streamlit plotly langchain-groq streamlit-autorefresh scikit-learn
2. Set API Keys
You must securely expose your Groq key to the backend environment.

Windows (Command Prompt): set GROQ_API_KEY="your_api_key_here"

Mac/Linux/WSL: export GROQ_API_KEY="your_api_key_here"

3. Booting the Microservices
You must open three separate terminal windows to run the services simultaneously.

Terminal 1: Start the Database API

Bash
uvicorn mock_hospital_api:app --port 8000 --reload
Terminal 2: Start the AI Inference Engine

Bash
uvicorn inference_engine_api:app --port 8001 --reload
Terminal 3: Start the UI Dashboard

Bash
streamlit run app.py
The dashboard will automatically open in your browser at http://localhost:8501.

How to Run the Live Demo
To prove the robustness of the AI Agent to stakeholders, you can manually swap the data scenarios while the dashboard is running.

The Calm State:

Open mock_hospital_api.py.

Set file_path = 'sim_db\barts_calm_scenario.json'.

Save the file. Observe the dashboard operating safely in the green (60-70% capacity) with no AI interventions.

The Crisis State:

While presenting, open mock_hospital_api.py.

Change it to file_path = 'sim_db\barts_surge_scenario.json' and save.

Watch the Streamlit dashboard automatically refresh. The charts will spike into the red (95%+ capacity), and the Llama-3.3 agent will instantly generate visual shift reallocations to handle the bottleneck.