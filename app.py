
import streamlit as st
import io
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable
)
from docx import Document
from docx.shared import Inches, Pt, RGBColor


# =====================================================
# CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="BloomCV | Build Your Future",
    page_icon="💙",
    layout="wide",
    initial_sidebar_state="collapsed"
)

NAVY = "#24476B"
BLUE = "#638DB8"
POWDER = "#DCEAF7"
ICE = "#F2F7FC"

if "page" not in st.session_state:
    st.session_state.page = "home"


def navigate(page):
    st.session_state.page = page


# =====================================================
# DESIGN SYSTEM
# =====================================================

st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');

.stApp {
    background: #FFFFFF;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    display: none;
}

.block-container {
    max-width: 1200px;
    padding-top: .5rem;
    padding-bottom: 3rem;
}

.brand {
    color: #24476B;
    font-size: 29px;
    font-weight: 800;
    letter-spacing: -1.3px;
}

.hero {
    background: linear-gradient(135deg,#F2F7FC,#DCEAF7);
    border: 1px solid #DCEAF7;
    border-radius: 24px;
    padding: 42px 34px;
    min-height: 345px;
}

.eyebrow {
    display: inline-block;
    background: white;
    color: #638DB8;
    padding: 9px 15px;
    border-radius: 30px;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1px;
}

.hero h1 {
    color: #24476B;
    font-family: 'Playfair Display',serif;
    font-size: 45px;
    line-height: 1.15;
    margin: 22px 0 15px;
}

.hero p {
    color: #475467;
    font-size: 14px;
    line-height: 1.9;
}

.section-title {
    color: #24476B;
    font-family: 'Playfair Display',serif;
    font-size: 30px;
    font-weight: 700;
    text-align: center;
    margin-bottom: 8px;
}

.section-subtitle {
    color: #667085;
    text-align: center;
    font-size: 13px;
    line-height: 1.8;
    margin-bottom: 28px;
}

/* FEATURE CARDS */

.feature-card {
    background: #F2F7FC;
    border: 1px solid #E0EBF7;
    border-radius: 17px;
    padding: 25px;
    height: 230px;
    box-sizing: border-box;
    overflow: hidden;
}

.feature-icon {
    font-size: 27px;
    height: 42px;
}

.feature-card h3 {
    color: #24476B;
    font-size: 17px;
    line-height: 1.35;
    height: 46px;
    margin: 12px 0 8px;
}

.feature-card p {
    color: #667085;
    font-size: 13px;
    line-height: 1.7;
}

/* TEMPLATE CARDS */

.template-card {
    background: white;
    border: 1px solid #E4EEF8;
    border-radius: 16px;
    padding: 15px;
    height: 335px;
    box-sizing: border-box;
}

.template-paper {
    background: #F2F7FC;
    border-radius: 8px;
    padding: 19px;
    height: 220px;
    box-sizing: border-box;
}

.paper-name {
    color: #24476B;
    font-size: 15px;
    font-weight: 800;
    border-bottom: 2px solid #638DB8;
    padding-bottom: 9px;
}

.paper-heading {
    color: #638DB8;
    font-size: 9px;
    font-weight: 800;
    margin-top: 14px;
}

.paper-line {
    background: #C9D9E9;
    height: 5px;
    border-radius: 5px;
    margin-top: 7px;
}

.template-card h3 {
    color: #24476B;
    font-size: 15px;
    margin-top: 14px;
}

.template-card p {
    color: #667085;
    font-size: 12px;
}

/* CV PREVIEW */

.cv-document {
    background: white;
    border: 1px solid #DCEAF7;
    border-radius: 7px;
    padding: 27px;
    min-height: 700px;
    box-shadow: 0 5px 20px rgba(36,71,107,.07);
    color: #344054;
    font-family: Arial,sans-serif;
    overflow-wrap: anywhere;
}

.cv-document h2 {
    font-size: 23px;
    margin: 0 0 6px;
}

.cv-document .contact {
    font-size: 10px;
    color: #667085;
    line-height: 1.7;
    margin-bottom: 15px;
}

.cv-document .cv-section {
    margin-top: 19px;
}

.cv-document .cv-section h4 {
    font-size: 10px;
    letter-spacing: .7px;
    margin: 0 0 8px;
    padding-bottom: 5px;
    border-bottom: 1px solid #DCEAF7;
}

.cv-document .cv-section p {
    font-size: 11px;
    line-height: 1.7;
    margin: 0;
    white-space: normal;
}

.step-card {
    background: #F2F7FC;
    border-radius: 16px;
    padding: 22px 15px;
    text-align: center;
    height: 180px;
}

.step-number {
    background: #DCEAF7;
    color: #24476B;
    width: 39px;
    height: 39px;
    border-radius: 50%;
    display: flex;
    justify-content: center;
    align-items: center;
    margin: auto auto 13px;
    font-weight: 800;
}

.step-card h3 {
    color: #24476B;
    font-size: 15px;
}

.step-card p {
    color: #667085;
    font-size: 12px;
    line-height: 1.7;
}

.cta {
    background: linear-gradient(135deg,#24476B,#638DB8);
    border-radius: 22px;
    padding: 38px 20px;
    text-align: center;
}

.cta h2 {
    color: white;
    font-family: 'Playfair Display',serif;
    font-size: 29px;
}

.cta p {
    color: #EAF2FA;
    font-size: 13px;
}

.footer {
    border-top: 1px solid #E4EEF8;
    margin-top: 40px;
    padding-top: 22px;
    text-align: center;
    color: #667085;
    font-size: 12px;
}

div.stButton > button {
    min-height: 42px;
    border-radius: 10px;
    font-weight: 700;
}

div.stButton > button[kind="primary"] {
    background: #638DB8;
    color: white;
    border: 1px solid #638DB8;
}

div.stButton > button[kind="primary"]:hover {
    background: #24476B;
    border-color: #24476B;
    color: white;
}

@media(max-width:700px) {
    .hero {
        padding: 25px 20px;
        min-height: auto;
    }
    .hero h1 {
        font-size: 34px;
    }
    .section-title {
        font-size: 25px;
    }
}
</style>
""")


# =====================================================
# NAVIGATION
# =====================================================

st.html('<div style="height:48px"></div>')

n1, n2, n3, n4, n5 = st.columns(
    [2.2, .9, 1, 1.1, .8],
    gap="small",
    vertical_alignment="center"
)

with n1:
    st.html('<div class="brand">BloomCV.</div>')

with n2:
    if st.button("Home", use_container_width=True):
        navigate("home")
        st.rerun()

with n3:
    if st.button("Features", use_container_width=True):
        navigate("features")
        st.rerun()

with n4:
    if st.button("Create CV", type="primary", use_container_width=True):
        navigate("builder")
        st.rerun()

st.divider()


# =====================================================
# HOME PAGE
# =====================================================

if st.session_state.page == "home":

    left, right = st.columns([1.05, .95], gap="large")

    with left:
        st.html("""
        <div class="hero">
            <span class="eyebrow">YOUR CAREER JOURNEY STARTS HERE</span>
            <h1>Build a CV<br>That Opens Doors.</h1>
            <p>
                Your experience deserves a professional presentation.
                Create a clean, ATS-friendly CV that tells your story
                and brings you closer to your next opportunity.
            </p>
        </div>
        """)

        st.write("")

        if st.button("Create My CV →", type="primary",
                     use_container_width=True):
            navigate("builder")
            st.rerun()

        st.caption("Simple. Professional. Ready for your next opportunity.")

    with right:
        st.html("""
        <div class="cv-document" style="min-height:345px">
            <h2 style="color:#24476B;border-bottom:2px solid #638DB8;padding-bottom:10px">
                YOUR NAME
            </h2>
            <div class="contact">email@example.com | Phone Number</div>
            <div class="cv-section"><h4>PROFESSIONAL SUMMARY</h4>
                <p>Professional summary and career profile.</p></div>
            <div class="cv-section"><h4>WORK EXPERIENCE</h4>
                <p>Position | Company Name</p></div>
            <div class="cv-section"><h4>EDUCATION</h4>
                <p>University | Degree</p></div>
            <div class="cv-section"><h4>SKILLS</h4>
                <p>Communication | Excel | Leadership</p></div>
        </div>
        """)

    st.write("")
    st.write("")

    st.html("""
    <div class="section-title">Everything You Need to Stand Out</div>
    <div class="section-subtitle">
        The tools you need to create a professional CV with confidence.
    </div>
    """)

    features = [
        ("📄", "ATS-Friendly CV",
         "Create clean, structured resumes designed for easy system readability."),
        ("🎨", "Professional Templates",
         "Choose from carefully designed professional CV layouts."),
        ("🔎", "ATS Checker",
         "Review your CV structure, content, and important keywords."),
        ("⬇️", "Easy Download",
         "Export your finished CV into convenient document formats.")
    ]

    cols = st.columns(4, gap="medium")

    for col, item in zip(cols, features):
        with col:
            st.html(f"""
            <div class="feature-card">
                <div class="feature-icon">{item[0]}</div>
                <h3>{item[1]}</h3>
                <p>{item[2]}</p>
            </div>
            """)

    st.write("")
    st.write("")

    st.html("""
    <div class="section-title">Find Your Perfect CV Style</div>
    <div class="section-subtitle">
        Professional layouts for every career journey.
    </div>
    """)

    template_names = [
        ("Classic Professional", "Clean, simple, and ATS-friendly."),
        ("Modern Minimalist", "A contemporary look with blue accents."),
        ("Executive", "A polished design for experienced professionals.")
    ]

    cols = st.columns(3)

    for col, item in zip(cols, template_names):
        with col:
            st.html(f"""
            <div class="template-card">
                <div class="template-paper">
                    <div class="paper-name">YOUR NAME</div>
                    <div class="paper-heading">PROFESSIONAL SUMMARY</div>
                    <div class="paper-line"></div>
                    <div class="paper-line" style="width:80%"></div>
                    <div class="paper-heading">EXPERIENCE</div>
                    <div class="paper-line"></div>
                    <div class="paper-heading">EDUCATION</div>
                    <div class="paper-line" style="width:75%"></div>
                </div>
                <h3>{item[0]}</h3>
                <p>{item[1]}</p>
            </div>
            """)

    st.write("")
    st.write("")

    st.html("""
    <div class="section-title">Create Your CV in 3 Simple Steps</div>
    <div class="section-subtitle">
        From your experience to a professional resume, made simple.
    </div>
    """)

    steps = [
        ("01", "Enter Your Details",
         "Add your personal information, education, experience, and skills."),
        ("02", "Choose Your Template",
         "Select a professional layout that suits your career goals."),
        ("03", "Download Your CV",
         "Review your resume and download your finished document.")
    ]

    cols = st.columns(3)

    for col, item in zip(cols, steps):
        with col:
            st.html(f"""
            <div class="step-card">
                <div class="step-number">{item[0]}</div>
                <h3>{item[1]}</h3>
                <p>{item[2]}</p>
            </div>
            """)

    st.write("")
    st.write("")

    st.html("""
    <div class="cta">
        <h2>Ready for Your Next Opportunity?</h2>
        <p>Start building a CV that represents your skills and potential.</p>
    </div>
    """)

    if st.button("Start Building Your CV →",
                 type="primary", use_container_width=True):
        navigate("builder")
        st.rerun()

    st.html("""
    <div class="footer">
        <div style="font-size:21px;font-weight:800;color:#24476B">BloomCV.</div>
        <p>Build your future, one CV at a time.</p>
        <p>© 2026 BloomCV.</p>
    </div>
    """)


# =====================================================
# FEATURES PAGE
# =====================================================

elif st.session_state.page == "features":

    st.title("Everything You Need to Stand Out")
    st.caption("Explore the tools available in BloomCV.")

    feature_data = [
        ("📄", "CV Builder", "Create professional resumes."),
        ("🌐", "Bilingual CV", "Prepare your CV in Indonesian or English."),
        ("🎨", "CV Templates", "Choose your preferred design."),
        ("🔎", "ATS Checker", "Review CV structure and keywords."),
        ("🎯", "Job Matcher", "Compare your CV with job descriptions."),
        ("📥", "PDF and Word Export", "Download your CV in document formats.")
    ]

    cols = st.columns(3)

    for col, item in zip(cols, feature_data):
        with col:
            st.html(f"""
            <div class="feature-card">
                <div class="feature-icon">{item[0]}</div>
                <h3>{item[1]}</h3>
                <p>{item[2]}</p>
            </div>
            """)

    if st.button("← Back to Home"):
        navigate("home")
        st.rerun()


# =====================================================
# CV BUILDER
# =====================================================

elif st.session_state.page == "builder":

    st.title("Create Your CV")
    st.caption("Build a professional CV that represents your potential.")

    if st.button("← Back to Home"):
        navigate("home")
        st.rerun()

    st.divider()

    settings1, settings2 = st.columns(2)

    with settings1:
        language = st.selectbox(
            "CV Language / Bahasa CV",
            ["English", "Indonesia"]
        )

    with settings2:
        template = st.selectbox(
            "Choose Your Template",
            ["Classic Professional", "Modern Minimalist", "Executive"]
        )

    is_id = language == "Indonesia"

    # Template design settings
    template_settings = {
        "Classic Professional": {
            "accent": "#24476B",
            "header": "light",
            "font": "Helvetica",
            "description": "Formal single-column layout"
        },
        "Modern Minimalist": {
            "accent": "#638DB8",
            "header": "modern",
            "font": "Helvetica",
            "description": "Modern blue-accent layout"
        },
        "Executive": {
            "accent": "#344054",
            "header": "dark",
            "font": "Helvetica",
            "description": "Executive navy header layout"
        }
    }

    design = template_settings[template]
    accent = design["accent"]

    labels = {
        "English": {
            "summary": "PROFESSIONAL SUMMARY",
            "experience": "WORK EXPERIENCE",
            "education": "EDUCATION",
            "organization": "ORGANIZATION EXPERIENCE",
            "skills": "SKILLS",
            "certifications": "CERTIFICATIONS",
            "projects": "PROJECTS"
        },
        "Indonesia": {
            "summary": "PROFIL PROFESIONAL",
            "experience": "PENGALAMAN KERJA",
            "education": "PENDIDIKAN",
            "organization": "PENGALAMAN ORGANISASI",
            "skills": "KEAHLIAN",
            "certifications": "SERTIFIKASI",
            "projects": "PROYEK"
        }
    }[language]

    # -------------------------------------------------
    # FORM
    # -------------------------------------------------

    form_col, preview_col = st.columns([1, 1], gap="large")

    with form_col:

        st.subheader("Informasi Pribadi" if is_id else "Personal Information")

        name = st.text_input(
            "Nama Lengkap" if is_id else "Full Name",
            key="cv_name"
        )

        job_title = st.text_input(
            "Posisi Profesional" if is_id else "Professional Title",
            key="cv_job"
        )

        email = st.text_input("Email", key="cv_email")
        phone = st.text_input("Nomor Telepon" if is_id else "Phone Number", key="cv_phone")
        location = st.text_input("Domisili" if is_id else "Location", key="cv_location")
        linkedin = st.text_input("LinkedIn / Portfolio", key="cv_linkedin")

        st.divider()

        st.subheader("Profil Profesional" if is_id else "Professional Summary")
        summary = st.text_area(
            "Ringkasan Profil" if is_id else "Professional Summary",
            height=110,
            key="cv_summary"
        )

        st.divider()

        st.subheader("Pengalaman Kerja" if is_id else "Work Experience")
        experience = st.text_area(
            "Pengalaman Kerja" if is_id else "Work Experience",
            height=130,
            key="cv_experience"
        )

        st.divider()

        st.subheader("Pendidikan" if is_id else "Education")
        education = st.text_area(
            "Riwayat Pendidikan" if is_id else "Education History",
            height=100,
            key="cv_education"
        )

        st.divider()

        st.subheader("Pengalaman Organisasi" if is_id else "Organization Experience")
        organization = st.text_area(
            "Pengalaman Organisasi" if is_id else "Organization Experience",
            height=100,
            key="cv_organization"
        )

        st.divider()

        st.subheader("Keahlian" if is_id else "Skills")
        skills = st.text_area(
            "Keahlian" if is_id else "Skills",
            key="cv_skills"
        )

        st.divider()

        st.subheader("Sertifikasi dan Proyek" if is_id else "Certifications and Projects")
        certifications = st.text_area(
            "Sertifikasi" if is_id else "Certifications",
            key="cv_certifications"
        )

        projects = st.text_area(
            "Proyek" if is_id else "Projects",
            key="cv_projects"
        )

    sections = [
        (labels["summary"], summary),
        (labels["experience"], experience),
        (labels["education"], education),
        (labels["organization"], organization),
        (labels["skills"], skills),
        (labels["certifications"], certifications),
        (labels["projects"], projects)
    ]

    contact = " | ".join(
        escape(x) for x in [email, phone, location, linkedin] if x.strip()
    )

    # -------------------------------------------------
    # TEMPLATE PREVIEW
    # -------------------------------------------------

    def make_preview():

        content = ""

        for label, value in sections:
            if value.strip():
                content += f"""
                <div class="cv-section">
                    <h4 style="color:{accent}">{label}</h4>
                    <p>{escape(value).replace(chr(10), '<br>')}</p>
                </div>
                """

        safe_name = escape(name) if name else "YOUR NAME"
        safe_job = escape(job_title)

        if template == "Classic Professional":

            header = f"""
            <div style="padding-bottom:13px;border-bottom:2px solid {accent}">
                <h2 style="color:{accent}">{safe_name}</h2>
                <div style="font-size:12px;font-weight:bold">{safe_job}</div>
                <div class="contact">{contact}</div>
            </div>
            """

            return f"""
            <div class="cv-document">
                {header}
                {content}
            </div>
            """

        elif template == "Modern Minimalist":

            header = f"""
            <div style="border-left:5px solid {accent};padding-left:15px;margin-bottom:20px">
                <h2 style="color:{accent};font-size:27px">{safe_name}</h2>
                <div style="font-size:12px;color:#638DB8;font-weight:bold">{safe_job}</div>
                <div class="contact">{contact}</div>
            </div>
            """

            return f"""
            <div class="cv-document">
                {header}
                {content}
            </div>
            """

        else:

            header = f"""
            <div style="
                background:#344054;
                color:white;
                padding:23px;
                margin:-27px -27px 22px -27px;
            ">
                <h2 style="color:white">{safe_name}</h2>
                <div style="font-size:12px;color:#DCEAF7">{safe_job}</div>
                <div style="font-size:10px;color:#FFFFFF;margin-top:8px">{contact}</div>
            </div>
            """

            return f"""
            <div class="cv-document">
                {header}
                {content}
            </div>
            """

    with preview_col:

        st.subheader("CV Preview")

        st.caption(f"Selected design: {template}")

        st.html(make_preview())

    # =================================================
    # PDF GENERATOR
    # =================================================

    def create_pdf():

        buffer = io.BytesIO()

        pdf = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=48,
            leftMargin=48,
            topMargin=45,
            bottomMargin=45
        )

        styles = getSampleStyleSheet()

        accent_color = colors.HexColor(accent)

        name_style = ParagraphStyle(
            "CVName",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=27,
            textColor=accent_color,
            alignment=0,
            spaceAfter=5
        )

        job_style = ParagraphStyle(
            "JobTitle",
            parent=styles["Normal"],
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#475467"),
            spaceAfter=5
        )

        heading_style = ParagraphStyle(
            "CVHeading",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=14,
            textColor=accent_color,
            spaceBefore=14,
            spaceAfter=6
        )

        body_style = ParagraphStyle(
            "CVBody",
            parent=styles["BodyText"],
            fontSize=9,
            leading=14,
            textColor=colors.HexColor("#344054"),
            spaceAfter=4
        )

        story = []

        # CLASSIC HEADER
        if template == "Classic Professional":

            story.append(Paragraph(
                escape(name or "YOUR NAME"),
                name_style
            ))

            if job_title:
                story.append(Paragraph(escape(job_title), job_style))

            if contact:
                story.append(Paragraph(contact, body_style))

            story.append(Spacer(1, 8))

            story.append(HRFlowable(
                width="100%",
                thickness=1.5,
                color=accent_color
            ))

        # MODERN HEADER
        elif template == "Modern Minimalist":

            story.append(HRFlowable(
                width="100%",
                thickness=4,
                color=accent_color
            ))

            story.append(Spacer(1, 12))

            story.append(Paragraph(
                escape(name or "YOUR NAME"),
                name_style
            ))

            if job_title:
                story.append(Paragraph(escape(job_title), job_style))

            if contact:
                story.append(Paragraph(contact, body_style))

            story.append(Spacer(1, 8))

        # EXECUTIVE HEADER
        else:

            story.append(Paragraph(
                escape(name or "YOUR NAME"),
                ParagraphStyle(
                    "ExecutiveName",
                    parent=name_style,
                    textColor=colors.HexColor("#344054"),
                    fontSize=24
                )
            ))

            if job_title:
                story.append(Paragraph(escape(job_title), job_style))

            if contact:
                story.append(Paragraph(contact, body_style))

            story.append(Spacer(1, 8))

            story.append(HRFlowable(
                width="100%",
                thickness=2,
                color=colors.HexColor("#344054")
            ))

        # CONTENT
        for label, value in sections:

            if value.strip():

                story.append(Paragraph(
                    escape(label),
                    heading_style
                ))

                safe_value = escape(value).replace("\n", "<br/>")

                story.append(Paragraph(
                    safe_value,
                    body_style
                ))

        pdf.build(story)
        buffer.seek(0)

        return buffer.getvalue()

    # =================================================
    # WORD GENERATOR
    # =================================================

    def create_word():

        doc = Document()

        section = doc.sections[0]
        section.top_margin = Inches(.65)
        section.bottom_margin = Inches(.65)
        section.left_margin = Inches(.75)
        section.right_margin = Inches(.75)

        rgb = tuple(
            int(accent[i:i+2], 16) for i in (1, 3, 5)
        )

        # EXECUTIVE HEADER
        if template == "Executive":

            table = doc.add_table(rows=1, cols=1)
            cell = table.cell(0, 0)

            cell.text = name or "YOUR NAME"

            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.bold = True
                    run.font.size = Pt(23)
                    run.font.color.rgb = RGBColor(255, 255, 255)

            # Dark header background
            from docx.oxml import OxmlElement
            from docx.oxml.ns import qn

            shading = OxmlElement("w:shd")
            shading.set(qn("w:fill"), "344054")
            cell._tc.get_or_add_tcPr().append(shading)

        else:

            heading = doc.add_heading(
                name or "YOUR NAME",
                level=0
            )

            for run in heading.runs:
                run.font.color.rgb = RGBColor(*rgb)
                run.font.size = Pt(22)

        if job_title:
            doc.add_paragraph(job_title)

        if contact:
            doc.add_paragraph(
                " | ".join(
                    x for x in [email, phone, location, linkedin] if x
                )
            )

        if template == "Modern Minimalist":
            doc.add_paragraph("─" * 55)

        for label, value in sections:

            if value.strip():

                heading = doc.add_heading(label, level=2)

                for run in heading.runs:
                    run.font.color.rgb = RGBColor(*rgb)
                    run.font.size = Pt(11)

                doc.add_paragraph(value)

        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)

        return buffer.getvalue()

    # =================================================
    # DOWNLOAD
    # =================================================

    st.divider()

    st.subheader("Download Your CV")

    if not name.strip():

        st.info("Enter your full name before downloading your CV.")

    else:

        pdf_data = create_pdf()
        word_data = create_word()

        d1, d2 = st.columns(2)

        with d1:
            st.download_button(
                "📄 Download PDF",
                data=pdf_data,
                file_name="BloomCV_Resume.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True
            )

        with d2:
            st.download_button(
                "📝 Download Word",
                data=word_data,
                file_name="BloomCV_Resume.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )

    st.caption(
        "Review your CV carefully before submitting job applications."
    )
