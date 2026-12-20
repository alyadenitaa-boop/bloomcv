
import streamlit as st
import sqlite3
import json
import re
import io
from datetime import datetime
from html import escape

from pypdf import PdfReader
from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.units import cm


# =====================================================
# 1. CONFIGURATION
# =====================================================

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


# =====================================================
# 2. DATABASE
# =====================================================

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
        (
            title,
            json.dumps(data, ensure_ascii=False),
            cv_id
        )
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


# =====================================================
# 3. SESSION STATE
# =====================================================

defaults = {
    "page": "home",
    "cv_data": {},
    "selected_cv": None,
    "editing_cv_id": None,
    "editing_title": "",
    "confirm_delete": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def navigate(page):
    st.session_state.page = page


# =====================================================
# 4. CSS
# =====================================================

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

/* HEADER SAFE SPACE */

div[data-testid="stAppViewContainer"] section.main > div.block-container {
    max-width: 1350px !important;
    padding-top: 3.5rem !important;
    padding-bottom: 3rem !important;
    padding-left: 2.5rem !important;
    padding-right: 2.5rem !important;
}

/* BRAND */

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

/* NAVIGATION */

div.stButton > button {
    min-height: 48px;
    border-radius: 12px;
    border: 1px solid #A9C8E8;
    background: white;
    color: #24476B;
    font-family: 'DM Sans', sans-serif;
    font-size: 14px;
    font-weight: 600;
    transition: 0.2s ease;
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

/* HERO */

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
    margin-bottom: 18px;
}

.hero p {
    color: #365675;
    font-size: 17px;
    line-height: 1.7;
    max-width: 680px;
}

/* SECTIONS */

.section-title {
    color: #24476B;
    font-size: 27px;
    font-weight: 800;
    margin-top: 28px;
    margin-bottom: 8px;
}

.subtext {
    color: #718096;
}

/* CARDS */

.feature-card {
    background: white;
    border: 1px solid #E2ECF5;
    border-radius: 18px;
    padding: 23px;
    min-height: 160px;
    margin-bottom: 12px;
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
    background: white;
    padding: 25px;
    border-radius: 12px;
    border: 1px solid #DCE5EE;
    color: #263B50;
    margin-bottom: 12px;
}

/* INPUTS */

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

/* DOWNLOAD */

div.stDownloadButton > button {
    border-radius: 10px;
    background: #24476B;
    color: white;
    border: none;
    min-height: 45px;
    font-weight: 600;
}

/* METRICS */

div[data-testid="stMetric"] {
    background: white;
    padding: 16px;
    border-radius: 14px;
    border: 1px solid #E2ECF5;
}

/* FOOTER */

.footer {
    text-align: center;
    padding: 22px 0;
    color: #718096;
    font-size: 13px;
}

/* MOBILE */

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


# =====================================================
# 5. HEADER AND NAVIGATION
# =====================================================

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
    ("ATS Checker", "ats"),
    ("Job Matcher", "matcher"),
    ("My CV", "mycv")
]

nav_columns = st.columns([1, 1, 1.15, 1.15, 1.15, 0.9])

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

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
st.divider()


# =====================================================
# 6. HELPER FUNCTIONS
# =====================================================

def safe_text(value):
    return str(value).strip() if value else ""


def section_list(value):
    if isinstance(value, list):
        return value
    return [x.strip() for x in str(value).split("\n") if x.strip()]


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
            return "\n".join(p.text for p in doc.paragraphs)

    except Exception:
        return ""

    return ""


def create_cv_pdf(data, template="Classic Professional"):
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=1.7 * cm,
        bottomMargin=1.7 * cm
    )

    styles = getSampleStyleSheet()

    name_style = ParagraphStyle(
        "Name",
        parent=styles["Title"],
        fontSize=22,
        leading=27,
        textColor=colors.HexColor(NAVY),
        alignment=0,
        spaceAfter=5
    )

    heading_style = ParagraphStyle(
        "HeadingCustom",
        parent=styles["Heading2"],
        fontSize=11,
        leading=14,
        textColor=colors.HexColor(DUSTY),
        spaceBefore=12,
        spaceAfter=5
    )

    body_style = ParagraphStyle(
        "BodyCustom",
        parent=styles["BodyText"],
        fontSize=9,
        leading=13,
        textColor=colors.HexColor(TEXT)
    )

    story = []

    story.append(Paragraph(
        escape(safe_text(data.get("name", "Your Name"))),
        name_style
    ))

    if template == "Executive":
        story.append(HRFlowable(
            width="100%",
            thickness=3,
            color=colors.HexColor(NAVY)
        ))

    contact = " | ".join([
        safe_text(data.get("email")),
        safe_text(data.get("phone")),
        safe_text(data.get("location")),
        safe_text(data.get("linkedin"))
    ])

    story.append(Paragraph(escape(contact), body_style))
    story.append(Spacer(1, 10))

    sections = [
        ("PROFESSIONAL SUMMARY", "summary"),
        ("WORK EXPERIENCE", "experience"),
        ("EDUCATION", "education"),
        ("ORGANIZATION EXPERIENCE", "organization"),
        ("SKILLS", "skills"),
        ("CERTIFICATIONS", "certifications"),
        ("PROJECTS", "projects")
    ]

    for heading, key in sections:
        content = safe_text(data.get(key))

        if content:
            story.append(Paragraph(heading, heading_style))
            story.append(HRFlowable(
                width="100%",
                thickness=0.5,
                color=colors.HexColor(SOFT)
            ))

            for line in section_list(content):
                story.append(Paragraph(escape(line), body_style))
                story.append(Spacer(1, 3))

    doc.build(story)
    buffer.seek(0)
    return buffer


def create_cv_docx(data):
    doc = Document()

    doc.add_heading(
        safe_text(data.get("name", "Your Name")),
        0
    )

    contact = " | ".join([
        safe_text(data.get("email")),
        safe_text(data.get("phone")),
        safe_text(data.get("location")),
        safe_text(data.get("linkedin"))
    ])

    doc.add_paragraph(contact)

    sections = [
        ("Professional Summary", "summary"),
        ("Work Experience", "experience"),
        ("Education", "education"),
        ("Organization Experience", "organization"),
        ("Skills", "skills"),
        ("Certifications", "certifications"),
        ("Projects", "projects")
    ]

    for heading, key in sections:
        content = safe_text(data.get(key))

        if content:
            doc.add_heading(heading, level=2)
            for line in section_list(content):
                doc.add_paragraph(line)

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer


def render_cv_preview(data, template):
    name = escape(safe_text(data.get("name", "Your Name")))

    contact = escape(" | ".join([
        safe_text(data.get("email")),
        safe_text(data.get("phone")),
        safe_text(data.get("location")),
        safe_text(data.get("linkedin"))
    ]))

    if template == "Executive":
        st.markdown(f"""
        <div style="background:#24476B;color:white;padding:25px;border-radius:10px">
            <h1 style="color:white;margin:0">{name}</h1>
            <p style="color:#DCEAF7">{contact}</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="cv-paper">
            <h1 style="color:#24476B;margin-bottom:5px">{name}</h1>
            <p>{contact}</p>
        </div>
        """, unsafe_allow_html=True)

    sections = [
        ("Professional Summary", "summary"),
        ("Work Experience", "experience"),
        ("Education", "education"),
        ("Organization Experience", "organization"),
        ("Skills", "skills"),
        ("Certifications", "certifications"),
        ("Projects", "projects")
    ]

    for heading, key in sections:
        content = safe_text(data.get(key))

        if content:
            st.markdown(f"""
            <div class="cv-paper">
                <h4 style="color:#638DB8">{heading}</h4>
                <p>{escape(content).replace(chr(10), '<br>')}</p>
            </div>
            """, unsafe_allow_html=True)


# =====================================================
# 7. HOME PAGE
# =====================================================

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
        ("📝", "CV Builder", "Build your professional CV with structured sections."),
        ("🤖", "ATS Checker", "Review your CV and identify areas for improvement."),
        ("🎯", "Job Matcher", "Compare your CV with a specific job description."),
        ("💾", "My CV", "Save and manage your CV documents in one place.")
    ]

    cols = st.columns(4)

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
        ("02", "Review", "Check your CV using our ATS tools."),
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


# =====================================================
# 8. FEATURES PAGE
# =====================================================

elif st.session_state.page == "features":

    st.title("Explore BloomCV Features")
    st.write("Tools designed to make your job application preparation easier.")

    details = [
        ("📝 CV Builder", "Create a professional CV using structured fields and customizable templates."),
        ("🤖 ATS Checker", "Analyze CV content, section completeness, contact information, and job keywords."),
        ("🎯 Job Matcher", "Compare your CV against a job description to identify relevant and missing keywords."),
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


# =====================================================
# 9. CREATE AND EDIT CV
# =====================================================

elif st.session_state.page == "builder":

    editing_id = st.session_state.editing_cv_id
    editing_data = st.session_state.cv_data if editing_id else {}

    st.title("Create Your CV")

    if editing_id:
        st.info(
            "You are editing an existing CV. "
            "Your previous information has been loaded."
        )
    else:
        st.write(
            "Complete the sections below to build your professional CV."
        )

    with st.form("cv_form"):

        st.subheader("Personal Information")

        c1, c2 = st.columns(2)

        with c1:
            name = st.text_input(
                "Full Name",
                value=editing_data.get("name", "")
            )

            email = st.text_input(
                "Email Address",
                value=editing_data.get("email", "")
            )

            phone = st.text_input(
                "Phone Number",
                value=editing_data.get("phone", "")
            )

        with c2:
            location = st.text_input(
                "Location",
                value=editing_data.get("location", "")
            )

            linkedin = st.text_input(
                "LinkedIn / Portfolio URL",
                value=editing_data.get("linkedin", "")
            )

            language_options = ["English", "Indonesian"]
            saved_language = editing_data.get("language", "English")

            language = st.selectbox(
                "CV Language",
                language_options,
                index=(
                    language_options.index(saved_language)
                    if saved_language in language_options else 0
                )
            )

        st.subheader("Professional Summary")

        summary = st.text_area(
            "Write a short professional introduction",
            value=editing_data.get("summary", ""),
            height=110
        )

        st.subheader("Work Experience")

        experience = st.text_area(
            "Position, Company, Period, Responsibilities, Achievements",
            value=editing_data.get("experience", ""),
            height=130
        )

        st.subheader("Education")

        education = st.text_area(
            "Degree, University, Period, GPA or Relevant Details",
            value=editing_data.get("education", ""),
            height=100
        )

        st.subheader("Organization Experience")

        organization = st.text_area(
            "Organization, Position, Period, Responsibilities",
            value=editing_data.get("organization", ""),
            height=100
        )

        st.subheader("Skills")

        skills = st.text_area(
            "List your relevant technical and soft skills",
            value=editing_data.get("skills", ""),
            height=90
        )

        st.subheader("Certifications")

        certifications = st.text_area(
            "Certification Name, Issuer, Year",
            value=editing_data.get("certifications", ""),
            height=80
        )

        st.subheader("Projects")

        projects = st.text_area(
            "Project Name, Description, Role, Results",
            value=editing_data.get("projects", ""),
            height=90
        )

        template_options = [
            "Classic Professional",
            "Modern Minimalist",
            "Executive"
        ]

        saved_template = editing_data.get(
            "template",
            "Classic Professional"
        )

        template = st.selectbox(
            "Choose CV Template",
            template_options,
            index=(
                template_options.index(saved_template)
                if saved_template in template_options else 0
            )
        )

        submitted = st.form_submit_button(
            "Generate CV",
            type="primary",
            use_container_width=True
        )

    if submitted:
        st.session_state.cv_data = {
            "name": name,
            "email": email,
            "phone": phone,
            "location": location,
            "linkedin": linkedin,
            "language": language,
            "summary": summary,
            "experience": experience,
            "education": education,
            "organization": organization,
            "skills": skills,
            "certifications": certifications,
            "projects": projects,
            "template": template
        }

        st.success("Your CV has been generated!")

    if st.session_state.cv_data:

        data = st.session_state.cv_data

        st.divider()
        st.subheader("CV Preview")

        render_cv_preview(
            data,
            data.get("template", "Classic Professional")
        )

        st.subheader("Download Your CV")

        d1, d2 = st.columns(2)

        with d1:
            pdf = create_cv_pdf(
                data,
                data.get("template")
            )

            st.download_button(
                "Download PDF",
                data=pdf,
                file_name="BloomCV.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        with d2:
            docx = create_cv_docx(data)

            st.download_button(
                "Download Word",
                data=docx,
                file_name="BloomCV.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )

        st.divider()
        st.subheader("Save Your CV")

        if editing_id:
            default_title = st.session_state.editing_title
        else:
            default_title = (
                safe_text(data.get("name")) + " - CV"
                if safe_text(data.get("name")) else "My CV"
            )

        title_key = f"cv_title_{editing_id or 'new'}"

        cv_title = st.text_input(
            "CV Name",
            value=default_title,
            key=title_key
        )

        if editing_id:
            if st.button(
                "Update CV",
                type="primary",
                use_container_width=True
            ):
                if not safe_text(cv_title):
                    st.warning("Please enter a name for your CV.")
                else:
                    update_cv(
                        editing_id,
                        cv_title,
                        data
                    )

                    st.session_state.editing_cv_id = None
                    st.session_state.editing_title = ""
                    st.session_state.selected_cv = None

                    st.success("CV updated successfully!")
                    st.rerun()

            if st.button("Cancel Editing", use_container_width=True):
                st.session_state.editing_cv_id = None
                st.session_state.editing_title = ""
                st.session_state.cv_data = {}
                st.rerun()

        else:
            if st.button(
                "Save to My CV",
                type="primary",
                use_container_width=True
            ):
                if not safe_text(cv_title):
                    st.warning("Please enter a name for your CV.")
                else:
                    save_cv(cv_title, data)
                    st.success("CV saved successfully!")
                    st.rerun()


# =====================================================
# 10. ATS CHECKER
# =====================================================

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
                    "We could not extract text. Scanned PDFs may require OCR."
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

                st.subheader("Section Review")

                for section, found in results.items():
                    if found:
                        st.success(f"✓ {section} detected")
                    else:
                        st.warning(f"○ {section} not detected")

                st.subheader("Contact Information")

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
                    st.success("Your CV length is within the suggested range.")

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
                        ", ".join(sorted(matched)) or "No matches found."
                    )

                    st.write("**Potentially missing keywords:**")
                    st.write(
                        ", ".join(sorted(missing)) or "No major missing terms detected."
                    )

                st.info(
                    "This is a rule-based preliminary assessment, "
                    "not an official ATS score."
                )


# =====================================================
# 11. JOB MATCHER
# =====================================================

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


# =====================================================
# 12. MY CV
# =====================================================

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
                        st.session_state.cv_data = data
                        st.session_state.editing_cv_id = cv_id
                        st.session_state.editing_title = title
                        st.session_state.selected_cv = None
                        st.session_state.page = "builder"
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

                    st.warning(f"Are you sure you want to delete '{title}'?")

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

        # VIEW SAVED CV

        if st.session_state.selected_cv:

            selected = get_cv(st.session_state.selected_cv)

            if selected:

                st.divider()
                st.subheader("CV Details")

                saved_data = json.loads(selected[2])

                render_cv_preview(
                    saved_data,
                    saved_data.get(
                        "template",
                        "Classic Professional"
                    )
                )

                x, y = st.columns(2)

                with x:

                    pdf = create_cv_pdf(
                        saved_data,
                        saved_data.get("template")
                    )

                    st.download_button(
                        "Download PDF",
                        data=pdf,
                        file_name="BloomCV_Saved.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )

                with y:

                    docx = create_cv_docx(saved_data)

                    st.download_button(
                        "Download Word",
                        data=docx,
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


# =====================================================
# 13. FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    <span style="color:#24476B;font-weight:800;font-size:16px">
        🌸 BloomCV
    </span>
    <br>
    Build your future, one CV at a time.
</div>
""", unsafe_allow_html=True)
