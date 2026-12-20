
import streamlit as st
import json
import re
import io
import time
import base64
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
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle, Image as ReportLabImage
from reportlab.lib.units import cm
from PIL import Image as PILImage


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
    st.markdown("""
    <div style="text-align:center;padding:28px 0 8px">
      <div style="font-size:48px">🌸</div>
      <h1 style="color:#24476B;margin-bottom:4px">Welcome to BloomCV</h1>
      <p style="color:#718096">Build your future, one CV at a time.</p>
    </div>
    """, unsafe_allow_html=True)

    left, center, right = st.columns([1, 1.25, 1])
    with center:
        login_tab, signup_tab = st.tabs(["Log In", "Create Account"])

        with login_tab:
            with st.form("bloomcv_login_form"):
                email = st.text_input("Email address", placeholder="you@example.com")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Log In", type="primary", use_container_width=True)

            if submitted:
                if not email.strip() or not password:
                    st.warning("Enter your email and password.")
                else:
                    try:
                        client = get_supabase_client()
                        result = client.auth.sign_in_with_password({
                            "email": email.strip(),
                            "password": password
                        })
                        if result.user:
                            st.session_state.auth_user = result.user
                            st.session_state.page = "home"
                            st.success("You are signed in.")
                            st.rerun()
                        else:
                            st.error("Login was not completed. Check your details and try again.")
                    except Exception as exc:
                        st.error(f"Login failed: {exc}")

        with signup_tab:
            with st.form("bloomcv_signup_form"):
                new_email = st.text_input("Email address", placeholder="you@example.com", key="signup_email")
                new_password = st.text_input("Password", type="password", key="signup_password")
                confirm_password = st.text_input("Confirm password", type="password")
                submitted_signup = st.form_submit_button("Create Account", type="primary", use_container_width=True)

            if submitted_signup:
                if not new_email.strip() or not new_password:
                    st.warning("Complete all fields.")
                elif len(new_password) < 8:
                    st.warning("Use a password with at least 8 characters.")
                elif new_password != confirm_password:
                    st.warning("Passwords do not match.")
                else:
                    try:
                        client = get_supabase_client()
                        result = client.auth.sign_up({
                            "email": new_email.strip(),
                            "password": new_password
                        })
                        if result.session and result.user:
                            st.session_state.auth_user = result.user
                            st.session_state.page = "home"
                            st.success("Account created successfully.")
                            st.rerun()
                        else:
                            st.success("Account created. Check your email to confirm your account, then log in.")
                    except Exception as exc:
                        st.error(f"Account creation failed: {exc}")

    st.caption("Your CV documents are private to your account. Use a unique password and do not share it.")


# =========================================================
# 3A. AUTHENTICATION GATE
# =========================================================

try:
    if st.session_state.auth_user is None:
        render_auth_screen()
        st.stop()
except Exception as auth_error:
    st.error(f"Authentication setup error: {auth_error}")
    st.info("Configure SUPABASE_URL and SUPABASE_ANON_KEY in Streamlit Cloud Secrets.")
    st.stop()


def safe_text(value):
    return str(value).strip() if value else ""


def normalize_entries(data, key):
    value = data.get(key, [])

    if isinstance(value, list):
        return [x for x in value if isinstance(x, dict)]

    if isinstance(value, str) and value.strip():
        return [{"description": value.strip()}]

    return []


def normalize_data(data):
    result = dict(data or {})

    for key in SECTIONS:
        result[key] = normalize_entries(result, key)

    return result


def extract_uploaded_text(file):
    if not file:
        return ""

    try:
        if file.name.lower().endswith(".pdf"):
            reader = PdfReader(file)
            return "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        if file.name.lower().endswith(".docx"):
            doc = Document(file)
            texts = [p.text for p in doc.paragraphs]

            for table in doc.tables:
                for row in table.rows:
                    texts.extend(cell.text for cell in row.cells)

            return "\n".join(texts)

    except Exception:
        return ""

    return ""


# =========================================================
# 4. GEMINI API
# =========================================================

def get_ai_client():
    api_key = st.secrets.get("GEMINI_API_KEY", "")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY belum ditemukan di Streamlit Secrets. "
            "Tambahkan API key pada Settings > Secrets."
        )

    return genai.Client(api_key=api_key)


def is_temporary_error(error):
    message = str(error).lower()

    temporary_terms = [
        "503",
        "unavailable",
        "high demand",
        "overloaded",
        "429",
        "resource_exhausted",
        "500",
        "502",
        "504",
        "internal server error",
        "deadline exceeded",
        "temporarily"
    ]

    return any(term in message for term in temporary_terms)


def generate_ai_content(task, prompt, language="English"):

    if not safe_text(prompt):
        raise ValueError("Please provide information first.")

    client = get_ai_client()

    # Primary and backup models
    models = [
        "gemini-3.5-flash-lite",
        "gemini-3.8-flash"
    ]

    instructions = """
You are BloomCV AI, a professional CV writing assistant.

Your responsibility is to help users create accurate,
professional, concise, and ATS-friendly CV content.

STRICT RULES:
1. Never invent work experience.
2. Never invent education or qualifications.
3. Never invent skills or certifications.
4. Never fabricate achievements, metrics, or percentages.
5. Use only information supplied by the user.
6. Improve grammar, clarity, and professional tone.
7. Use strong action verbs when appropriate.
8. Keep CV writing concise and easy to scan.
9. Follow the requested language.
10. If information is insufficient, do not make assumptions.
11. Return only the final CV content.
"""

    errors = []

    for model in models:

        # Retry each model up to two times for temporary failures.
        for attempt in range(2):

            try:
                response = client.models.generate_content(
                    model=model,
                    contents=f"""
{instructions}

TASK:
{task}

LANGUAGE:
{language}

USER INFORMATION:
{prompt}
"""
                )

                result = getattr(response, "text", None)

                if result and result.strip():
                    return result.strip()

                errors.append(
                    f"{model}: empty response"
                )
                break

            except Exception as e:

                errors.append(f"{model}: {str(e)}")

                if is_temporary_error(e) and attempt == 0:
                    time.sleep(2)
                    continue

                # Try the backup model for temporary failures.
                if is_temporary_error(e):
                    break

                # Do not repeatedly retry invalid key,
                # permission, or other configuration errors.
                raise RuntimeError(
                    f"Gemini API error ({model}): {str(e)}"
                ) from e

    raise RuntimeError(
        "Gemini sedang tidak tersedia atau kuota model telah tercapai. "
        "Silakan coba beberapa saat lagi. "
        + " | ".join(errors)
    )


# =========================================================
# 5. CSS AND BRANDING
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #F2F7FC;
    color: #263B50;
}

div[data-testid="stAppViewContainer"] section.main > div.block-container {
    max-width: 1350px !important;
    padding-top: 3.5rem !important;
    padding-bottom: 3rem !important;
    padding-left: 2.5rem !important;
    padding-right: 2.5rem !important;
}

.brand-header {
    display: flex;
    align-items: center;
    gap: 12px;
    min-height: 65px;
    padding: 8px 0 16px;
    overflow: visible;
}

.brand-icon {
    font-size: 37px;
    line-height: 1.3;
}

.brand-name {
    color: #24476B;
    font-size: 31px;
    font-weight: 800;
    letter-spacing: -1.4px;
    line-height: 1.3;
}

div.stButton > button {
    min-height: 45px;
    border-radius: 11px;
    border: 1px solid #A9C8E8;
    background: white;
    color: #24476B;
    font-family: 'DM Sans', sans-serif;
    font-size: 14px;
    font-weight: 600;
}

div.stButton > button:hover {
    background: #DCEAF7;
    border-color: #638DB8;
    color: #24476B;
}

div.stButton > button[kind="primary"] {
    background: #24476B;
    color: white;
    border: 1px solid #24476B;
}

div.stButton > button[kind="primary"]:hover {
    background: #365D83;
    color: white;
}

.hero {
    background: linear-gradient(120deg, #DCEAF7, #A9C8E8);
    padding: 58px 55px;
    border-radius: 24px;
    margin: 12px 0 30px;
}

.hero h1 {
    font-size: 46px;
    font-weight: 800;
    color: #24476B;
    line-height: 1.15;
}

.hero p {
    color: #365675;
    font-size: 17px;
    line-height: 1.7;
    max-width: 680px;
}

.section-title {
    color: #24476B;
    font-size: 27px;
    font-weight: 800;
    margin-top: 28px;
}

.subtext {
    color: #718096;
}

.feature-card, .cv-paper {
    background: white;
    border: 1px solid #E2ECF5;
    border-radius: 16px;
    padding: 23px;
    margin-bottom: 12px;
}

/* Home feature cards: one shared CSS grid, identical card dimensions */
.home-feature-grid {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 18px;
    width: 100%;
    align-items: stretch;
    margin: 18px 0 30px;
}

.home-feature-card {
    width: 100%;
    height: 245px;
    min-height: 245px;
    max-height: 245px;
    box-sizing: border-box;
    background: #FFFFFF;
    border: 1px solid #E2ECF5;
    border-radius: 18px;
    padding: 24px 20px;
    display: flex;
    flex-direction: column;
    overflow: hidden;
}

.home-feature-card .feature-icon {
    height: 52px;
    min-height: 52px;
    font-size: 30px;
    display: flex;
    align-items: center;
    margin-bottom: 18px;
}

.home-feature-card h3 {
    color: #24476B;
    font-size: 18px;
    line-height: 1.4;
    min-height: 26px;
    margin: 0 0 12px 0;
}

.home-feature-card p {
    color: #718096;
    font-size: 14px;
    line-height: 1.7;
    margin: 0;
}

@media (max-width: 1100px) {
    .home-feature-grid {
        grid-template-columns: repeat(3, minmax(0, 1fr));
    }
}

@media (max-width: 768px) {
    .home-feature-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 12px;
    }
    .home-feature-card {
        height: 225px;
        min-height: 225px;
        max-height: 225px;
        padding: 20px 16px;
    }
    .home-feature-card h3 {
        font-size: 16px;
    }
    .home-feature-card p {
        font-size: 12px;
    }
}

@media (max-width: 380px) {
    .home-feature-grid {
        grid-template-columns: 1fr;
    }
}

.feature-card h3 {
    color: #24476B;
    font-size: 18px;
}

.feature-card p {
    color: #718096;
    font-size: 14px;
    line-height: 1.6;
}

.cv-paper {
    color: #263B50;
}

.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    border-radius: 10px;
}

.stTextInput label,
.stTextArea label,
.stSelectbox label {
    color: #24476B;
    font-weight: 600;
}

div.stDownloadButton > button {
    border-radius: 10px;
    background: #24476B;
    color: white;
    border: none;
    min-height: 45px;
    font-weight: 600;
}

div[data-testid="stMetric"] {
    background: white;
    padding: 16px;
    border-radius: 14px;
    border: 1px solid #E2ECF5;
}

.footer {
    text-align: center;
    padding: 22px 0;
    color: #718096;
    font-size: 13px;
}

@media (max-width: 768px) {
    div[data-testid="stAppViewContainer"] section.main > div.block-container {
        padding-top: 2rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }

    .brand-name { font-size: 26px; }
    .hero { padding: 35px 25px; }
    .hero h1 { font-size: 32px; }
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 6. HEADER AND NAVIGATION
# =========================================================

st.markdown("""
<div class="brand-header">
    <span class="brand-icon">🌸</span>
    <span class="brand-name">BloomCV</span>
</div>
""", unsafe_allow_html=True)

account_col, logout_col = st.columns([5, 1])
with account_col:
    signed_user = st.session_state.auth_user
    signed_email = getattr(signed_user, "email", "") or "Signed in"
    st.caption(f"Logged in as {signed_email}")
with logout_col:
    if st.button("Log Out", key="bloomcv_logout", use_container_width=True):
        try:
            get_supabase_client().auth.sign_out()
        except Exception:
            pass
        st.session_state.auth_user = None
        st.session_state.supabase_client = None
        st.session_state.selected_cv = None
        st.session_state.page = "home"
        st.rerun()

pages = [
    ("Home", "home"),
    ("Features", "features"),
    ("Create CV", "builder"),
    ("AI Assistant", "assistant"),
    ("ATS Checker", "ats"),
    ("Job Matcher", "matcher"),
    ("My CV", "mycv")
]

cols = st.columns([0.9, 0.9, 1.05, 1.15, 1.05, 1.05, 0.8])

for col, (label, page) in zip(cols, pages):
    with col:
        if st.button(
            label,
            key=f"nav_{page}",
            type="primary" if st.session_state.page == page else "secondary",
            use_container_width=True
        ):
            navigate(page)
            st.rerun()

st.divider()


# =========================================================
# 6A. PROFILE PHOTO HELPERS
# =========================================================

def process_profile_photo(uploaded_file):
    """Resize and encode an uploaded profile photo for JSON storage."""
    if uploaded_file is None:
        return ""

    try:
        image = PILImage.open(uploaded_file).convert("RGB")
        image.thumbnail((700, 700))
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=86, optimize=True)
        return base64.b64encode(buffer.getvalue()).decode("utf-8")
    except Exception as exc:
        raise ValueError("Foto tidak dapat dibaca. Gunakan JPG, JPEG, atau PNG.") from exc


def profile_photo_bytes(photo_base64):
    if not photo_base64:
        return None
    try:
        return base64.b64decode(photo_base64)
    except Exception:
        return None


def cropped_profile_photo(photo_bytes, target_ratio=0.80):
    """Center-crop a profile photo to a consistent 4:5 portrait ratio."""
    if not photo_bytes:
        return None
    try:
        image = PILImage.open(io.BytesIO(photo_bytes)).convert("RGB")
        width, height = image.size
        current_ratio = width / height

        if current_ratio > target_ratio:
            new_width = int(height * target_ratio)
            left = (width - new_width) // 2
            image = image.crop((left, 0, left + new_width, height))
        elif current_ratio < target_ratio:
            new_height = int(width / target_ratio)
            top = (height - new_height) // 2
            image = image.crop((0, top, width, top + new_height))

        image.thumbnail((900, 1125))
        output = io.BytesIO()
        image.save(output, format="JPEG", quality=90, optimize=True)
        return output.getvalue()
    except Exception:
        return photo_bytes


# =========================================================
# 7. PDF EXPORT
# =========================================================

def create_cv_pdf(data, template):
    data = normalize_data(data)
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.7 * cm,
        leftMargin=1.7 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm
    )

    styles = getSampleStyleSheet()

    name_style = ParagraphStyle(
        "CVName",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=27,
        textColor=colors.HexColor(NAVY),
        alignment=0,
        spaceAfter=5
    )

    heading_style = ParagraphStyle(
        "CVHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor(
            DUSTY if template == "Modern Minimalist" else NAVY
        ),
        spaceBefore=12,
        spaceAfter=5
    )

    body_style = ParagraphStyle(
        "CVBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=8.7,
        leading=12,
        textColor=colors.HexColor(TEXT),
        spaceAfter=3
    )

    small_style = ParagraphStyle(
        "CVSmall",
        parent=body_style,
        fontSize=8,
        textColor=colors.HexColor(MUTED)
    )

    story = []

    name = escape(safe_text(data.get("name", "Your Name")))

    contact = escape(" | ".join(filter(None, [
        safe_text(data.get("email")),
        safe_text(data.get("phone")),
        safe_text(data.get("location")),
        safe_text(data.get("linkedin"))
    ])))

    if template == "Executive":
        executive_style = ParagraphStyle(
            "ExecutiveName",
            parent=name_style,
            textColor=colors.HexColor(NAVY)
        )
        header_name_style = executive_style
    else:
        header_name_style = name_style

    header_text = [
        Paragraph(name, header_name_style),
        Paragraph(contact or "", small_style)
    ]

    photo_data = cropped_profile_photo(
        profile_photo_bytes(data.get("photo_base64", ""))
    )
    if photo_data:
        photo = ReportLabImage(io.BytesIO(photo_data), width=3.2 * cm, height=4.0 * cm)
        photo.hAlign = "RIGHT"
        header_table = Table(
            [[header_text, photo]],
            colWidths=[doc.width - 3.6 * cm, 3.6 * cm]
        )
        header_table.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (1, 0), (1, 0), "RIGHT"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(header_table)
    else:
        story.extend(header_text)

    story.append(HRFlowable(
        width="100%",
        thickness=3 if template == "Executive" else (1 if template == "Modern Minimalist" else 2),
        color=colors.HexColor(
            SOFT if template == "Modern Minimalist" else NAVY
        )
    ))

    if safe_text(data.get("summary")):
        story.append(Paragraph("PROFESSIONAL SUMMARY", heading_style))
        story.append(Paragraph(
            escape(data["summary"]).replace("\n", "<br/>"),
            body_style
        ))

    for key, config in SECTIONS.items():
        entries = data.get(key, [])

        if not entries:
            continue

        story.append(Paragraph(
            escape(config["title"].upper()),
            heading_style
        ))

        for item in entries:
            values = [
                safe_text(item.get(field))
                for field, _ in config["fields"]
                if safe_text(item.get(field))
            ]

            if not values:
                continue

            story.append(Paragraph(
                f"<b>{escape(values[0])}</b>",
                body_style
            ))

            for value in values[1:]:
                story.append(Paragraph(
                    escape(value).replace("\n", "<br/>"),
                    body_style
                ))

            story.append(Spacer(1, 5))

    if safe_text(data.get("skills")):
        story.append(Paragraph("SKILLS", heading_style))

        skills = [
            x.strip()
            for x in re.split(r"[,;\n]", data["skills"])
            if x.strip()
        ]

        story.append(Paragraph(
            " | ".join(escape(x) for x in skills),
            body_style
        ))

    doc.build(story)
    buffer.seek(0)
    return buffer


# =========================================================
# 8. WORD EXPORT
# =========================================================

def create_cv_docx(data):
    data = normalize_data(data)
    doc = Document()

    section = doc.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)

    template = data.get("template", "Classic Professional")

    contact = " | ".join(filter(None, [
        safe_text(data.get("email")),
        safe_text(data.get("phone")),
        safe_text(data.get("location")),
        safe_text(data.get("linkedin"))
    ]))

    photo_data = cropped_profile_photo(
        profile_photo_bytes(data.get("photo_base64", ""))
    )
    if photo_data:
        header = doc.add_table(rows=1, cols=2)
        header.autofit = False
        header.columns[0].width = Inches(5.35)
        header.columns[1].width = Inches(1.35)
        left_cell, right_cell = header.rows[0].cells

        p = left_cell.paragraphs[0]
        run = p.add_run(safe_text(data.get("name", "Your Name")))
        run.bold = True
        run.font.size = Pt(24)
        run.font.color.rgb = RGBColor(36, 71, 107)

        p = left_cell.add_paragraph(contact)
        for run in p.runs:
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor(113, 128, 150)

        picture_paragraph = right_cell.paragraphs[0]
        picture_paragraph.alignment = 2
        picture_paragraph.add_run().add_picture(
            io.BytesIO(photo_data), width=Inches(1.25), height=Inches(1.56)
        )
    else:
        p = doc.add_paragraph()
        run = p.add_run(safe_text(data.get("name", "Your Name")))
        run.bold = True
        run.font.size = Pt(24)
        run.font.color.rgb = RGBColor(36, 71, 107)

        p = doc.add_paragraph(contact)
        for run in p.runs:
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor(113, 128, 150)

    def add_heading(title):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)

        r = p.add_run(title.upper())
        r.bold = True
        r.font.size = Pt(10)

        if template == "Modern Minimalist":
            r.font.color.rgb = RGBColor(99, 141, 184)
        else:
            r.font.color.rgb = RGBColor(36, 71, 107)

    if safe_text(data.get("summary")):
        add_heading("Professional Summary")
        doc.add_paragraph(data["summary"])

    for key, config in SECTIONS.items():
        entries = data.get(key, [])

        if not entries:
            continue

        add_heading(config["title"])

        for item in entries:
            values = [
                safe_text(item.get(field))
                for field, _ in config["fields"]
                if safe_text(item.get(field))
            ]

            if not values:
                continue

            p = doc.add_paragraph()
            r = p.add_run(values[0])
            r.bold = True

            for value in values[1:]:
                doc.add_paragraph(value)

    if safe_text(data.get("skills")):
        add_heading("Skills")
        doc.add_paragraph(data["skills"])

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer


# =========================================================
# 9. CV PREVIEW
# =========================================================

def render_cv_preview(data, template):
    data = normalize_data(data)

    name = escape(safe_text(data.get("name", "Your Name")))

    contact = escape(" | ".join(filter(None, [
        safe_text(data.get("email")),
        safe_text(data.get("phone")),
        safe_text(data.get("location")),
        safe_text(data.get("linkedin"))
    ])))

    header_bg = NAVY if template == "Executive" else "#FFFFFF"
    header_color = "#FFFFFF" if template == "Executive" else NAVY

    border = (
        "border-left:5px solid #A9C8E8"
        if template == "Modern Minimalist"
        else "border-bottom:3px solid #24476B"
    )

    contact_color = (
        "#DCEAF7" if template == "Executive" else "#718096"
    )

    photo_data = cropped_profile_photo(
        profile_photo_bytes(data.get("photo_base64", ""))
    )

    if photo_data:
        photo_uri = "data:image/jpeg;base64," + base64.b64encode(photo_data).decode("utf-8")
        st.markdown(f"""
        <div style="
            display:flex;
            align-items:center;
            justify-content:space-between;
            gap:24px;
            background:{header_bg};
            padding:28px 32px;
            border-radius:10px;
            {border};
            margin-bottom:15px;
            min-height:190px;
            box-sizing:border-box;
        ">
            <div style="flex:1; min-width:0;">
                <h1 style="color:{header_color};margin:0 0 12px 0;font-size:clamp(25px,3vw,38px);line-height:1.15;overflow-wrap:anywhere;">
                    {name}
                </h1>
                <p style="color:{contact_color};margin:0;line-height:1.6;font-size:15px;overflow-wrap:anywhere;">
                    {contact}
                </p>
            </div>
            <img src="{photo_uri}" alt="Profile photo" style="
                display:block;
                width:130px;
                height:160px;
                min-width:130px;
                object-fit:cover;
                object-position:center;
                border-radius:8px;
                border:2px solid #DCEAF7;
            ">
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="
            background:{header_bg};
            padding:28px;
            border-radius:10px;
            {border};
            margin-bottom:15px">
            <h1 style="color:{header_color};margin:0">{name}</h1>
            <p style="color:{contact_color}">{contact}</p>
        </div>
        """, unsafe_allow_html=True)

    if safe_text(data.get("summary")):
        st.markdown("### PROFESSIONAL SUMMARY")
        st.markdown(
            f'<div class="cv-paper">{escape(data["summary"]).replace(chr(10), "<br>")}</div>',
            unsafe_allow_html=True
        )

    for key, config in SECTIONS.items():
        entries = data.get(key, [])

        if not entries:
            continue

        st.markdown(f"### {config['title'].upper()}")

        for item in entries:
            values = [
                safe_text(item.get(field))
                for field, _ in config["fields"]
                if safe_text(item.get(field))
            ]

            if values:
                st.markdown(f"""
                <div class="cv-paper">
                    <b style="color:#24476B">{escape(values[0])}</b>
                    <p>{'<br>'.join(escape(x) for x in values[1:])}</p>
                </div>
                """, unsafe_allow_html=True)

    if safe_text(data.get("skills")):
        st.markdown("### SKILLS")
        st.write(data["skills"])


# =========================================================
# 10. BUILDER STATE AND AI RESULT
# =========================================================

def reset_builder(data=None, editing_id=None, title=""):
    st.session_state.cv_data = normalize_data(data or {})
    st.session_state.editing_cv_id = editing_id
    st.session_state.editing_title = title
    st.session_state.builder_token += 1
    st.session_state.builder_initialized = False
    st.session_state.builder_draft = {}
    st.session_state.ai_result = ""
    st.session_state.ai_result_target = None


def initialize_builder():
    if st.session_state.builder_initialized:
        return

    data = normalize_data(st.session_state.cv_data)

    draft = {
        "name": safe_text(data.get("name")),
        "email": safe_text(data.get("email")),
        "phone": safe_text(data.get("phone")),
        "location": safe_text(data.get("location")),
        "linkedin": safe_text(data.get("linkedin")),
        "language": data.get("language", "English"),
        "summary": safe_text(data.get("summary")),
        "skills": safe_text(data.get("skills")),
        "photo_base64": safe_text(data.get("photo_base64"))
    }

    for key, config in SECTIONS.items():
        draft[key] = [
            {
                field: safe_text(item.get(field))
                for field, _ in config["fields"]
            }
            for item in data.get(key, [])
        ]

        if not draft[key]:
            draft[key] = [{}]

    st.session_state.builder_draft = draft
    st.session_state.builder_template = data.get(
        "template", TEMPLATES[0]
    )
    st.session_state.builder_initialized = True


def render_ai_result():
    result = st.session_state.ai_result
    target = st.session_state.ai_result_target

    if not result:
        return

    st.divider()
    st.subheader("✨ AI Generated Content")

    edited = st.text_area(
        "Review and edit the generated result",
        value=result,
        height=220,
        key=f"ai_editor_{st.session_state.builder_token}"
    )

    if st.button("Use This Content", type="primary"):

        if target:
            section, index = target

            if section == "summary":
                st.session_state.builder_draft["summary"] = edited

            elif section == "experience":
                entries = st.session_state.builder_draft["experience"]

                if index < len(entries):
                    entries[index]["description"] = edited

        st.session_state.ai_result = ""
        st.session_state.ai_result_target = None
        st.session_state.builder_token += 1
        st.rerun()


def render_entry_section(key):
    config = SECTIONS[key]
    draft = st.session_state.builder_draft
    entries = draft[key]
    token = st.session_state.builder_token

    st.subheader(config["title"])

    for index, item in enumerate(entries):

        with st.container(border=True):
            st.markdown(f"**{config['title']} {index + 1}**")

            for field, label in config["fields"]:
                widget_key = f"entry_{token}_{key}_{index}_{field}"

                if field in config["multiline"]:
                    item[field] = st.text_area(
                        label,
                        value=safe_text(item.get(field)),
                        key=widget_key,
                        height=100
                    )
                else:
                    item[field] = st.text_input(
                        label,
                        value=safe_text(item.get(field)),
                        key=widget_key
                    )

            if key == "experience":

                if st.button(
                    "✨ Improve this experience with AI",
                    key=f"ai_experience_{token}_{index}"
                ):

                    source = "\n".join(
                        f"{label}: {safe_text(item.get(field))}"
                        for field, label in config["fields"]
                        if safe_text(item.get(field))
                    )

                    try:
                        with st.spinner("BloomCV AI is improving your content..."):
                            result = generate_ai_content(
                                "Rewrite this work experience into concise, "
                                "professional CV bullet points. Preserve all facts.",
                                source,
                                draft["language"]
                            )

                        st.session_state.ai_result = result
                        st.session_state.ai_result_target = (
                            "experience", index
                        )

                    except Exception as e:
                        st.error(f"AI error: {e}")

            if st.button(
                f"Remove {config['title']} {index + 1}",
                key=f"remove_{token}_{key}_{index}"
            ):
                entries.pop(index)
                st.rerun()

    if st.button(
        f"+ Add {config['title']}",
        key=f"add_{token}_{key}"
    ):
        entries.append({})
        st.rerun()


# =========================================================
# 11. HOME PAGE
# =========================================================

if st.session_state.page == "home":

    st.markdown("""
    <div class="hero">
        <h1>Build Your Future,<br>One CV at a Time.</h1>
        <p>
        Create a professional, ATS-friendly CV that helps you
        present your potential and take the next step in your career.
        </p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)

    with c1:
        if st.button(
            "Create Your CV →",
            type="primary",
            use_container_width=True
        ):
            reset_builder()
            navigate("builder")
            st.rerun()

    with c2:
        if st.button("Explore Features", use_container_width=True):
            navigate("features")
            st.rerun()

    st.markdown(
        '<div class="section-title">Everything You Need to Grow</div>',
        unsafe_allow_html=True
    )

    features = [
        ("📝", "CV Builder", "Build your CV with multiple experience entries."),
        ("✨", "AI Assistant", "Improve your CV writing with AI."),
        ("🤖", "ATS Checker", "Review your CV and identify areas for improvement."),
        ("🎯", "Job Matcher", "Compare your CV with a job description."),
        ("💾", "My CV", "Save, edit, and manage your CV documents.")
    ]

    # Build compact HTML without leading indentation. This prevents
    # Markdown from interpreting indented child tags as a code block.
    feature_cards_html = "".join(
        (
            '<div class="home-feature-card">'
            f'<div class="feature-icon">{item[0]}</div>'
            f'<h3>{item[1]}</h3>'
            f'<p>{item[2]}</p>'
            '</div>'
        )
        for item in features
    )

    st.markdown(
        f'<div class="home-feature-grid">{feature_cards_html}</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-title">How BloomCV Works</div>',
        unsafe_allow_html=True
    )

    steps = st.columns(3)

    for col, item in zip(steps, [
        ("01", "Build", "Fill in your professional information."),
        ("02", "Improve", "Use AI to polish your CV content."),
        ("03", "Download", "Export your CV and get ready to apply.")
    ]):
        with col:
            st.markdown(f"""
            <div class="feature-card">
                <h2 style="color:#638DB8">{item[0]}</h2>
                <h3>{item[1]}</h3>
                <p>{item[2]}</p>
            </div>
            """, unsafe_allow_html=True)


# =========================================================
# 12. FEATURES PAGE
# =========================================================

elif st.session_state.page == "features":

    st.title("Explore BloomCV Features")

    details = [
        ("📝 CV Builder", "Create a professional CV with multiple entries for work, education, organizations, certifications, and projects."),
        ("🎨 CV Templates", "Choose Classic Professional, Modern Minimalist, or Executive designs."),
        ("✨ AI Writing Assistant", "Generate professional summaries and improve experience descriptions."),
        ("🤖 ATS Checker", "Analyze CV content, sections, contact details, and job keywords."),
        ("🎯 Job Matcher", "Compare your CV against a job description."),
        ("💾 My CV", "Save, revisit, edit, and manage your CV documents.")
    ]

    for title, description in details:
        st.markdown(f"""
        <div class="feature-card">
            <h3>{title}</h3>
            <p>{description}</p>
        </div>
        """, unsafe_allow_html=True)

    st.info(
        "BloomCV provides preliminary CV analysis, not official ATS results."
    )


# =========================================================
# 13. CREATE / EDIT CV
# =========================================================

elif st.session_state.page == "builder":

    initialize_builder()

    draft = st.session_state.builder_draft
    token = st.session_state.builder_token
    editing_id = st.session_state.editing_cv_id

    st.title("Create Your CV")

    if editing_id:
        st.info("Editing an existing CV.")
    else:
        st.write("Complete the sections below to build your professional CV.")

    st.subheader("Personal Information")

    c1, c2 = st.columns(2)

    with c1:
        draft["name"] = st.text_input(
            "Full Name", draft["name"], key=f"name_{token}"
        )
        draft["email"] = st.text_input(
            "Email Address", draft["email"], key=f"email_{token}"
        )
        draft["phone"] = st.text_input(
            "Phone Number", draft["phone"], key=f"phone_{token}"
        )

    with c2:
        draft["location"] = st.text_input(
            "Location", draft["location"], key=f"location_{token}"
        )
        draft["linkedin"] = st.text_input(
            "LinkedIn / Portfolio URL",
            draft["linkedin"],
            key=f"linkedin_{token}"
        )
        draft["language"] = st.selectbox(
            "CV Language",
            ["English", "Indonesian"],
            index=0 if draft["language"] == "English" else 1,
            key=f"language_{token}"
        )

    st.markdown("**Profile Photo (Optional)**")
    uploaded_photo = st.file_uploader(
        "Upload a profile photo",
        type=["jpg", "jpeg", "png"],
        key=f"profile_photo_{token}",
        help="JPG or PNG. The photo is resized before being saved with your CV."
    )

    if uploaded_photo is not None:
        try:
            draft["photo_base64"] = process_profile_photo(uploaded_photo)
            st.success("Profile photo added to this CV.")
        except ValueError as photo_error:
            st.error(str(photo_error))

    if draft.get("photo_base64"):
        photo_preview_col, photo_action_col = st.columns([1, 3])
        with photo_preview_col:
            st.image(profile_photo_bytes(draft["photo_base64"]), width=120)
        with photo_action_col:
            st.caption("Current profile photo")
            if st.button("Remove Photo", key=f"remove_photo_{token}"):
                draft["photo_base64"] = ""
                st.session_state.builder_token += 1
                st.rerun()

    st.divider()
    st.subheader("Professional Summary")

    draft["summary"] = st.text_area(
        "Write a short professional introduction",
        draft["summary"],
        height=120,
        key=f"summary_{token}"
    )

    if st.button("✨ Generate Professional Summary with AI"):

        source = f"""
Name: {draft['name']}
Education: {json.dumps(draft['education'], ensure_ascii=False)}
Experience: {json.dumps(draft['experience'], ensure_ascii=False)}
Skills: {draft['skills']}
Current summary: {draft['summary']}
"""

        try:
            with st.spinner("BloomCV AI is writing your summary..."):
                result = generate_ai_content(
                    "Create a concise professional summary for a CV. "
                    "Use only the facts supplied.",
                    source,
                    draft["language"]
                )

            st.session_state.ai_result = result
            st.session_state.ai_result_target = ("summary", None)

        except Exception as e:
            st.error(f"AI error: {e}")

    render_ai_result()

    st.divider()

    for key in SECTIONS:
        render_entry_section(key)
        st.divider()

    draft["skills"] = st.text_area(
        "Skills",
        draft["skills"],
        height=100,
        key=f"skills_{token}"
    )

    st.subheader("Choose Your CV Template")

    template = st.selectbox(
        "CV Design",
        TEMPLATES,
        index=TEMPLATES.index(st.session_state.builder_template)
        if st.session_state.builder_template in TEMPLATES else 0,
        key=f"template_{token}"
    )

    st.session_state.builder_template = template

    descriptions = {
        "Classic Professional": "Formal and structured. Suitable for corporate applications.",
        "Modern Minimalist": "Clean typography, subtle accents, and generous whitespace.",
        "Executive": "Premium navy styling and highlighted sections."
    }

    st.caption(descriptions[template])

    if st.button("Generate CV", type="primary", use_container_width=True):

        data = {
            "name": draft["name"],
            "email": draft["email"],
            "phone": draft["phone"],
            "location": draft["location"],
            "linkedin": draft["linkedin"],
            "language": draft["language"],
            "summary": draft["summary"],
            "skills": draft["skills"],
            "photo_base64": draft.get("photo_base64", ""),
            "template": template
        }

        for key, config in SECTIONS.items():
            valid = []

            for item in draft[key]:
                cleaned = {
                    field: safe_text(item.get(field))
                    for field, _ in config["fields"]
                }

                if any(cleaned.values()):
                    valid.append(cleaned)

            data[key] = valid

        st.session_state.cv_data = data
        st.success("Your CV has been generated!")
        st.rerun()

    if st.session_state.cv_data:

        data = normalize_data(st.session_state.cv_data)
        selected_template = data.get("template", TEMPLATES[0])

        st.divider()
        st.subheader("CV Preview")
        render_cv_preview(data, selected_template)

        st.divider()
        st.subheader("Download Your CV")

        a, b = st.columns(2)

        with a:
            st.download_button(
                "Download PDF",
                create_cv_pdf(data, selected_template),
                file_name="BloomCV.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        with b:
            st.download_button(
                "Download Word",
                create_cv_docx(data),
                file_name="BloomCV.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )

        st.divider()
        st.subheader("Save Your CV")

        default_title = (
            st.session_state.editing_title
            if editing_id
            else safe_text(data.get("name")) + " - CV"
        )

        title = st.text_input(
            "CV Name",
            value=default_title or "My CV",
            key=f"cv_title_{token}"
        )

        if editing_id:

            if st.button(
                "Update CV",
                type="primary",
                use_container_width=True
            ):
                if not safe_text(title):
                    st.warning("Please enter a CV name.")
                else:
                    update_cv(editing_id, title, data)
                    reset_builder()
                    navigate("mycv")
                    st.rerun()

            if st.button("Cancel Editing"):
                reset_builder()
                navigate("mycv")
                st.rerun()

        else:

            if st.button(
                "Save to My CV",
                type="primary",
                use_container_width=True
            ):
                if not safe_text(title):
                    st.warning("Please enter a CV name.")
                else:
                    save_cv(title, data)
                    st.success# =========================================================
# 14. AI ASSISTANT PAGE
# =========================================================

elif st.session_state.page == "assistant":

    st.title("✨ BloomCV AI Assistant")

    st.write(
        "Create professional CV content and send it directly "
        "to the matching section in your BloomCV."
    )

    st.markdown("""
    <div class="feature-card">
        <h3>🌸 Write with confidence</h3>
        <p>
        Generate professional summaries, improve work and organization
        experience, and write project descriptions. Review the result
        before applying it to your CV.
        </p>
    </div>
    """, unsafe_allow_html=True)

    task = st.selectbox(
        "What would you like to create?",
        [
            "Professional Summary",
            "Work Experience",
            "Organization Experience",
            "Project Description",
            "Improve Existing Writing"
        ],
        key="assistant_task"
    )

    language = st.selectbox(
        "Writing Language",
        ["English", "Indonesian"],
        key="assistant_language"
    )

    payload = {}

    if task == "Professional Summary":

        background = st.text_area(
            "Educational Background",
            key="assistant_education"
        )
        experience = st.text_area(
            "Work / Organization Experience",
            key="assistant_experience"
        )
        skills = st.text_area(
            "Skills and Strengths",
            key="assistant_skills"
        )
        objective = st.text_area(
            "Career Objective (Optional)",
            key="assistant_objective"
        )

        prompt = f"""
Education: {background}
Experience: {experience}
Skills: {skills}
Career Objective: {objective}
"""
        payload = {"target": "summary"}

    elif task == "Work Experience":

        position = st.text_input(
            "Job Title", key="assistant_job_position"
        )
        company = st.text_input(
            "Company Name", key="assistant_job_company"
        )
        location = st.text_input(
            "Location", key="assistant_job_location"
        )
        period = st.text_input(
            "Employment Period", key="assistant_job_period"
        )
        responsibilities = st.text_area(
            "Responsibilities and Achievements",
            height=160,
            key="assistant_job_responsibilities"
        )

        prompt = f"""
Position: {position}
Company: {company}
Location: {location}
Period: {period}
Responsibilities and Achievements: {responsibilities}
"""
        payload = {
            "target": "experience",
            "position": position,
            "company": company,
            "location": location,
            "period": period
        }

    elif task == "Organization Experience":

        organization = st.text_input(
            "Organization Name", key="assistant_org_name"
        )
        role = st.text_input(
            "Your Position", key="assistant_org_role"
        )
        period = st.text_input(
            "Period", key="assistant_org_period"
        )
        responsibilities = st.text_area(
            "Activities and Responsibilities",
            height=160,
            key="assistant_org_responsibilities"
        )

        prompt = f"""
Organization: {organization}
Position: {role}
Period: {period}
Responsibilities: {responsibilities}
"""
        payload = {
            "target": "organization",
            "organization": organization,
            "position": role,
            "period": period
        }

    elif task == "Project Description":

        project = st.text_input(
            "Project Name", key="assistant_project_name"
        )
        role = st.text_input(
            "Your Role", key="assistant_project_role"
        )
        period = st.text_input(
            "Period", key="assistant_project_period"
        )
        link = st.text_input(
            "Project Link (Optional)", key="assistant_project_link"
        )
        description = st.text_area(
            "Project Description and Results",
            height=160,
            key="assistant_project_description"
        )

        prompt = f"""
Project: {project}
Role: {role}
Period: {period}
Project Link: {link}
Description and Results: {description}
"""
        payload = {
            "target": "projects",
            "name": project,
            "role": role,
            "period": period,
            "link": link
        }

    else:

        prompt = st.text_area(
            "Your Existing CV Content",
            height=200,
            placeholder="Paste your existing writing here...",
            key="assistant_existing_text"
        )

        target_choice = st.selectbox(
            "Where should this content be applied?",
            [
                "Professional Summary",
                "Work Experience",
                "Organization Experience",
                "Project Description"
            ],
            key="assistant_existing_target"
        )

        target_map = {
            "Professional Summary": "summary",
            "Work Experience": "experience",
            "Organization Experience": "organization",
            "Project Description": "projects"
        }

        payload = {"target": target_map[target_choice]}

    if st.button(
        "✨ Generate with AI",
        type="primary",
        use_container_width=True
    ):

        if not safe_text(prompt):
            st.warning("Please complete at least one information field.")

        else:
            try:
                with st.spinner("BloomCV AI is writing..."):
                    result = generate_ai_content(
                        task,
                        prompt,
                        language
                    )

                st.session_state.assistant_result = result
                st.session_state.assistant_payload = payload.copy()
                st.session_state.assistant_generation += 1

            except Exception as e:
                st.error(f"AI request failed: {e}")

    if st.session_state.assistant_result:

        st.divider()
        st.subheader("Your Generated Content")

        edited = st.text_area(
            "Review and edit your result before applying",
            value=st.session_state.assistant_result,
            height=250,
            key=f"assistant_result_{st.session_state.assistant_generation}"
        )

        st.download_button(
            "Download Generated Content",
            data=edited,
            file_name="BloomCV_AI_Content.txt",
            mime="text/plain",
            use_container_width=True
        )

        st.caption(
            "Always verify that the generated content accurately "
            "reflects your real experience."
        )

        st.markdown("### Apply to Your CV")

        apply_mode = st.radio(
            "How would you like to apply this content?",
            ["Add as a new entry", "Replace the latest matching entry"],
            horizontal=True,
            key=f"assistant_apply_mode_{st.session_state.assistant_generation}"
        )

        target = st.session_state.get("assistant_payload", {}).get(
            "target", "summary"
        )

        if target == "summary":
            st.info("This content will be placed in Professional Summary.")
        else:
            st.info(
                f"This content will be placed in "
                f"{SECTIONS[target]['title']}."
            )

        if st.button(
            "Apply to My CV →",
            type="primary",
            use_container_width=True
        ):

            # Initialize or preserve the current CV draft.
            initialize_builder()
            draft = st.session_state.builder_draft
            payload_to_apply = st.session_state.get(
                "assistant_payload", {}
            )

            target = payload_to_apply.get("target", "summary")

            if target == "summary":

                current = safe_text(draft.get("summary"))

                if apply_mode == "Replace the latest matching entry":
                    draft["summary"] = edited
                else:
                    draft["summary"] = (
                        current + "\n\n" + edited
                        if current else edited
                    )

            else:

                new_entry = {}

                if target == "experience":
                    new_entry = {
                        "position": safe_text(payload_to_apply.get("position")),
                        "company": safe_text(payload_to_apply.get("company")),
                        "location": safe_text(payload_to_apply.get("location")),
                        "period": safe_text(payload_to_apply.get("period")),
                        "description": edited
                    }

                elif target == "organization":
                    new_entry = {
                        "organization": safe_text(payload_to_apply.get("organization")),
                        "position": safe_text(payload_to_apply.get("position")),
                        "period": safe_text(payload_to_apply.get("period")),
                        "description": edited
                    }

                elif target == "projects":
                    new_entry = {
                        "name": safe_text(payload_to_apply.get("name")),
                        "role": safe_text(payload_to_apply.get("role")),
                        "period": safe_text(payload_to_apply.get("period")),
                        "description": edited,
                        "link": safe_text(payload_to_apply.get("link"))
                    }

                entries = draft.setdefault(target, [])

                if apply_mode == "Replace the latest matching entry" and entries:
                    entries[-1] = {
                        **entries[-1],
                        **new_entry
                    }
                else:
                    entries.append(new_entry)

            # Increment widget keys so the builder reflects the updated draft.
            st.session_state.builder_token += 1
            st.session_state.ai_result = ""
            st.session_state.ai_result_target = None
            st.session_state.assistant_result = ""
            st.session_state.page = "builder"

            st.success("Content applied to your CV.")
            st.rerun()



# =========================================================
# 15. ATS CHECKER
# =========================================================

elif st.session_state.page == "ats":

    st.title("ATS Checker")

    st.write(
        "Review your CV and identify areas that may need improvement."
    )

    uploaded = st.file_uploader(
        "Upload your CV",
        type=["pdf", "docx"],
        key="ats_upload"
    )

    jd = st.text_area(
        "Optional: Paste the job description",
        height=180
    )

    if st.button("Analyze My CV", type="primary"):

        if uploaded is None:
            st.warning("Please upload your CV first.")

        else:
            text = extract_uploaded_text(uploaded)

            if not text.strip():
                st.error(
                    "Could not extract text. Scanned PDFs may require OCR."
                )

            else:
                lower = text.lower()

                sections = {
                    "Professional Summary": ["summary", "profile", "about me"],
                    "Work Experience": ["experience", "employment", "work history"],
                    "Education": ["education", "academic", "university"],
                    "Skills": ["skills", "technical skills", "competencies"],
                    "Certifications": ["certification", "certifications"],
                    "Projects": ["projects", "project experience"]
                }

                results = {
                    key: any(term in lower for term in terms)
                    for key, terms in sections.items()
                }

                email_found = bool(re.search(
                    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
                    text
                ))

                phone_found = bool(re.search(
                    r"(\+?\d[\d\s().-]{7,}\d)",
                    text
                ))

                word_count = len(text.split())

                section_score = (
                    sum(results.values()) / len(results) * 60
                )

                contact_score = (
                    (20 if email_found else 0) +
                    (10 if phone_found else 0)
                )

                length_score = (
                    10 if 250 <= word_count <= 900
                    else 5 if word_count >= 100
                    else 0
                )

                total_score = round(
                    section_score + contact_score + length_score
                )

                st.divider()
                st.subheader("Analysis Results")

                a, b, c = st.columns(3)

                a.metric("Preliminary Score", f"{total_score}/100")
                b.metric("Word Count", word_count)
                c.metric(
                    "Sections Found",
                    f"{sum(results.values())}/{len(sections)}"
                )

                st.progress(total_score / 100)

                for section, found in results.items():
                    if found:
                        st.success(f"✓ {section} detected")
                    else:
                        st.warning(f"○ {section} not detected")

                if email_found:
                    st.success("Email address detected.")
                else:
                    st.warning("Email address not detected.")

                if phone_found:
                    st.success("Phone number detected.")
                else:
                    st.warning("Phone number not detected.")

                if word_count < 250:
                    st.warning("Your CV may be too short.")
                elif word_count > 900:
                    st.warning("Consider making your CV more concise.")
                else:
                    st.success(
                        "Your CV length is within the suggested range."
                    )

                if jd.strip():

                    jd_words = set(re.findall(
                        r"\b[a-zA-Z][a-zA-Z0-9+#.-]{2,}\b",
                        jd.lower()
                    ))

                    cv_words = set(re.findall(
                        r"\b[a-zA-Z][a-zA-Z0-9+#.-]{2,}\b",
                        lower
                    ))

                    stopwords = {
                        "the", "and", "for", "with", "from", "this",
                        "that", "you", "your", "are", "our", "will",
                        "have", "has", "who", "all", "can", "job",
                        "role", "work", "years", "year"
                    }

                    jd_words -= stopwords
                    matched = jd_words & cv_words
                    missing = jd_words - cv_words

                    score = (
                        len(matched) / len(jd_words) * 100
                        if jd_words else 0
                    )

                    st.subheader("Job Description Keywords")
                    st.metric("Keyword Overlap", f"{score:.1f}%")

                    st.write("**Matched keywords:**")
                    st.write(
                        ", ".join(sorted(matched))
                        or "No matches found."
                    )

                    st.write("**Potentially missing keywords:**")
                    st.write(
                        ", ".join(sorted(missing))
                        or "No major missing terms."
                    )

                st.info(
                    "This is a rule-based preliminary assessment, "
                    "not an official ATS score."
                )


# =========================================================
# 16. JOB MATCHER
# =========================================================

elif st.session_state.page == "matcher":

    st.title("Job Matcher")

    st.write(
        "Compare your CV with a job description to identify "
        "relevant and potentially missing qualifications."
    )

    uploaded = st.file_uploader(
        "Upload your CV",
        type=["pdf", "docx"],
        key="matcher_upload"
    )

    position = st.text_input("Job Position")
    company = st.text_input("Company Name")

    jd = st.text_area(
        "Paste the Job Description",
        height=220
    )

    if st.button("Match My CV", type="primary"):

        if uploaded is None or not jd.strip():
            st.warning(
                "Please upload your CV and enter a job description."
            )

        else:
            cv_text = extract_uploaded_text(uploaded).lower()

            if not cv_text.strip():
                st.error(
                    "Could not extract CV text. Scanned PDFs may require OCR."
                )

            else:
                stopwords = {
                    "the", "and", "for", "with", "from", "this",
                    "that", "you", "your", "are", "our", "will",
                    "have", "has", "who", "all", "can", "job",
                    "role", "work", "years", "year", "responsible",
                    "including", "such", "must", "ability"
                }

                jd_words = set(re.findall(
                    r"\b[a-zA-Z][a-zA-Z0-9+#.-]{2,}\b",
                    jd.lower()
                ))

                cv_words = set(re.findall(
                    r"\b[a-zA-Z][a-zA-Z0-9+#.-]{2,}\b",
                    cv_text
                ))

                jd_words -= stopwords
                matched = jd_words & cv_words
                missing = jd_words - cv_words

                keyword_score = (
                    len(matched) / len(jd_words) * 100
                    if jd_words else 0
                )

                skill_categories = {
                    "Technical Skills": [
                        "python", "excel", "sql", "power bi",
                        "data analysis", "programming", "javascript",
                        "accounting", "financial analysis", "qgis",
                        "autocad", "project management"
                    ],
                    "Communication Skills": [
                        "communication", "presentation", "writing",
                        "negotiation", "teamwork", "collaboration"
                    ],
                    "Management Skills": [
                        "leadership", "planning", "management",
                        "coordination", "problem solving"
                    ],
                    "Digital Skills": [
                        "digital marketing", "social media",
                        "content creation", "seo", "design",
                        "canva", "analytics"
                    ]
                }

                skill_results = {}

                for category, skills in skill_categories.items():

                    relevant = [
                        skill for skill in skills
                        if skill in jd.lower()
                    ]

                    found = [
                        skill for skill in relevant
                        if skill in cv_text
                    ]

                    skill_results[category] = {
                        "relevant": relevant,
                        "found": found
                    }

                relevant_count = sum(
                    len(x["relevant"])
                    for x in skill_results.values()
                )

                found_count = sum(
                    len(x["found"])
                    for x in skill_results.values()
                )

                skill_score = (
                    found_count / relevant_count * 100
                    if relevant_count else keyword_score
                )

                overall_score = round(
                    keyword_score * 0.7 + skill_score * 0.3
                )

                st.divider()
                st.subheader("Matching Results")

                if position:
                    st.write(f"**Position:** {position}")

                if company:
                    st.write(f"**Company:** {company}")

                a, b, c = st.columns(3)

                a.metric("Overall Match", f"{overall_score}%")
                b.metric("Keyword Match", f"{keyword_score:.1f}%")
                c.metric("Skill Match", f"{skill_score:.1f}%")

                st.progress(overall_score / 100)

                st.subheader("Matched Keywords")
                st.success(
                    ", ".join(sorted(matched))
                    if matched else "No matches found."
                )

                st.subheader("Potentially Missing Keywords")
                st.warning(
                    ", ".join(sorted(missing))
                    if missing else "No missing keywords."
                )

                st.subheader("Skill Category Analysis")

                for category, result in skill_results.items():

                    with st.expander(category):

                        st.write("**Skills in job description:**")
                        st.write(
                            ", ".join(result["relevant"])
                            if result["relevant"]
                            else "No relevant skills found."
                        )

                        st.write("**Skills found in your CV:**")
                        st.write(
                            ", ".join(result["found"])
                            if result["found"]
                            else "No matches found."
                        )

                st.subheader("Recommendations")

                if overall_score >= 75:
                    st.success(
                        "Your CV has relatively strong keyword overlap "
                        "with this job description."
                    )

                elif overall_score >= 50:
                    st.info(
                        "Consider strengthening your CV with relevant "
                        "experience and skills."
                    )

                else:
                    st.warning(
                        "Your CV currently has limited keyword overlap. "
                        "Review the job requirements and your CV content."
                    )

                st.info(
                    "This score uses keyword overlap and predefined skill "
                    "categories. It is not an official ATS result. "
                    "Only include skills and experience you genuinely have."
                )


# =========================================================
# 17. MY CV
# =========================================================

elif st.session_state.page == "mycv":

    st.title("My CV")

    st.write(
        "Your personal space to manage the CV documents you have saved."
    )

    records = get_cvs()

    st.metric("Saved CV Documents", len(records))

    if not records:

        st.markdown("""
        <div class="feature-card">
            <h2>📄</h2>
            <h3>No CV saved yet</h3>
            <p>
            Start creating your professional CV and save it here
            to access it again later.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Create Your First CV", type="primary"):
            reset_builder()
            navigate("builder")
            st.rerun()

    else:

        st.markdown("### Your CV Collection")

        for record in records:

            cv_id, title, data_json, created_at = record

            try:
                data = json.loads(data_json)
            except Exception:
                data = {}

            with st.container(border=True):

                c1, c2, c3, c4 = st.columns([2.2, 1, 1, 1])

                with c1:
                    st.subheader(title)
                    st.caption(f"Saved on {created_at}")
                    st.write(
                        safe_text(data.get("name", "Unnamed Candidate"))
                    )

                with c2:
                    if st.button("View CV", key=f"view_{cv_id}"):
                        st.session_state.selected_cv = cv_id
                        st.rerun()

                with c3:
                    if st.button("Edit CV", key=f"edit_{cv_id}"):
                        reset_builder(data, cv_id, title)
                        st.session_state.selected_cv = None
                        navigate("builder")
                        st.rerun()

                with c4:
                    if st.button("Delete", key=f"delete_{cv_id}"):
                        st.session_state.confirm_delete = cv_id
                        st.rerun()

                if st.session_state.confirm_delete == cv_id:

                    st.warning(f"Delete '{title}'?")

                    x, y = st.columns(2)

                    with x:
                        if st.button(
                            "Yes, delete",
                            key=f"yes_delete_{cv_id}",
                            type="primary"
                        ):
                            delete_cv(cv_id)
                            st.session_state.confirm_delete = None

                            if st.session_state.selected_cv == cv_id:
                                st.session_state.selected_cv = None

                            st.rerun()

                    with y:
                        if st.button(
                            "Cancel",
                            key=f"cancel_delete_{cv_id}"
                        ):
                            st.session_state.confirm_delete = None
                            st.rerun()

        if st.session_state.selected_cv:

            selected = get_cv(st.session_state.selected_cv)

            if selected:

                st.divider()
                st.subheader("CV Details")

                saved_data = normalize_data(
                    json.loads(selected[2])
                )

                saved_template = saved_data.get(
                    "template", TEMPLATES[0]
                )

                render_cv_preview(saved_data, saved_template)

                x, y = st.columns(2)

                with x:
                    st.download_button(
                        "Download PDF",
                        create_cv_pdf(saved_data, saved_template),
                        file_name="BloomCV_Saved.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )

                with y:
                    st.download_button(
                        "Download Word",
                        create_cv_docx(saved_data),
                        file_name="BloomCV_Saved.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True
                    )

                if st.button("Close CV Details"):
                    st.session_state.selected_cv = None
                    st.rerun()

    st.divider()

    st.caption("Your CVs are stored in your private Supabase account database.")


# =========================================================
# 18. FOOTER
# =========================================================

st.markdown("""
<div class="footer">
    <span style="color:#24476B;font-weight:800;font-size:16px">
        🌸 BloomCV
    </span>
    <br>
    Build your future, one CV at a time.
</div>
""", unsafe_allow_html=True)
