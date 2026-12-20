import streamlit as st
import json
import re
import io
import time
from datetime import datetime, timezone
from html import escape

from google import genai
from supabase import create_client
from pypdf import PdfReader
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.units import cm


# =========================================================
# 1. CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="BloomCV | Build Your Future",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="collapsed"
)


NAVY = "#24476B"
DUSTY = "#638DB8"
SOFT = "#A9C8E8"
POWDER = "#DCEAF7"
ICE = "#F2F7FC"
TEXT = "#263B50"
MUTED = "#718096"

TEMPLATES = [
    "Classic Professional",
    "Modern Minimalist",
    "Executive"
]

SECTIONS = {
    "experience": {
        "title": "Work Experience",
        "fields": [
            ("position", "Job Title"),
            ("company", "Company Name"),
            ("location", "Location"),
            ("period", "Employment Period"),
            ("description", "Responsibilities and Achievements")
        ],
        "multiline": ["description"]
    },
    "education": {
        "title": "Education",
        "fields": [
            ("degree", "Degree / Qualification"),
            ("institution", "Institution Name"),
            ("location", "Location"),
            ("period", "Study Period"),
            ("gpa", "GPA / Academic Achievement"),
            ("description", "Relevant Coursework / Details")
        ],
        "multiline": ["description"]
    },
    "organization": {
        "title": "Organization Experience",
        "fields": [
            ("organization", "Organization Name"),
            ("position", "Position"),
            ("period", "Period"),
            ("description", "Responsibilities and Achievements")
        ],
        "multiline": ["description"]
    },
    "certifications": {
        "title": "Certifications",
        "fields": [
            ("name", "Certification Name"),
            ("issuer", "Issuing Organization"),
            ("date", "Date / Year"),
            ("description", "Additional Details")
        ],
        "multiline": ["description"]
    },
    "projects": {
        "title": "Projects",
        "fields": [
            ("name", "Project Name"),
            ("role", "Your Role"),
            ("period", "Period"),
            ("description", "Project Description and Results"),
            ("link", "Project Link")
        ],
        "multiline": ["description"]
    }
}


# =========================================================
# 2. SUPABASE DATABASE
# =========================================================

def get_supabase_client():
    """Create a Supabase client using the public anon key and RLS."""
    if st.session_state.get("supabase_client") is not None:
        return st.session_state.supabase_client

    try:
        url = st.secrets["SUPABASE_URL"]
        anon_key = st.secrets["SUPABASE_ANON_KEY"]
    except Exception as exc:
        raise RuntimeError(
            "Supabase credentials are missing. Add SUPABASE_URL and "
            "SUPABASE_ANON_KEY in Streamlit Cloud > Settings > Secrets."
        ) from exc

    client = create_client(url, anon_key)
    st.session_state.supabase_client = client
    return client


def current_user_id():
    user = st.session_state.get("auth_user")
    if not user:
        return None
    return user.id if hasattr(user, "id") else user.get("id")


def save_cv(title, data):
    client = get_supabase_client()
    user_id = current_user_id()
    if not user_id:
        raise RuntimeError("Please sign in before saving a CV.")

    payload = {
        "user_id": user_id,
        "title": title,
        "data": data,
    }
    client.table("cvs").insert(payload).execute()


def update_cv(cv_id, title, data):
    client = get_supabase_client()
    user_id = current_user_id()
    if not user_id:
        raise RuntimeError("Please sign in before updating a CV.")

    client.table("cvs").update({
        "title": title,
        "data": data,
    }).eq("id", cv_id).eq("user_id", user_id).execute()


def get_cvs():
    client = get_supabase_client()
    user_id = current_user_id()
    if not user_id:
        return []

    response = (
        client.table("cvs")
        .select("id,title,data,created_at")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .execute()
    )

    rows = []
    for item in response.data or []:
        data_value = item.get("data") or {}
        rows.append((
            item.get("id"),
            item.get("title", "Untitled CV"),
            json.dumps(data_value, ensure_ascii=False),
            item.get("created_at", "")
        ))
    return rows


def get_cv(cv_id):
    client = get_supabase_client()
    user_id = current_user_id()
    if not user_id:
        return None

    response = (
        client.table("cvs")
        .select("id,title,data,created_at")
        .eq("id", cv_id)
        .eq("user_id", user_id)
        .limit(1)
        .execute()
    )

    if not response.data:
        return None

    item = response.data[0]
    return (
        item.get("id"),
        item.get("title", "Untitled CV"),
        json.dumps(item.get("data") or {}, ensure_ascii=False),
        item.get("created_at", "")
    )


def delete_cv(cv_id):
    client = get_supabase_client()
    user_id = current_user_id()
    if not user_id:
        raise RuntimeError("Please sign in before deleting a CV.")

    client.table("cvs").delete().eq("id", cv_id).eq("user_id", user_id).execute()


# =========================================================
# 3. SESSION STATE
# =========================================================

DEFAULTS = {
    "page": "home",
    "cv_data": {},
    "selected_cv": None,
    "editing_cv_id": None,
    "editing_title": "",
    "confirm_delete": None,
    "builder_token": 0,
    "builder_initialized": False,
    "builder_draft": {},
    "builder_template": TEMPLATES[0],
    "ai_result": "",
    "ai_result_target": None,
    "assistant_result": "",
    "assistant_generation": 0,
    "assistant_payload": {},
    "auth_user": None,
    "supabase_client": None
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


def navigate(page):
    st.session_state.page = page


def render_auth_screen():
    st.markdown(
        """
        <style>
        .auth-wrapper {
            max-width: 480px;
            margin: 35px auto;
            padding: 32px;
            background: white;
            border: 1px solid #DCEAF7;
            border-radius: 18px;
            box-shadow: 0 8px 28px rgba(36, 71, 107, 0.08);
        }
        .auth-title {
            color: #24476B;
            text-align: center;
            font-size: 30px;
            font-weight: 800;
            margin-bottom: 5px;
        }
        .auth-subtitle {
            color: #718096;
            text-align: center;
            margin-bottom: 25px;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="auth-title">🌸 BloomCV</div>'
        '<div class="auth-subtitle">Build your future, one CV at a time.</div>',
        unsafe_allow_html=True
    )

    tab_login, tab_register = st.tabs(["Login", "Create Account"])

    with tab_login:
        with st.form("login_form"):
            email = st.text_input("Email", key="login_email")
            password = st.text_input(
                "Password",
                type="password",
                key="login_password"
            )
            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if submitted:
                if not email or not password:
                    st.warning("Please enter your email and password.")
                else:
                    try:
                        client = get_supabase_client()
                        response = client.auth.sign_in_with_password({
                            "email": email.strip(),
                            "password": password
                        })

                        st.session_state.auth_user = response.user
                        st.session_state.page = "home"
                        st.session_state.builder_initialized = False
                        st.success("Login successful!")
                        st.rerun()

                    except Exception as exc:
                        st.error(
                            "Login failed. Please check your email and password."
                        )

    with tab_register:
        with st.form("register_form"):
            name = st.text_input("Full Name", key="register_name")
            email = st.text_input("Email", key="register_email")
            password = st.text_input(
                "Password",
                type="password",
                key="register_password"
            )
            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                key="register_confirm_password"
            )

            submitted = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

            if submitted:
                if not name or not email or not password:
                    st.warning("Please complete all required fields.")
                elif password != confirm_password:
                    st.error("Passwords do not match.")
                elif len(password) < 6:
                    st.warning("Password must contain at least 6 characters.")
                else:
                    try:
                        client = get_supabase_client()
                        response = client.auth.sign_up({
                            "email": email.strip(),
                            "password": password,
                            "options": {
                                "data": {
                                    "full_name": name.strip()
                                }
                            }
                        })

                        if response.user and response.session:
                            st.session_state.auth_user = response.user
                            st.session_state.page = "home"
                            st.success("Account created successfully!")
                            st.rerun()
                        else:
                            st.success(
                                "Account created. Please check your email "
                                "to confirm your account, then log in."
                            )

                    except Exception as exc:
                        st.error(
                            "Registration failed. This email may already "
                            "be registered, or the password may be invalid."
                        )


# =========================================================
# 4. GLOBAL STYLING
# =========================================================

def inject_css():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'DM Sans', sans-serif;
        }

        .stApp {
            background-color: #F2F7FC;
            color: #263B50;
        }

        [data-testid="stHeader"] {
            background: rgba(242, 247, 252, 0.96);
        }

        .block-container {
            padding-top: 3.5rem;
            padding-bottom: 3rem;
            max-width: 1200px;
        }

        h1, h2, h3 {
            color: #24476B;
            font-weight: 800;
        }

        .brand-header {
            display: flex;
            align-items: center;
            gap: 12px;
            min-height: 65px;
            overflow: visible;
            padding: 8px 0;
        }

        .brand-logo {
            font-size: 34px;
        }

        .brand-name {
            color: #24476B;
            font-size: 27px;
            font-weight: 800;
            line-height: 1.2;
        }

        .brand-tagline {
            color: #718096;
            font-size: 12px;
            margin-top: 2px;
        }

        .hero {
            background: linear-gradient(135deg, #DCEAF7, #FFFFFF);
            border: 1px solid #DCEAF7;
            border-radius: 24px;
            padding: 55px 45px;
            margin: 20px 0 30px 0;
        }

        .hero h1 {
            font-size: 46px;
            line-height: 1.15;
            margin-bottom: 15px;
        }

        .hero p {
            color: #52677D;
            font-size: 17px;
            max-width: 650px;
            line-height: 1.7;
        }

        .section-card {
            background: #FFFFFF;
            border: 1px solid #DCEAF7;
            border-radius: 16px;
            padding: 22px;
            margin-bottom: 15px;
        }

        .feature-card {
            background: #FFFFFF;
            border: 1px solid #DCEAF7;
            border-radius: 16px;
            padding: 24px;
            min-height: 175px;
        }

        .feature-icon {
            font-size: 30px;
            margin-bottom: 12px;
        }

        .muted {
            color: #718096;
        }

        .small-label {
            color: #718096;
            font-size: 12px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        .metric-card {
            background: #FFFFFF;
            border: 1px solid #DCEAF7;
            border-radius: 15px;
            padding: 20px;
        }

        .metric-number {
            font-size: 30px;
            color: #24476B;
            font-weight: 800;
        }

        .metric-label {
            font-size: 13px;
            color: #718096;
        }

        .footer {
            border-top: 1px solid #DCEAF7;
            margin-top: 55px;
            padding: 25px 0;
            color: #718096;
            text-align: center;
            font-size: 13px;
        }

        div.stButton > button {
            border-radius: 10px;
            font-weight: 700;
            min-height: 42px;
        }

        div.stButton > button[kind="primary"] {
            background: #24476B;
            border: 1px solid #24476B;
            color: white;
        }

        div.stButton > button[kind="secondary"] {
            border: 1px solid #A9C8E8;
            color: #24476B;
            background: white;
        }

        [data-testid="stForm"] {
            background: white;
            border: 1px solid #DCEAF7;
            border-radius: 15px;
            padding: 20px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )
