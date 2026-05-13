import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import time

st.set_page_config(page_title="Barts Health - Command Center", layout="wide")
INFERENCE_API_URL = "http://localhost:8001/api/forecast"

# Match the capacities from the backend
CAPACITIES = {
    "Surgery": 150, 
    "General_Medicine": 336, 
    "Emergency": 93, 
    "ICU": 61
}

#@st.cache_data(ttl=2)  # Cache for 2 seconds to prevent excessive API calls
def fetch_system_data():
    try:
        response = requests.get(INFERENCE_API_URL)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"⚠️ API Connection Error: {e}")
        return None

# --- Custom Branding for the PoC ---
st.title("Your Health Hospital")
st.subheader("Resource Optimization & AI Staffing Command Center")
st.markdown("---")

system_data = fetch_system_data()

if system_data:
    predictions = system_data["predictions"]
    alerts = system_data["alerts"]
    staffing_plan = system_data["staffing_recommendation"]

    df_forecast = pd.DataFrame(predictions).T
    df_forecast.index.name = 'Day'
    df_forecast.reset_index(inplace=True)

    tab1, tab2 = st.tabs(["📊 Live Capacity & Forecast", "👩‍⚕️ AI Staffing Strategy"])

    with tab1:
        cols = st.columns(4)
        for i, dept in enumerate(CAPACITIES.keys()):
            current_beds = df_forecast.loc[0, dept]
            max_beds = CAPACITIES[dept]
            utilization = (current_beds / max_beds) * 100
            with cols[i]:
                st.metric(
                    label=dept.replace("_", " "), 
                    value=f"{current_beds} / {max_beds}", 
                    delta=f"{utilization:.1f}% Capacity",
                    delta_color="normal" if utilization < 90 else "inverse"
                )

        df_melted = df_forecast.melt(id_vars=["Day"], var_name="Department", value_name="Projected Occupancy")
        fig = px.line(df_melted, x="Day", y="Projected Occupancy", color="Department", markers=True, template="plotly_white")
        # Update the visual warning line to make sense for the larger Barts Health numbers
        fig.add_hline(y=150, line_dash="dot", annotation_text="High Volume Threshold", line_color="red")
        st.plotly_chart(fig, width='stretch')

    with tab2:
        col1, col2 = st.columns([1, 1.5])
        
        with col1:
            st.markdown("### 🚨 72-Hour Capacity Alerts")
            if alerts:
                for alert in alerts:
                    st.error(f"**CRITICAL:** {alert}")
            else:
                st.success("✅ All departments operating safely.")

        with col2:
            st.markdown("### 🤖 Shift Reallocation Plan")
            
            if alerts and isinstance(staffing_plan, dict) and staffing_plan.get("reallocations"):
                st.warning(f"**System Status:** {staffing_plan.get('status', 'Action Required')}")
                
                # Loop through the JSON array to create a visual card for each move
                for move in staffing_plan["reallocations"]:
                    with st.container():
                        st.markdown("---")
                        # 1. The Visual Flow
                        c1, c2, c3 = st.columns([2, 1, 2])
                        with c1:
                            st.info(f"📤 **Pull From:**\n{move['from_dept']}")
                        with c2:
                            st.markdown(f"<h3 style='text-align: center; margin-top: 10px;'>➔ {move['nurses_moved']}</h3>", unsafe_allow_html=True)
                            st.markdown("<p style='text-align: center; color: gray;'>Nurses</p>", unsafe_allow_html=True)
                        with c3:
                            st.error(f"📥 **Deploy To:**\n{move['to_dept']}")
                        
                        # 2. The Explainable AI Dropdown
                        with st.expander("🧠 View AI Reasoning"):
                            st.write(move['reason'])
            
            elif alerts:
                st.error("Failed to parse AI response. Check backend logs.")
            else:
                st.success("No shift reallocations required at this time.")
   
else:
    st.warning("🔄 Awaiting telemetry from hospital database...")
    

# time.sleep(60)  # 10 minutes
# st.rerun()
from streamlit_autorefresh import st_autorefresh
# Run the autorefresh about every 10,000 milliseconds (10 seconds)
st_autorefresh(interval=10000*5, limit=None, key="hospital_dashboard_refresh")