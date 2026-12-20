
import streamlit as st

# =========================================================
# BLOOMCV - PAGE 4: AI ASSISTANT
# =========================================================

st.set_page_config(
    page_title="BloomCV | AI Assistant",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================
# AUTHENTICATION CHECK
# =========================================================

if st.session_state.get("auth_user") is None:
    st.switch_page("app.py")

# =========================================================
# ROUTE TO EXISTING AI ASSISTANT
# =========================================================

# Keep the existing Gemini integration and session state.
# The original AI Assistant implementation remains in app.py.

st.session_state.page = "assistant"

st.switch_page("app.py")

