
import streamlit as st
import io
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable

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
TEXT = "#475467"

if "page" not in st.session_state:
    st.session_state.page = "home"


def navigate(page):
    st.session_state.page = page


# =====================================================
# GLOBAL CSS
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

/* BRAND */

.brand {
    color: #24476B;
    font-size: 29px;
    font-weight: 800;
    letter-spacing: -1.3px;
}

/* HERO */

.hero {
    background: linear-gradient(135deg, #F2F7FC, #DCEAF7);
    border: 1px solid #DCEAF7;
    border-radius: 24px;
    padding: 42px 34px;
    min-height: 345px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    box-sizing: border-box;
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
    font-family: 'Playfair Display', serif;
    font-size: 45px;
    line-height: 1.15;
    margin: 22px 0 15px;
}

.hero p {
    color: #475467;
    font-size: 14px;
    line-height: 1.9;
}

/* CV MOCKUP */

.cv-frame {
    background: #F2F7FC;
    border: 1px solid #DCEAF7;
    border-radius: 22px;
    padding: 20px;
    box-sizing: border-box;
}

.cv-paper {
    background: white;
    border-radius: 7px;
    padding: 25px;
    min-height: 335px;
    box-shadow: 0 8px 25px rgba(36,71,107,.07);
}

.cv-name {
    color: #24476B;
    font-size: 22px;
    font-weight: 800;
    border-bottom: 2px solid #638DB8;
    padding-bottom: 10px;
}

.cv-heading {
    color: #638DB8;
    font-size: 10px;
    font-weight: 800;
    margin-top: 19px;
}

.cv-line {
    height: 5px;
    background: #DCEAF7;
    border-radius: 5px;
    margin-top: 8px;
}

/* SECTION HEADINGS */

.section-title {
    color: #24476B;
    font-family: 'Playfair Display', serif;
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

/* FEATURE CARDS - EQUAL SIZE */

.feature-card {
    background: #F2F7FC;
    border: 1px solid #E0EBF7;
    border-radius: 17px;
    padding: 25px;
    height: 230px;
    min-height: 230px;
    max-height: 230px;
    width: 100%;
    box-sizing: border-box;

    display: flex;
    flex-direction: column;
    align-items: flex-start;

    overflow: hidden;
}

.feature-icon {
    font-size: 27px;
    line-height: 1;
    height: 42px;
    min-height: 42px;
    display: flex;
    align-items: center;
}

.feature-card h3 {
    color: #24476B;
    font-size: 17px;
    font-weight: 700;
    line-height: 1.35;
    min-height: 46px;
    margin: 12px 0 8px;
    display: flex;
    align-items: center;
}

.feature-card p {
    color: #667085;
    font-size: 13px;
    line-height: 1.7;
    margin: 0;
}

/* TEMPLATE CARDS */

.template-card {
    background: white;
    border: 1px solid #E4EEF8;
    border-radius: 16px;
    padding: 15px;
    height: 330px;
    box-sizing: border-box;
}

.template-paper {
    background: #F2F7FC;
    border-radius: 8px;
    padding: 19px;
    height: 215px;
    box-sizing: border-box;
    overflow: hidden;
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

/* HOW IT WORKS */

.step-card {
    background: #F2F7FC;
    border-radius: 16px;
    padding: 22px 15px;
    text-align: center;
    height: 180px;
    box-sizing: border-box;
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

/* CTA */

.cta {
    background: linear-gradient(135deg, #24476B, #638DB8);
    border-radius: 22px;
    padding: 38px 20px;
    text-align: center;
}

.cta h2 {
    color: white;
    font-family: 'Playfair Display', serif;
    font-size: 29px;
}

.cta p {
    color: #EAF2FA;
    font-size: 13px;
}

/* FOOTER */

.footer {
    border-top: 1px solid #E4EEF8;
    margin-top: 40px;
    padding-top: 22px;
    text-align: center;
    color: #667085;
    font-size: 12px;
}

/* BUTTONS */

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

/* MOBILE */

@media(max-width: 700px) {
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

    .feature-card {
        height: 220px;
        min-height: 220px;
        max-height: 220px;
    }
}
</style>
""")


# =====================================================
# NAVBAR
# =====================================================

st.html('<div style="height:48px"></div>')

nav1, nav2, nav3, nav4, nav5 = st.columns(
    [2.2, 0.9, 1.0, 1.1, 0.8],
    gap="small",
    vertical_alignment="center"
)

with nav1:
    st.html('<div class="brand">BloomCV.</div>')

with nav2:
    if st.button("Home", use_container_width=True):
        navigate("home")
        st.rerun()

with nav3:
    if st.button("Features", use_container_width=True):
        navigate("features")
        st.rerun()

with nav4:
    if st.button("Create CV", type="primary", use_container_width=True):
        navigate("builder")
        st.rerun()

st.divider()


# =====================================================
# HOME PAGE
# =====================================================

if st.session_state.page == "home":

    left, right = st.columns([1.05, 0.95], gap="large")

    with left:
        st.html("""
        <div class="hero">
            <span class="eyebrow">
                YOUR CAREER JOURNEY STARTS HERE
            </span>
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
        <div class="cv-frame">
            <div class="cv-paper">
                <div class="cv-name">YOUR NAME</div>
                <div style="font-size:9px;color:#667085;margin-top:8px">
                    email@example.com | Phone Number
                </div>
                <div class="cv-heading">PROFESSIONAL SUMMARY</div>
                <div class="cv-line"></div>
                <div class="cv-line" style="width:85%"></div>
                <div class="cv-heading">WORK EXPERIENCE</div>
                <div class="cv-line"></div>
                <div class="cv-line" style="width:90%"></div>
                <div class="cv-heading">EDUCATION</div>
                <div class="cv-line"></div>
                <div class="cv-heading">SKILLS</div>
                <div class="cv-line" style="width:80%"></div>
            </div>
        </div>
        """)

    st.write("")
    st.write("")

    # FEATURES

    st.html("""
    <div class="section-title">
        Everything You Need to Stand Out
    </div>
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

    # TEMPLATES

    st.html("""
    <div class="section-title">Find Your Perfect CV Style</div>
    <div class="section-subtitle">
        Professional layouts for every career journey.
    </div>
    """)

    templates = [
        ("Classic Professional", "Clean, simple, and suitable for any industry."),
        ("Modern Minimalist", "A modern look with subtle blue accents."),
        ("Executive", "A polished layout for experienced professionals.")
    ]

    cols = st.columns(3, gap="medium")

    for col, template in zip(cols, templates):
        with col:
            st.html(f"""
            <div class="template-card">
                <div class="template-paper">
                    <div class="paper-name">YOUR NAME</div>
                    <div style="font-size:8px;color:#667085;margin-top:6px">
                        email@example.com | Phone Number
                    </div>
                    <div class="paper-heading">PROFESSIONAL SUMMARY</div>
                    <div class="paper-line"></div>
                    <div class="paper-line" style="width:80%"></div>
                    <div class="paper-heading">EXPERIENCE</div>
                    <div class="paper-line"></div>
                    <div class="paper-line" style="width:90%"></div>
                    <div class="paper-heading">EDUCATION</div>
                    <div class="paper-line" style="width:75%"></div>
                </div>
                <h3>{template[0]}</h3>
                <p>{template[1]}</p>
            </div>
            """)

    st.write("")
    st.write("")

    # HOW IT WORKS

    st.html("""
    <div class="section-title">
        Create Your CV in 3 Simple Steps
    </div>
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

    cols = st.columns(3, gap="medium")

    for col, step in zip(cols, steps):
        with col:
            st.html(f"""
            <div class="step-card">
                <div class="step-number">{step[0]}</div>
                <h3>{step[1]}</h3>
                <p>{step[2]}</p>
            </div>
            """)

    st.write("")
    st.write("")

    st.html("""
    <div class="cta">
        <h2>Ready for Your Next Opportunity?</h2>
        <p>
            Start building a CV that represents your skills,
            experience, and potential.
        </p>
    </div>
    """)

    if st.button("Start Building Your CV →",
                 type="primary", use_container_width=True):
        navigate("builder")
        st.rerun()

    st.html("""
    <div class="footer">
        <div style="font-size:21px;font-weight:800;color:#24476B">
            BloomCV.
        </div>
        <p>Build your future, one CV at a time.</p>
        <p>© 2026 BloomCV. Made to support your next career journey.</p>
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

    setting1, setting2 = st.columns(2)

    with setting1:
        language = st.selectbox(
            "CV Language / Bahasa CV",
            ["English", "Indonesia"]
        )

    with setting2:
        template = st.selectbox(
            "CV Template",
            ["Classic", "Modern", "Executive"]
        )

    is_id = language == "Indonesia"

    accent = {
        "Classic": "#24476B",
        "Modern": "#638DB8",
        "Executive": "#344054"
    }[template]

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

    form_col, preview_col = st.columns([1, 1], gap="large")

    with form_col:

        st.subheader("Informasi Pribadi" if is_id else "Personal Information")

        name = st.text_input("Nama Lengkap" if is_id else "Full Name", key="cv_name")
        job_title = st.text_input("Posisi Profesional" if is_id else "Professional Title", key="cv_job")
        email = st.text_input("Email", key="cv_email")
        phone = st.text_input("Nomor Telepon" if is_id else "Phone Number", key="cv_phone")
        location = st.text_input("Domisili" if is_id else "Location", key="cv_location")
        linkedin = st.text_input("LinkedIn / Portfolio", key="cv_linkedin")

        st.divider()
        st.subheader("Profil Profesional" if is_id else "Professional Summary")
        summary = st.text_area("Ringkasan Profil" if is_id else "Professional Summary", height=110, key="cv_summary")

        st.divider()
        st.subheader("Pengalaman Kerja" if is_id else "Work Experience")
        experience = st.text_area("Pengalaman Kerja" if is_id else "Work Experience", height=130, key="cv_experience")

        st.divider()
        st.subheader("Pendidikan" if is_id else "Education")
        education = st.text_area("Riwayat Pendidikan" if is_id else "Education History", height=100, key="cv_education")

        st.divider()
        st.subheader("Pengalaman Organisasi" if is_id else "Organization Experience")
        organization = st.text_area("Pengalaman Organisasi" if is_id else "Organization Experience", height=100, key="cv_organization")

        st.divider()
        st.subheader("Keahlian" if is_id else "Skills")
        skills = st.text_area("Keahlian" if is_id else "Skills", key="cv_skills")

        st.divider()
        st.subheader("Sertifikasi dan Proyek" if is_id else "Certifications and Projects")
        certifications = st.text_area("Sertifikasi" if is_id else "Certifications", key="cv_certifications")
        projects = st.text_area("Proyek" if is_id else "Projects", key="cv_projects")

    cv_sections = [
        (labels["summary"], summary),
        (labels["experience"], experience),
        (labels["education"], education),
        (labels["organization"], organization),
        (labels["skills"], skills),
        (labels["certifications"], certifications),
        (labels["projects"], projects)
    ]

    with preview_col:

        st.subheader("Preview CV" if is_id else "CV Preview")

        contact = " | ".join(
            escape(x) for x in [email, phone, location, linkedin] if x.strip()
        )

        preview = f"""
        <div style="background:white;border:1px solid #DCEAF7;
        border-radius:9px;padding:25px;min-height:650px;">

            <div style="color:{accent};font-size:23px;font-weight:800;
            border-bottom:2px solid {accent};padding-bottom:10px;">
                {escape(name) if name else "YOUR NAME"}
            </div>

            <div style="color:#667085;font-size:11px;margin-top:8px;">
                {escape(job_title)}<br>{contact}
            </div>
        """

        for label, content in cv_sections:
            if content.strip():
                preview += f"""
                <div style="margin-top:19px;">
                    <div style="color:{accent};font-size:10px;
                    font-weight:800;border-bottom:1px solid #DCEAF7;
                    padding-bottom:6px;margin-bottom:8px;">
                        {label}
                    </div>
                    <div style="font-size:11px;color:#344054;line-height:1.8;">
                        {escape(content).replace(chr(10), '<br>')}
                    </div>
                </div>
                """

        preview += "</div>"

        st.html(preview)

    # =================================================
    # PDF EXPORT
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

        name_style = ParagraphStyle(
            "CVName",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=21,
            leading=26,
            textColor=colors.HexColor(accent),
            alignment=0
        )

        heading_style = ParagraphStyle(
            "CVHeading",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=10,
            textColor=colors.HexColor(accent),
            spaceBefore=13,
            spaceAfter=5
        )

        body_style = ParagraphStyle(
            "CVBody",
            parent=styles["BodyText"],
            fontSize=9,
            leading=14,
            textColor=colors.HexColor("#344054")
        )

        story = [
            Paragraph(escape(name or "YOUR NAME"), name_style),
            Spacer(1, 5)
        ]

        if job_title:
            story.append(Paragraph(escape(job_title), body_style))

        if contact:
            story.append(Paragraph(contact, body_style))

        story.append(Spacer(1, 10))
        story.append(HRFlowable(
            width="100%",
            thickness=1.5,
            color=colors.HexColor(accent)
        ))

        for label, content in cv_sections:
            if content.strip():
                story.append(Paragraph(escape(label), heading_style))
                story.append(Paragraph(
                    escape(content).replace("\n", "<br/>"),
                    body_style
                ))

        pdf.build(story)
        buffer.seek(0)
        return buffer.getvalue()

    # =================================================
    # WORD EXPORT
    # =================================================

    def create_word():

        doc = Document()

        section = doc.sections[0]
        section.top_margin = Inches(.65)
        section.bottom_margin = Inches(.65)
        section.left_margin = Inches(.75)
        section.right_margin = Inches(.75)

        heading = doc.add_heading(name or "YOUR NAME", level=0)

        rgb = tuple(
            int(accent[i:i+2], 16) for i in (1, 3, 5)
        )

        heading.runs[0].font.color.rgb = RGBColor(*rgb)
        heading.runs[0].font.size = Pt(22)

        if job_title:
            doc.add_paragraph(job_title)

        if contact:
            doc.add_paragraph(
                " | ".join(
                    x for x in [email, phone, location, linkedin] if x
                )
            )

        for label, content in cv_sections:
            if content.strip():
                h = doc.add_heading(label, level=2)
                for run in h.runs:
                    run.font.color.rgb = RGBColor(*rgb)
                doc.add_paragraph(content)

        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()

    # =================================================
    # DOWNLOAD BUTTONS
    # =================================================

    st.divider()
    st.subheader("Unduh CV" if is_id else "Download Your CV")

    if not name.strip():
        st.info(
            "Isi nama lengkap terlebih dahulu untuk mengunduh CV."
            if is_id else
            "Enter your full name before downloading your CV."
        )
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
            "Periksa kembali isi CV sebelum digunakan untuk melamar pekerjaan."
            if is_id else
            "Review your CV carefully before submitting job applications."
        )
