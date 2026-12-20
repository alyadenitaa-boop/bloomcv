
import streamlit as st

# =========================================================
# BLOOMCV - PAGE 3: CREATE CV
# =========================================================

st.set_page_config(
    page_title="BloomCV | Create CV",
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
# OPEN EXISTING CV BUILDER
# =========================================================

# Reuse the existing builder state and functionality
# from the original app.py.

st.session_state.page = "builder"

# If no CV is being edited or created, initialize a new CV.
if not st.session_state.get("editing_cv_id"):
    if not st.session_state.get("builder_initialized", False):
        st.session_state.cv_data = {}

# Redirect to the original builder implementation.
st.switch_page("app.py")

