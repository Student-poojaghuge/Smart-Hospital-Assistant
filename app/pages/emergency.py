
import streamlit as st
import requests

# =====================================================
# API CONFIGURATION
# =====================================================

API_URL = "https://smart-hospital-assistant-g453.onrender.com"
TIMEOUT = 30

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Emergency Assistant",
    page_icon="🚨",
    layout="wide"
)

st.title("🚨 Emergency Assistant")

st.warning(
    "If you are experiencing a serious or life-threatening emergency, "
    "contact local emergency services or go to the nearest hospital immediately."
)

# =====================================================
# LOGIN VALIDATION
# =====================================================

if not st.session_state.get("logged_in", False):
    st.warning("Please login first.")
    st.stop()

token = st.session_state.get("access_token")

if not token:
    st.error("Your login session is incomplete. Please login again.")
    st.stop()

headers = {
    "Authorization": f"Bearer {token}"
}

# =====================================================
# PATIENT INFORMATION
# =====================================================

st.subheader("Enter Patient Information")

patient_id = st.number_input(
    "Patient ID",
    min_value=1,
    value=1,
    step=1
)

col1, col2 = st.columns(2)

with col1:
    heart_rate = st.number_input(
        "Heart Rate (BPM)",
        min_value=0,
        max_value=250,
        value=80
    )

    systolic_bp = st.number_input(
        "Systolic Blood Pressure",
        min_value=0,
        max_value=300,
        value=120
    )

    diastolic_bp = st.number_input(
        "Diastolic Blood Pressure",
        min_value=0,
        max_value=200,
        value=80
    )

with col2:
    temperature = st.text_input(
        "Temperature",
        value="98.6"
    )

    oxygen_level = st.number_input(
        "Oxygen Level / SpO2 (%)",
        min_value=0,
        max_value=100,
        value=98
    )

symptoms = st.text_area(
    "Describe Symptoms",
    placeholder="Example: chest pain, difficulty breathing, dizziness..."
)

# =====================================================
# EMERGENCY RISK ASSESSMENT
# =====================================================

if st.button(
    "🚨 Assess Emergency Risk",
    use_container_width=True,
    type="primary"
):

    if not symptoms.strip():
        st.warning("Please describe the symptoms.")

    else:

        payload = {
            "patient_id": int(patient_id),
            "heart_rate": int(heart_rate),
            "systolic_bp": int(systolic_bp),
            "diastolic_bp": int(diastolic_bp),
            "temperature": temperature.strip(),
            "oxygen_level": int(oxygen_level),
            "symptoms": symptoms.strip()
        }

        try:
            with st.spinner("Connecting to Render Backend..."):

                response = requests.post(
                    f"{API_URL}/emergency/assess",
                    headers=headers,
                    json=payload,
                    timeout=TIMEOUT
                )

            if response.status_code == 200:

                data = response.json()

                st.success(
                    "Emergency assessment completed successfully. ✅"
                )

                st.subheader("📋 Assessment Result")

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "Risk Score",
                        data.get("risk_score", "N/A")
                    )

                with col2:
                    st.metric(
                        "Emergency Level",
                        data.get("emergency_level", "N/A")
                    )

                st.subheader("🤖 AI Recommendation")

                recommendation = (
                    data.get("recommendation")
                    or data.get("ai_recommendation")
                    or "No recommendation available."
                )

                st.write(recommendation)

                st.error(
                    "🚨 Emergency Notice: If you are experiencing severe "
                    "symptoms or a medical emergency, contact local emergency "
                    "services or visit the nearest hospital immediately. "
                    "Do not rely only on this application."
                )

            elif response.status_code == 401:

                st.error(
                    "Your login session has expired. Please login again."
                )

            elif response.status_code == 403:

                st.error(
                    "You do not have permission to perform this assessment."
                )

            else:

                try:
                    error_data = response.json()
                    detail = error_data.get(
                        "detail",
                        "Emergency assessment failed."
                    )
                except ValueError:
                    detail = "Invalid response from backend."

                st.error(
                    f"Backend Error ({response.status_code}): {detail}"
                )

        except requests.exceptions.Timeout:

            st.warning(
                "Render Backend is taking longer than expected. "
                "Please try again."
            )

        except requests.exceptions.ConnectionError as exc:

            st.error("Unable to connect to Render Backend.")
            st.caption(f"Backend URL: {API_URL}")
            st.caption(f"Technical details: {exc}")

        except requests.exceptions.RequestException as exc:

            st.error(f"Emergency API request failed: {exc}")

        except ValueError:

            st.error("Invalid response received from the backend.")
