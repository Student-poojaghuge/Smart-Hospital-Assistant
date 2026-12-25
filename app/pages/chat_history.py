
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
    page_title="Chat History - Smart Hospital Assistant",
    page_icon="💬",
    layout="wide"
)

st.title("💬 Chat History")

st.markdown("""
View your previous conversations with the Smart Hospital Assistant.
""")

# =====================================================
# LOGIN VALIDATION
# =====================================================

if not st.session_state.get("logged_in", False):
    st.warning("Please login first.")
    st.stop()

token = st.session_state.get("access_token")

if not token:
    st.error("Login session is incomplete. Please login again.")
    st.stop()

headers = {
    "Authorization": f"Bearer {token}"
}

# =====================================================
# FETCH CHAT HISTORY
# =====================================================

st.divider()

if st.button("🔄 Refresh Chat History"):
    st.rerun()

try:
    with st.spinner("Loading your chat history..."):

        response = requests.get(
            f"{API_URL}/chat-history/my-history",
            headers=headers,
            timeout=TIMEOUT
        )

    if response.status_code == 200:

        data = response.json()

        history = data.get("history", []) or []
        total_chats = data.get("total_chats", len(history))

        st.success(f"Total conversations: {total_chats}")

        if not history:

            st.info("No chat history found.")

        else:

            st.subheader("📚 Previous Conversations")

            for chat in history:

                chat_id = chat.get("chat_id", "N/A")
                created_at = chat.get("created_at", "Date unavailable")

                with st.expander(
                    f"💬 Chat #{chat_id} — {created_at}"
                ):

                    st.markdown("### 👤 Your Question")
                    st.write(chat.get("query", "No question available."))

                    st.markdown("### 🤖 Assistant Response")
                    st.markdown(
                        str(chat.get("response", "No response available."))
                    )

                    st.markdown("### 📌 Query Type")
                    st.write(chat.get("query_type", "N/A"))

                    st.divider()

    elif response.status_code == 401:

        st.error(
            "Your login session has expired. Please logout and login again."
        )

    elif response.status_code == 403:

        st.error("You do not have permission to access this chat history.")

    else:

        try:
            error_data = response.json()
            detail = error_data.get(
                "detail",
                "Unable to fetch chat history."
            )
        except ValueError:
            detail = "Unable to fetch chat history."

        st.error(f"Backend Error ({response.status_code}): {detail}")

except requests.exceptions.Timeout:

    st.warning(
        "Render Backend is taking longer than expected. "
        "Please refresh after some time."
    )

except requests.exceptions.ConnectionError as exc:

    st.error("Unable to connect to Render Backend.")

    st.caption(f"Backend URL: {API_URL}")
    st.caption(f"Technical details: {exc}")

except requests.exceptions.RequestException as exc:

    st.error(f"Chat History API request failed: {exc}")

except ValueError:

    st.error("Invalid response received from the backend.")
