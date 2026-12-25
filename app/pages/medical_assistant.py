
import streamlit as st
import requests

# =====================================================
# API CONFIGURATION
# =====================================================

API_URL = "https://smart-hospital-assistant-g453.onrender.com"
TIMEOUT = 45

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Medical Assistant",
    page_icon="🏥",
    layout="wide"
)

st.title("🏥 Smart Hospital Assistant")
st.subheader("🤖 Medical Knowledge Assistant")

st.info(
    "This assistant provides general medical information. "
    "It is not a replacement for professional medical advice."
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
# MEDICAL QUESTION INPUT
# =====================================================

query = st.text_area(
    "Ask your medical question:",
    placeholder="Example: What are the common symptoms of diabetes?",
    height=120
)

top_k = st.slider(
    "Number of knowledge results",
    min_value=1,
    max_value=5,
    value=3
)

# =====================================================
# ASK MEDICAL ASSISTANT
# =====================================================

if st.button(
    "🤖 Ask Assistant",
    use_container_width=True,
    type="primary"
):

    if not query.strip():
        st.warning("Please enter a question.")

    else:

        try:
            with st.spinner(
                "Connecting to Medical Knowledge Assistant..."
            ):

                response = requests.post(
                    f"{API_URL}/rag/assistant",
                    headers=headers,
                    json={
                        "query": query.strip(),
                        "top_k": top_k
                    },
                    timeout=TIMEOUT
                )

            # Successful response
            if response.status_code == 200:

                data = response.json()

                st.success(
                    "Assistant response generated successfully. ✅"
                )

                # Assistant type
                st.write("### 🤖 Assistant Type")

                st.write(
                    data.get("assistant_type", "N/A")
                )

                # Assistant response
                chat_data = data.get("chat") or {}

                answer = (
                    chat_data.get("response")
                    or data.get("response")
                )

                st.write("### 💬 Response")

                if answer:
                    st.markdown(answer)
                else:
                    st.warning(
                        "The backend returned no assistant response."
                    )

                # Emergency warning
                if data.get("emergency"):

                    st.error(
                        "🚨 Emergency: If this is a real medical "
                        "emergency, contact local emergency services "
                        "or visit the nearest hospital immediately."
                    )

            # Authentication error
            elif response.status_code == 401:

                st.error(
                    "Your login session has expired. "
                    "Please logout and login again."
                )

            elif response.status_code == 403:

                st.error(
                    "You do not have permission to access this feature."
                )

            else:

                try:
                    error_data = response.json()

                    detail = error_data.get(
                        "detail",
                        "Something went wrong."
                    )

                except ValueError:
                    detail = "Invalid response received from backend."

                st.error(
                    f"Backend Error ({response.status_code}): {detail}"
                )

        except requests.exceptions.Timeout:

            st.warning(
                "Medical Assistant is taking longer than expected. "
                "Please try again."
            )

        except requests.exceptions.ConnectionError as exc:

            st.error("Unable to connect to Render Backend.")

            st.caption(f"Backend URL: {API_URL}")
            st.caption(f"Technical details: {exc}")

        except requests.exceptions.RequestException as exc:

            st.error(f"API Request Failed: {exc}")

        except ValueError:

            st.error(
                "Invalid response received from the backend."
            )
