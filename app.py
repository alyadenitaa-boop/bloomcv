
import streamlit as st
import sqlite3
import json
import re
import io
from datetime import datetime
from html import escape

from google import genai
from pypdf import PdfReader
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    HRFlowable, Table, TableStyle, KeepTogether
)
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

DB_PATH = "bloomcv.db"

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

ENTRY_SECTIONS = {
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
# 2. DATABASE
# =========================================================

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS cvs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            data TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def save_cv(title, data):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO cvs (title, data, created_at) VALUES (?, ?, ?)",
        (
            title,
            json.dumps(data, ensure_ascii=False),
            datetime.now().strftime("%d %B %Y, %H:%M")
        )
    )
    conn.commit()
    conn.close()


def update_cv(cv_id, title, data):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "UPDATE cvs SET title = ?, data = ? WHERE id = ?",
        (title, json.dumps(data, ensure_ascii=False), cv_id)
    )
    conn.commit()
    conn.close()


def get_cvs():
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT id, title, data, created_at FROM cvs ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return rows


def get_cv(cv_id):
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT id, title, data, created_at FROM cvs WHERE id = ?",
        (cv_id,)
    ).fetchone()
    conn.close()
    return row


def delete_cv(cv_id):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM cvs WHERE id = ?", (cv_id,))
    conn.commit()
    conn.close()


init_db()


# =========================================================
# 3. SESSION STATE
# =========================================================

defaults = {
    "page": "home",
    "cv_data": {},
    "selected_cv": None,
    "editing_cv_id": None,
    "editing_title": "",
    "confirm_delete": None,
    "builder_token": 0,
    "builder_initialized": False,
    "builder_draft": {},
    "builder_template": "Classic Professional",
    "ai_result": "",
    "ai_result_target": None,
    "ai_result_source": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def navigate(page):
    st.session_state.page = page


# =========================================================
# 4. DATA HELPERS
# =========================================================

def safe_text(value):
    return str(value).strip() if value else ""


def normalize_entries(data, key):
    value = data.get(key, [])

    if isinstance(value, list):
        return [item for item in value if isinstance(item, dict)]

    if isinstance(value, str) and value.strip():
        return [{"description": value.strip()}]

    return []


def normalize_cv_data(data):
    result = dict(data or {})

    for key in ENTRY_SECTIONS:
        result[key] = normalize_entries(result, key)

    return result


def display_entry(item, section_key):
    field_order = {
        "experience": [
            "position", "company", "location", "period", "description"
        ],
        "education": [
            "degree", "institution", "location",
            "period", "gpa", "description"
        ],
        "organization": [
            "position", "organization", "period", "description"
        ],
        "certifications": [
            "name", "issuer", "date", "description"
        ],
        "projects": [
            "name", "role", "period", "description", "link"
        ]
    }

    return [
        safe_text(item.get(field))
        for field in field_order[section_key]
        if safe_text(item.get(field))
    ]


def extract_uploaded_text(uploaded_file):
    if uploaded_file is None:
        return ""

    try:
        if uploaded_file.name.lower().endswith(".pdf"):
            reader = PdfReader(uploaded_file)
            return "\n".join(
                page.extract_text() or "" for page in reader.pages
            )

        if uploaded_file.name.lower().endswith(".docx"):
            doc = Document(uploaded_file)
            paragraphs = [p.text for p in doc.paragraphs]

            for table in doc.tables:
                for row in table.rows:
                    paragraphs.extend(
                        cell.text for cell in row.cells
                    )

            return "\n".join(paragraphs)

    except Exception:
        return ""

    return ""


# =========================================================
# 5. GEMINI AI WRITING ASSISTANT
# =========================================================

def get_ai_client():
    api_key = st.secrets.get("GEMINI_API_KEY", "")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY belum ditemukan di Streamlit Secrets. "
            "Tambahkan GEMINI_API_KEY pada Settings > Secrets."
        )

    return genai.Client(api_key=api_key)


def generate_ai_content(task, prompt, language="English"):
    if not safe_text(prompt):
        raise ValueError("Please provide information first.")

    client = get_ai_client()

    instructions = """
You are BloomCV AI, a professional CV writing assistant.

Your job is to help users write professional, accurate,
concise, and ATS-friendly CV content.

Rules:
1. Never invent work experience, education, skills, qualifications,
   achievements, metrics, or responsibilities.
2. Only use facts provided by the user.
3. Do not fabricate numbers or percentages.
4. Improve wording, clarity, grammar, and professional tone.
5. Use action verbs when appropriate.
6. Make content concise and easy to scan.
7. Avoid generic exaggerated statements.
8. If information is insufficient, write a careful version
   without adding unsupported facts.
9. Follow the requested language.
10. Return only the final CV content.
"""

    model = st.secrets.get(
        "GEMINI_MODEL",
        "gemini-2.5-flash"
    )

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

    if not result:
        raise ValueError(
            "Gemini tidak menghasilkan teks. "
            "Silakan coba lagi dengan informasi yang lebih lengkap."
        )

    return result.strip()
