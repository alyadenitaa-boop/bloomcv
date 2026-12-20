
import streamlit as st
import sqlite3
import json
import re
import io
from datetime import datetime
from html import escape

from openai import OpenAI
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
# 5. OPENAI AI WRITING ASSISTANT
# =========================================================

def get_ai_client():
    api_key = st.secrets.get("OPENAI_API_KEY")

    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY belum ditemukan di Streamlit Secrets."
        )

    return OpenAI(api_key=api_key)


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

    model = st.secrets.get("OPENAI_MODEL", "gpt-6.2-sol")

    response = client.responses.create(
        model=model,
        instructions=instructions,
        input=f"""
TASK:
{task}

LANGUAGE:
{language}

USER INFORMATION:
{prompt}
"""
    )

    return response.output_text.strip()


# =========================================================
# 6. CSS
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
    padding: 8px 0 16px 0;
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
    margin: 12px 0 30px 0;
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

.feature-card {
    min-height: 155px;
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

    .brand-name {
        font-size: 26px;
    }

    .hero {
        padding: 35px 25px;
    }

    .hero h1 {
        font-size: 32px;
    }
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 7. HEADER AND NAVIGATION
# =========================================================

st.markdown("""
<div class="brand-header">
    <span class="brand-icon">🌸</span>
    <span class="brand-name">BloomCV</span>
</div>
""", unsafe_allow_html=True)

pages = [
    ("Home", "home"),
    ("Features", "features"),
    ("Create CV", "builder"),
    ("AI Assistant", "assistant"),
    ("ATS Checker", "ats"),
    ("Job Matcher", "matcher"),
    ("My CV", "mycv")
]

nav_columns = st.columns([0.9, 0.9, 1.05, 1.15, 1.05, 1.05, 0.8])

for column, (label, page) in zip(nav_columns, pages):
    with column:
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
# 8. PDF EXPORT
# =========================================================

def create_cv_pdf(data, template="Classic Professional"):
    data = normalize_cv_data(data)
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.7 * cm,
        leftMargin=1.7 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm
    )

    navy = colors.HexColor(NAVY)
    dusty = colors.HexColor(DUSTY)
    soft = colors.HexColor(SOFT)
    light = colors.HexColor(ICE)
    dark = colors.HexColor(TEXT)
    grey = colors.HexColor(MUTED)

    styles = getSampleStyleSheet()

    name_style = ParagraphStyle(
        "CVName",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=27,
        textColor=navy,
        alignment=0,
        spaceAfter=5
    )

    heading_style = ParagraphStyle(
        "CVHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=14,
        textColor=dusty if template == "Modern Minimalist" else navy,
        spaceBefore=12,
        spaceAfter=5
    )

    body_style = ParagraphStyle(
        "CVBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=8.7,
        leading=12,
        textColor=dark,
        spaceAfter=3
    )

    small_style = ParagraphStyle(
        "CVSmall",
        parent=body_style,
        fontSize=8,
        textColor=grey
    )

    item_style = ParagraphStyle(
        "CVItem",
        parent=body_style,
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=13,
        spaceBefore=4
    )

    story = []

    name = escape(safe_text(data.get("name", "Your Name")))

    contact = escape(" | ".join([
        safe_text(data.get("email")),
        safe_text(data.get("phone")),
        safe_text(data.get("location")),
        safe_text(data.get("linkedin"))
    ]))

    if template == "Executive":
        header_name_style = ParagraphStyle(
            "ExecutiveHeaderName",
            parent=name_style,
            textColor=colors.white,
            fontSize=23
        )

        header_contact_style = ParagraphStyle(
            "ExecutiveContact",
            parent=small_style,
            textColor=colors.HexColor("#DCEAF7")
        )

        header = Table(
            [[Paragraph(name, header_name_style)],
             [Paragraph(contact, header_contact_style)]],
            colWidths=[17.1 * cm]
        )

        header.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), navy),
            ("LEFTPADDING", (0, 0), (-1, -1), 14),
            ("RIGHTPADDING", (0, 0), (-1, -1), 14),
            ("TOPPADDING", (0, 0), (-1, 0), 15),
            ("BOTTOMPADDING", (0, -1), (-1, -1), 13)
        ]))

        story.extend([header, Spacer(1, 12)])

    elif template == "Modern Minimalist":
        story.append(Paragraph(name, name_style))
        story.append(Paragraph(contact, small_style))
        story.append(Spacer(1, 7))
        story.append(HRFlowable(
            width="100%", thickness=1, color=soft
        ))

    else:
        story.append(Paragraph(name, name_style))
        story.append(Paragraph(contact, small_style))
        story.append(Spacer(1, 7))
        story.append(HRFlowable(
            width="100%", thickness=2, color=navy
        ))

    if safe_text(data.get("summary")):
        story.append(Paragraph("PROFESSIONAL SUMMARY", heading_style))
        story.append(Paragraph(
            escape(data["summary"]).replace("\n", "<br/>"),
            body_style
        ))

    for key, config in ENTRY_SECTIONS.items():
        entries = normalize_entries(data, key)

        if not entries:
            continue

        story.append(Paragraph(
            escape(config["title"].upper()),
            heading_style
        ))

        if template == "Classic Professional":
            story.append(HRFlowable(
                width="100%", thickness=0.5, color=soft
            ))

        for item in entries:
            lines = display_entry(item, key)

            if not lines:
                continue

            content = [
                Paragraph(
                    f"<b>{escape(lines[0])}</b>",
                    item_style
                )
            ]

            for line in lines[1:]:
                content.append(Paragraph(
                    escape(line).replace("\n", "<br/>"),
                    body_style
                ))

            content.append(Spacer(1, 5))

            if template == "Executive":
                block = Table([[content]], colWidths=[16.8 * cm])
                block.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, -1), light),
                    ("BOX", (0, 0), (-1, -1), 0.4, soft),
                    ("LEFTPADDING", (0, 0), (-1, -1), 9),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
                ]))
                story.append(KeepTogether([block]))
            else:
                story.extend(content)

    if safe_text(data.get("skills")):
        story.append(Paragraph("SKILLS", heading_style))

        skills = [
            skill.strip()
            for skill in re.split(r"[,;\n]", data["skills"])
            if skill.strip()
        ]

        separator = "  •  " if template == "Executive" else " | "

        story.append(Paragraph(
            separator.join(escape(skill) for skill in skills),
            body_style
        ))

    doc.build(story)
    buffer.seek(0)
    return buffer


# =========================================================
# 9. WORD EXPORT
# =========================================================

def create_cv_docx(data):
    data = normalize_cv_data(data)
    doc = Document()

    template = data.get("template", "Classic Professional")

    navy = RGBColor(36, 71, 107)
    dusty = RGBColor(99, 141, 184)
    grey = RGBColor(113, 128, 150)

    section = doc.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)

    name = safe_text(data.get("name", "Your Name"))

    if template == "Executive":
        header_table = doc.add_table(rows=1, cols=1)
        cell = header_table.cell(0, 0)
        cell.text = ""

        shading = OxmlElement("w:shd")
        shading.set(qn("w:fill"), "24476B")
        cell._tc.get_or_add_tcPr().append(shading)

        paragraph = cell.paragraphs[0]
        run = paragraph.add_run(name)
        run.bold = True
        run.font.size = Pt(23)
        run.font.color.rgb = RGBColor(255, 255, 255)
        doc.add_paragraph()

    else:
        paragraph = doc.add_paragraph()
        run = paragraph.add_run(name)
        run.bold = True
        run.font.size = Pt(24 if template == "Modern Minimalist" else 22)
        run.font.color.rgb = navy

    contact = " | ".join([
        safe_text(data.get("email")),
        safe_text(data.get("phone")),
        safe_text(data.get("location")),
        safe_text(data.get("linkedin"))
    ])

    contact_paragraph = doc.add_paragraph(contact)

    for run in contact_paragraph.runs:
        run.font.size = Pt(9)
        run.font.color.rgb = grey

    if template == "Classic Professional":
        p_pr = contact_paragraph._p.get_or_add_pPr()
        borders = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "12")
        bottom.set(qn("w:color"), "24476B")
        borders.append(bottom)
        p_pr.append(borders)

    def add_heading(title):
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.space_before = Pt(10)
        paragraph.paragraph_format.space_after = Pt(4)

        run = paragraph.add_run(title.upper())
        run.bold = True
        run.font.size = Pt(10)
        run.font.color.rgb = (
            dusty if template == "Modern Minimalist" else navy
        )

        if template == "Classic Professional":
            p_pr = paragraph._p.get_or_add_pPr()
            borders = OxmlElement("w:pBdr")
            bottom = OxmlElement("w:bottom")
            bottom.set(qn("w:val"), "single")
            bottom.set(qn("w:sz"), "5")
            bottom.set(qn("w:color"), "A9C8E8")
            borders.append(bottom)
            p_pr.append(borders)

    if safe_text(data.get("summary")):
        add_heading("Professional Summary")
        doc.add_paragraph(data["summary"])

    for key, config in ENTRY_SECTIONS.items():
        entries = normalize_entries(data, key)

        if not entries:
            continue

        add_heading(config["title"])

        for item in entries:
            lines = display_entry(item, key)

            if not lines:
                continue

            paragraph = doc.add_paragraph()
            paragraph.paragraph_format.space_after = Pt(2)

            run = paragraph.add_run(lines[0])
            run.bold = True
            run.font.size = Pt(9.5)
            run.font.color.rgb = navy

            for line in lines[1:]:
                detail = doc.add_paragraph(line)
                detail.paragraph_format.space_after = Pt(2)

                for detail_run in detail.runs:
                    detail_run.font.size = Pt(9)

    if safe_text(data.get("skills")):
        add_heading("Skills")
        skills = [
            x.strip()
            for x in re.split(r"[,;\n]", data["skills"])
            if x.strip()
        ]
        doc.add_paragraph(" • ".join(skills))

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer


# =========================================================
# 10. CV PREVIEW
# =========================================================

def render_cv_preview(data, template):
    data = normalize_cv_data(data)

    name = escape(safe_text(data.get("name", "Your Name")))

    contact = escape(" | ".join([
        safe_text(data.get("email")),
        safe_text(data.get("phone")),
        safe_text(data.get("location")),
        safe_text(data.get("linkedin"))
    ]))

    if template == "Executive":
        st.markdown(f"""
        <div style="
            background:#24476B;color:white;
            padding:30px;border-radius:8px;margin-bottom:15px">
            <h1 style="color:white;margin:0">{name}</h1>
            <p style="color:#DCEAF7;margin-top:10px">{contact}</p>
        </div>
        """, unsafe_allow_html=True)

    elif template == "Modern Minimalist":
        st.markdown(f"""
        <div style="
            background:white;padding:30px;
            border-radius:8px;border-left:5px solid #A9C8E8;
            margin-bottom:15px">
            <h1 style="color:#24476B;margin:0">{name}</h1>
            <p style="color:#718096;margin-top:10px">{contact}</p>
        </div>
        """, unsafe_allow_html=True)

    else:
        st.markdown(f"""
        <div style="
            background:white;padding:25px;
            border-radius:8px;border-bottom:3px solid #24476B;
            margin-bottom:15px">
            <h1 style="color:#24476B;margin:0">{name}</h1>
            <p style="color:#718096;margin-top:10px">{contact}</p>
        </div>
        """, unsafe_allow_html=True)

    if safe_text(data.get("summary")):
        st.markdown("### PROFESSIONAL SUMMARY")
        st.markdown(
            f'<div class="cv-paper">{escape(data["summary"]).replace(chr(10), "<br>")}</div>',
            unsafe_allow_html=True
        )

    for key, config in ENTRY_SECTIONS.items():
        entries = normalize_entries(data, key)

        if not entries:
            continue

        st.markdown(f"### {config['title'].upper()}")

        for item in entries:
            lines = display_entry(item, key)

            if not lines:
                continue

            title = escape(lines[0])
            details = "<br>".join(escape(x) for x in lines[1:])

            if template == "Executive":
                background = "#F2F7FC"
                border = "1px solid #DCEAF7"
            elif template == "Modern Minimalist":
                background = "#FFFFFF"
                border = "none"
            else:
                background = "#FFFFFF"
                border = "1px solid #E2ECF5"

            st.markdown(f"""
            <div style="
                background:{background};border:{border};
                border-radius:8px;padding:15px;margin-bottom:9px">
                <b style="color:#24476B">{title}</b>
                <p style="color:#52677D;margin-bottom:0">{details}</p>
            </div>
            """, unsafe_allow_html=True)

    if safe_text(data.get("skills")):
        st.markdown("### SKILLS")
        skills = [
            x.strip()
            for x in re.split(r"[,;\n]", data["skills"])
            if x.strip()
        ]
        st.markdown(" | ".join(escape(x) for x in skills))


# =========================================================
# 11. BUILDER STATE
# =========================================================

def reset_builder(data=None, editing_id=None, title=""):
    data = normalize_cv_data(data or {})

    st.session_state.cv_data = data
    st.session_state.editing_cv_id = editing_id
    st.session_state.editing_title = title
    st.session_state.builder_token += 1
    st.session_state.builder_initialized = False
    st.session_state.builder_draft = {}
    st.session_state.builder_template = data.get(
        "template", "Classic Professional"
    )
    st.session_state.ai_result = ""
    st.session_state.ai_result_target = None


def initialize_builder():
    if st.session_state.builder_initialized:
        return

    data = normalize_cv_data(st.session_state.cv_data)

    draft = {
        "name": safe_text(data.get("name")),
        "email": safe_text(data.get("email")),
        "phone": safe_text(data.get("phone")),
        "location": safe_text(data.get("location")),
        "linkedin": safe_text(data.get("linkedin")),
        "language": data.get("language", "English"),
        "summary": safe_text(data.get("summary")),
        "skills": safe_text(data.get("skills"))
    }

    for key, config in ENTRY_SECTIONS.items():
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
        "template", "Classic Professional"
    )
    st.session_state.builder_initialized = True


def render_entry_section(key):
    config = ENTRY_SECTIONS[key]
    draft = st.session_state.builder_draft
    entries = draft[key]
    token = st.session_state.builder_token

    st.subheader(config["title"])
    st.caption("You can add multiple entries.")

    for index, item in enumerate(entries):
        with st.container(border=True):
            st.markdown(f"**{config['title']} {index + 1}**")

            for field, label in config["fields"]:
                widget_key = f"entry_{token}_{key}_{index}_{field}"
                current_value = safe_text(item.get(field, ""))

                if field in config["multiline"]:
                    value = st.text_area(
                        label,
                        value=current_value,
                        key=widget_key,
                        height=100
                    )
                else:
                    value = st.text_input(
                        label,
                        value=current_value,
                        key=widget_key
                    )

                item[field] = value

            # AI ASSISTANT FOR EXPERIENCE
            if key == "experience":
                if st.button(
                    "✨ Improve this experience with AI",
                    key=f"ai_experience_{token}_{index}"
                ):
                    source = "\n".join([
                        f"{label}: {safe_text(item.get(field))}"
                        for field, label in config["fields"]
                        if safe_text(item.get(field))
                    ])

                    st.session_state.ai_result_target = (
                        "experience", index
                    )
                    st.session_state.ai_result_source = source
                    st.session_state.ai_result = ""

                    try:
                        with st.spinner("BloomCV AI is improving your content..."):
                            result = generate_ai_content(
                                "Rewrite this work experience into concise, "
                                "professional CV bullet points. Preserve all facts.",
                                source,
                                st.session_state.builder_draft["language"]
                            )
                        st.session_state.ai_result = result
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

    draft[key] = entries


def render_ai_result():
    target = st.session_state.ai_result_target
    result = st.session_state.ai_result

    if not result:
        return

    st.divider()
    st.subheader("✨ AI Generated Content")

    edited = st.text_area(
        "Review and edit the generated result",
        value=result,
        height=220,
        key="builder_ai_result_edit"
    )

    if st.button(
        "Use This Content",
        type="primary",
        key="apply_builder_ai"
    ):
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
        st.success("AI content added to your CV draft.")
        st.rerun()


# =========================================================
# 12. HOME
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

    st.markdown(
        '<p class="subtext">Simple tools to help you prepare for your next opportunity.</p>',
        unsafe_allow_html=True
    )

    features = [
        ("📝", "CV Builder", "Build your CV with multiple experience entries."),
        ("✨", "AI Assistant", "Improve your CV writing with AI."),
        ("🤖", "ATS Checker", "Review your CV and identify areas for improvement."),
        ("🎯", "Job Matcher", "Compare your CV with a job description."),
        ("💾", "My CV", "Save, edit, and manage your CV documents.")
    ]

    cols = st.columns(5)

    for col, item in zip(cols, features):
        with col:
            st.markdown(f"""
            <div class="feature-card">
                <h2>{item[0]}</h2>
                <h3>{item[1]}</h3>
                <p>{item[2]}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">How BloomCV Works</div>',
        unsafe_allow_html=True
    )

    steps = st.columns(3)

    step_data = [
        ("01", "Build", "Fill in your professional information."),
        ("02", "Improve", "Use AI to polish your CV content."),
        ("03", "Download", "Export your CV and get ready to apply.")
    ]

    for col, item in zip(steps, step_data):
        with col:
            st.markdown(f"""
            <div class="feature-card">
                <h2 style="color:#638DB8">{item[0]}</h2>
                <h3>{item[1]}</h3>
                <p>{item[2]}</p>
            </div>
            """, unsafe_allow_html=True)


# =========================================================
# 13. FEATURES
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
# 14. CREATE / EDIT CV
# =========================================================

elif st.session_state.page == "builder":

    initialize_builder()

    draft = st.session_state.builder_draft
    editing_id = st.session_state.editing_cv_id
    token = st.session_state.builder_token

    st.title("Create Your CV")

    if editing_id:
        st.info("Editing an existing CV.")
    else:
        st.write("Complete the sections below to build your professional CV.")

    st.subheader("Personal Information")

    c1, c2 = st.columns(2)

    with c1:
        draft["name"] = st.text_input(
            "Full Name", value=draft["name"], key=f"name_{token}"
        )
        draft["email"] = st.text_input(
            "Email Address", value=draft["email"], key=f"email_{token}"
        )
        draft["phone"] = st.text_input(
            "Phone Number", value=draft["phone"], key=f"phone_{token}"
        )

    with c2:
        draft["location"] = st.text_input(
            "Location", value=draft["location"], key=f"location_{token}"
        )
        draft["linkedin"] = st.text_input(
            "LinkedIn / Portfolio URL",
            value=draft["linkedin"],
            key=f"linkedin_{token}"
        )

        languages = ["English", "Indonesian"]

        draft["language"] = st.selectbox(
            "CV Language",
            languages,
            index=languages.index(draft["language"])
            if draft["language"] in languages else 0,
            key=f"language_{token}"
        )

    st.divider()

    st.subheader("Professional Summary")

    draft["summary"] = st.text_area(
        "Write a short professional introduction",
        value=draft["summary"],
        height=120,
        key=f"summary_{token}"
    )

    if st.button(
        "✨ Generate Professional Summary with AI",
        key=f"ai_summary_{token}"
    ):
        background = draft.get("education", [])
        experience = draft.get("experience", [])

        source = f"""
Personal background:
{draft['name']}

Education:
{json.dumps(background, ensure_ascii=False)}

Experience:
{json.dumps(experience, ensure_ascii=False)}

Skills:
{draft['skills']}

Current summary:
{draft['summary']}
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

    for key in ENTRY_SECTIONS:
        render_entry_section(key)
        st.divider()

    st.subheader("Skills")

    draft["skills"] = st.text_area(
        "List your technical and soft skills",
        value=draft["skills"],
        height=100,
        key=f"skills_{token}"
    )

    st.subheader("Choose Your CV Template")

    template = st.selectbox(
        "CV Design",
        TEMPLATES,
        index=TEMPLATES.index(
            st.session_state.builder_template
        ) if st.session_state.builder_template in TEMPLATES else 0,
        key=f"template_{token}"
    )

    st.session_state.builder_template = template

    template_descriptions = {
        "Classic Professional": "Formal and structured. Suitable for corporate applications.",
        "Modern Minimalist": "Clean typography, subtle accents, and generous whitespace.",
        "Executive": "Premium navy header and highlighted experience sections."
    }

    st.caption(template_descriptions[template])

    st.divider()

    if st.button(
        "Generate CV",
        type="primary",
        use_container_width=True
    ):
        data = {
            "name": draft["name"],
            "email": draft["email"],
            "phone": draft["phone"],
            "location": draft["location"],
            "linkedin": draft["linkedin"],
            "language": draft["language"],
            "summary": draft["summary"],
            "skills": draft["skills"],
            "template": template
        }

        for key, config in ENTRY_SECTIONS.items():
            valid_entries = []

            for item in draft[key]:
                cleaned = {
                    field: safe_text(item.get(field))
                    for field, _ in config["fields"]
                }

                if any(cleaned.values()):
                    valid_entries.append(cleaned)

            data[key] = valid_entries

        st.session_state.cv_data = data
        st.success("Your CV has been generated!")
        st.rerun()

    if st.session_state.cv_data:

        data = normalize_cv_data(st.session_state.cv_data)
        selected_template = data.get("template", "Classic Professional")

        st.divider()
        st.subheader("CV Preview")
        st.caption(f"Selected template: {selected_template}")

        render_cv_preview(data, selected_template)

        st.divider()
        st.subheader("Download Your CV")

        d1, d2 = st.columns(2)

        with d1:
            pdf = create_cv_pdf(data, selected_template)

            st.download_button(
                "Download PDF",
                data=pdf,
                file_name="BloomCV.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        with d2:
            word = create_cv_docx(data)

            st.download_button(
                "Download Word",
                data=word,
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

        cv_title = st.text_input(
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
                if not safe_text(cv_title):
                    st.warning("Please enter a CV name.")
                else:
                    update_cv(editing_id, cv_title, data)
                    reset_builder()
                    navigate("mycv")
                    st.success("CV updated successfully!")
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
                if not safe_text(cv_title):
                    st.warning("Please enter a CV name.")
                else:
                    save_cv(cv_title, data)
                    st.success("CV saved successfully!")


# =========================================================
# 15. AI ASSISTANT PAGE
# =========================================================

elif st.session_state.page == "assistant":

    st.title("✨ BloomCV AI Assistant")

    st.write(
        "Your personal CV writing companion. "
        "Create, improve, and polish your professional content."
    )

    st.markdown("""
    <div class="feature-card">
        <h3>🌸 Write with confidence</h3>
        <p>
        Generate professional summaries, improve experience descriptions,
        and make your CV content clearer and easier to scan.
        </p>
    </div>
    """, unsafe_allow_html=True)

    task_options = [
        "Professional Summary",
        "Work Experience",
        "Organization Experience",
        "Project Description",
        "Improve Existing Writing"
    ]

    task = st.selectbox(
        "What would you like to create?",
        task_options,
        key="assistant_task"
    )

    language = st.selectbox(
        "Writing Language",
        ["English", "Indonesian"],
        key="assistant_language"
    )

    if task == "Professional Summary":

        background = st.text_area(
            "Educational Background",
            placeholder="Example: Bachelor's degree in Accounting..."
        )

        experience = st.text_area(
            "Work / Organization Experience",
            placeholder="Describe your actual experience..."
        )

        skills = st.text_area(
            "Skills and Strengths",
            placeholder="Example: Financial analysis, Excel, communication..."
        )

        objective = st.text_area(
            "Career Objective (Optional)",
            placeholder="What kind of role are you targeting?"
        )

        prompt = f"""
Educational Background:
{background}

Experience:
{experience}

Skills:
{skills}

Career Objective:
{objective}
"""

    elif task == "Work Experience":

        position = st.text_input("Job Title")
        company = st.text_input("Company Name")

        responsibilities = st.text_area(
            "Describe your responsibilities and achievements",
            height=160
        )

        prompt = f"""
Position: {position}
Company: {company}
Responsibilities and Achievements: {responsibilities}
"""

    elif task == "Organization Experience":

        organization = st.text_input("Organization Name")
        role = st.text_input("Your Position")

        responsibilities = st.text_area(
            "Describe your activities and responsibilities",
            height=160
        )

        prompt = f"""
Organization: {organization}
Position: {role}
Responsibilities: {responsibilities}
"""

    elif task == "Project Description":

        project = st.text_input("Project Name")
        role = st.text_input("Your Role")

        description = st.text_area(
            "Describe the project and its results",
            height=160
        )

        prompt = f"""
Project: {project}
Role: {role}
Description and Results: {description}
"""

    else:

        existing_text = st.text_area(
            "Your Existing CV Content",
            height=200,
            placeholder="Paste your existing writing here..."
        )

        prompt = existing_text

    if st.button(
        "✨ Generate with AI",
        type="primary",
        use_container_width=True
    ):

        if not prompt.strip():
            st.warning("Please complete at least one information field.")

        else:
            try:
                with st.spinner("BloomCV AI is writing..."):
                    result = generate_ai_content(
                        task,
                        prompt,
                        language
                    )

                st.session_state.ai_result = result
                st.session_state.ai_result_target = ("standalone", None)

            except Exception as e:
                st.error(f"AI request failed: {e}")

    if (
        st.session_state.ai_result
        and st.session_state.ai_result_target
        and st.session_state.ai_result_target[0] == "standalone"
    ):

        st.divider()
        st.subheader("Your Generated Content")

        edited_result = st.text_area(
            "Review and edit your result",
            value=st.session_state.ai_result,
            height=250,
            key="assistant_result_editor"
        )

        st.download_button(
            "Download Generated Content",
            data=edited_result,
            file_name="BloomCV_AI_Content.txt",
            mime="text/plain",
            use_container_width=True
        )

        st.caption(
            "Review all AI-generated content and verify that "
            "it accurately reflects your real experience."
        )


# =========================================================
# 16. ATS CHECKER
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

    job_description = st.text_area(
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
                    "Professional Summary": [
                        "summary", "profile", "about me"
                    ],
                    "Work Experience": [
                        "experience", "employment", "work history"
                    ],
                    "Education": [
                        "education", "academic", "university"
                    ],
                    "Skills": [
                        "skills", "technical skills", "competencies"
                    ],
                    "Certifications": [
                        "certification", "certifications"
                    ],
                    "Projects": [
                        "projects", "project experience"
                    ]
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

                if job_description.strip():

                    jd_words = set(re.findall(
                        r"\b[a-zA-Z][a-zA-Z0-9+#.-]{2,}\b",
                        job_description.lower()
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

                    keyword_score = (
                        len(matched) / len(jd_words) * 100
                        if jd_words else 0
                    )

                    st.subheader("Job Description Keywords")
                    st.metric(
                        "Keyword Overlap",
                        f"{keyword_score:.1f}%"
                    )

                    st.write("**Matched keywords:**")
                    st.write(
                        ", ".join(sorted(matched))
                        or "No matches found."
                    )

                    st.write("**Potentially missing keywords:**")
                    st.write(
                        ", ".join(sorted(missing))
                        or "No major missing terms detected."
                    )

                st.info(
                    "This is a rule-based preliminary assessment, "
                    "not an official ATS score."
                )


# =========================================================
# 17. JOB MATCHER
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

    job_description = st.text_area(
        "Paste the Job Description",
        height=220
    )

    if st.button("Match My CV", type="primary"):

        if uploaded is None or not job_description.strip():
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
                    job_description.lower()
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
                        if skill in job_description.lower()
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
                    len(item["relevant"])
                    for item in skill_results.values()
                )

                found_count = sum(
                    len(item["found"])
                    for item in skill_results.values()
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
                    if matched else "No matching keywords found."
                )

                st.subheader("Potentially Missing Keywords")
                st.warning(
                    ", ".join(sorted(missing))
                    if missing else "No missing keywords detected."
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
# 18. MY CV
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
                    if st.button(
                        "View CV",
                        key=f"view_{cv_id}",
                        use_container_width=True
                    ):
                        st.session_state.selected_cv = cv_id
                        st.rerun()

                with c3:
                    if st.button(
                        "Edit CV",
                        key=f"edit_{cv_id}",
                        use_container_width=True
                    ):
                        reset_builder(data, cv_id, title)
                        st.session_state.selected_cv = None
                        navigate("builder")
                        st.rerun()

                with c4:
                    if st.button(
                        "Delete",
                        key=f"delete_{cv_id}",
                        use_container_width=True
                    ):
                        st.session_state.confirm_delete = cv_id
                        st.rerun()

                if st.session_state.confirm_delete == cv_id:

                    st.warning(
                        f"Are you sure you want to delete '{title}'?"
                    )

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

                            st.success("CV deleted successfully.")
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

                saved_data = normalize_cv_data(
                    json.loads(selected[2])
                )

                saved_template = saved_data.get(
                    "template", "Classic Professional"
                )

                st.caption(f"Template: {saved_template}")

                render_cv_preview(saved_data, saved_template)

                x, y = st.columns(2)

                with x:
                    pdf = create_cv_pdf(
                        saved_data,
                        saved_template
                    )

                    st.download_button(
                        "Download PDF",
                        data=pdf,
                        file_name="BloomCV_Saved.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )

                with y:
                    word = create_cv_docx(saved_data)

                    st.download_button(
                        "Download Word",
                        data=word,
                        file_name="BloomCV_Saved.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True
                    )

                if st.button("Close CV Details"):
                    st.session_state.selected_cv = None
                    st.rerun()

    st.divider()

    st.caption(
        "Note: This prototype uses local SQLite storage. "
        "Streamlit Cloud local files may not persist across restarts "
        "or redeployments. A persistent external database is recommended."
    )


# =========================================================
# 19. FOOTER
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
