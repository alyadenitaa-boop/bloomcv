
import streamlit as st

st.set_page_config(
    page_title="CV Builder | BloomCV",
    page_icon="💙",
    layout="wide"
)

st.title("Create Your CV")
st.caption("Your professional journey starts here.")

st.info(
    "The CV Builder is currently being developed. "
    "Soon, you will be able to create and download "
    "your professional CV here."
)

st.page_link("app.py", label="← Back to Home")

