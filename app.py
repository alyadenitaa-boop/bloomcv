
import streamlit as st
import io
import re
from collections import Counter
from xml.sax.saxutils import escape

from pypdf import PdfReader
from docx import Document
from docx.shared import Inches, Pt, RGBColor

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable
)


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
# GLOBAL STYLE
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

.cv-document {
    background: white;
    border: 1px solid #DCEAF7;
    border-radius: 7px;
    padding: 27px;
    min-height: 650px;
    box-shadow: 0 5px 20px rgba(36,71,107,.07);
    color: #344054;
    font-family: Arial,sans-serif;
    overflow-wrap: anywhere;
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
# NAVIGATION BAR
# =====================================================

st.html('<div style="height:48px"></div>')

n1, n2, n3, n4, n5, n6 = st.columns(
    [2.0, .75, .85, 1.0, 1.0, .8],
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

with n5:
    if st.button("ATS Checker", use_container_width=True):
        navigate("ats")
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
            <div style="font-size:10px;color:#667085">
                email@example.com | Phone Number
            </div>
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

    templates = [
        ("Classic Professional", "Clean, simple, and ATS-friendly."),
        ("Modern Minimalist", "A contemporary look with blue accents."),
        ("Executive", "A polished design for experienced professionals.")
    ]

    cols = st.columns(3)

    for col, item in zip(cols, templates):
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

    s1, s2 = st.columns(2)

    with s1:
        language = st.selectbox("CV Language", ["English", "Indonesia"])

    with s2:
        template = st.selectbox(
            "Choose Your Template",
            ["Classic Professional", "Modern Minimalist", "Executive"]
        )

    is_id = language == "Indonesia"

    accent = {
        "Classic Professional": "#24476B",
        "Modern Minimalist": "#638DB8",
        "Executive": "#344054"
    }[template]

    labels = {
        "English": [
            "PROFESSIONAL SUMMARY",
            "WORK EXPERIENCE",
            "EDUCATION",
            "ORGANIZATION EXPERIENCE",
            "SKILLS",
            "CERTIFICATIONS",
            "PROJECTS"
        ],
        "Indonesia": [
            "PROFIL PROFESIONAL",
            "PENGALAMAN KERJA",
            "PENDIDIKAN",
            "PENGALAMAN ORGANISASI",
            "KEAHLIAN",
            "SERTIFIKASI",
            "PROYEK"
        ]
    }[language]

    f, p = st.columns([1, 1], gap="large")

    with f:

        st.subheader("Personal Information" if not is_id else "Informasi Pribadi")

        name = st.text_input("Full Name" if not is_id else "Nama Lengkap", key="cv_name")
        job = st.text_input("Professional Title" if not is_id else "Posisi Profesional", key="cv_job")
        email = st.text_input("Email", key="cv_email")
        phone = st.text_input("Phone Number" if not is_id else "Nomor Telepon", key="cv_phone")
        location = st.text_input("Location" if not is_id else "Domisili", key="cv_location")
        linkedin = st.text_input("LinkedIn / Portfolio", key="cv_linkedin")

        st.divider()

        summary = st.text_area(labels[0], key="cv_summary", height=100)
        experience = st.text_area(labels[1], key="cv_experience", height=120)
        education = st.text_area(labels[2], key="cv_education", height=100)
        organization = st.text_area(labels[3], key="cv_organization", height=100)
        skills = st.text_area(labels[4], key="cv_skills")
        certifications = st.text_area(labels[5], key="cv_certifications")
        projects = st.text_area(labels[6], key="cv_projects")

    sections = [
        (labels[0], summary),
        (labels[1], experience),
        (labels[2], education),
        (labels[3], organization),
        (labels[4], skills),
        (labels[5], certifications),
        (labels[6], projects)
    ]

    contact = " | ".join(
        escape(x) for x in [email, phone, location, linkedin] if x.strip()
    )

    with p:

        st.subheader("CV Preview")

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
        safe_job = escape(job)

        if template == "Classic Professional":
            header = f"""
            <div style="border-bottom:2px solid {accent};padding-bottom:12px">
                <h2 style="color:{accent}">{safe_name}</h2>
                <b>{safe_job}</b>
                <div style="font-size:10px;color:#667085;margin-top:8px">{contact}</div>
            </div>
            """

        elif template == "Modern Minimalist":
            header = f"""
            <div style="border-left:5px solid {accent};padding-left:15px;margin-bottom:20px">
                <h2 style="color:{accent};font-size:27px">{safe_name}</h2>
                <b style="color:{accent}">{safe_job}</b>
                <div style="font-size:10px;color:#667085;margin-top:8px">{contact}</div>
            </div>
            """

        else:
            header = f"""
            <div style="background:#344054;color:white;padding:23px;margin:-27px -27px 22px">
                <h2 style="color:white">{safe_name}</h2>
                <b style="color:#DCEAF7">{safe_job}</b>
                <div style="font-size:10px;color:white;margin-top:8px">{contact}</div>
            </div>
            """

        st.html(f"""
        <div class="cv-document">
            {header}
            {content}
        </div>
        """)

    # PDF AND WORD EXPORT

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
            "Name",
            parent=styles["Title"],
            fontSize=22,
            leading=27,
            textColor=colors.HexColor(accent)
        )

        heading_style = ParagraphStyle(
            "Heading",
            parent=styles["Heading2"],
            fontSize=10,
            textColor=colors.HexColor(accent),
            spaceBefore=14,
            spaceAfter=6
        )

        body_style = ParagraphStyle(
            "Body",
            parent=styles["BodyText"],
            fontSize=9,
            leading=14,
            textColor=colors.HexColor("#344054")
        )

        story = []

        if template == "Executive":
            story.append(Paragraph(
                escape(name or "YOUR NAME"),
                ParagraphStyle(
                    "Exec",
                    parent=name_style,
                    textColor=colors.HexColor("#344054"),
                    fontSize=24
                )
            ))
        else:
            story.append(Paragraph(escape(name or "YOUR NAME"), name_style))

        if job:
            story.append(Paragraph(escape(job), body_style))

        if contact:
            story.append(Paragraph(contact, body_style))

        story.append(Spacer(1, 10))
        story.append(HRFlowable(
            width="100%",
            thickness=2 if template != "Modern Minimalist" else 4,
            color=colors.HexColor(accent)
        ))

        for label, value in sections:
            if value.strip():
                story.append(Paragraph(escape(label), heading_style))
                story.append(Paragraph(
                    escape(value).replace("\n", "<br/>"),
                    body_style
                ))

        pdf.build(story)
        buffer.seek(0)
        return buffer.getvalue()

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

        heading = doc.add_heading(name or "YOUR NAME", level=0)

        for run in heading.runs:
            run.font.color.rgb = RGBColor(*rgb)
            run.font.size = Pt(22)

        if job:
            doc.add_paragraph(job)

        if contact:
            doc.add_paragraph(
                " | ".join(x for x in [email, phone, location, linkedin] if x)
            )

        for label, value in sections:
            if value.strip():
                h = doc.add_heading(label, level=2)
                for run in h.runs:
                    run.font.color.rgb = RGBColor(*rgb)
                doc.add_paragraph(value)

        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()

    st.divider()
    st.subheader("Download Your CV")

    if not name.strip():
        st.info("Enter your full name before downloading your CV.")
    else:

        d1, d2 = st.columns(2)

        with d1:
            st.download_button(
                "📄 Download PDF",
                data=create_pdf(),
                file_name="BloomCV_Resume.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True
            )

        with d2:
            st.download_button(
                "📝 Download Word",
                data=create_word(),
                file_name="BloomCV_Resume.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )


# =====================================================
# ATS CHECKER
# =====================================================

elif st.session_state.page == "ats":

    st.title("ATS Resume Checker")
    st.caption(
        "Analyze your resume and discover how well it matches your target job."
    )

    if st.button("← Back to Home"):
        navigate("home")
        st.rerun()

    st.divider()

    st.html("""
    <div style="
        background:#F2F7FC;
        border:1px solid #DCEAF7;
        border-radius:16px;
        padding:22px;
        margin-bottom:20px;
    ">
        <h3 style="color:#24476B;margin-top:0">
            Make Your CV Application-Ready
        </h3>
        <p style="color:#667085;font-size:13px;line-height:1.8">
            Upload your resume and add a job description to evaluate
            your CV structure, completeness, and keyword relevance.
        </p>
    </div>
    """)

    uploaded_file = st.file_uploader(
        "Upload your CV",
        type=["pdf", "docx"],
        help="Supported formats: PDF and DOCX."
    )

    job_description = st.text_area(
        "Target Job Description",
        height=180,
        placeholder="Paste the job description here..."
    )

    st.caption(
        "For a more relevant keyword analysis, include the complete job description."
    )

    STOPWORDS = set("""
    the and for with from that this are was were you your our their they
    have has had will can may must should into about through across
    pekerjaan dan yang untuk dengan dari pada adalah dalam serta atau
    akan dapat memiliki menjadi terhadap sebagai oleh ini itu saya kami
    mereka kandidat posisi perusahaan pengalaman kemampuan
    """.split())

    def extract_text(file):

        if file.name.lower().endswith(".pdf"):

            reader = PdfReader(file)

            text = []

            for page in reader.pages:
                text.append(page.extract_text() or "")

            return "\n".join(text)

        if file.name.lower().endswith(".docx"):

            doc = Document(file)

            paragraphs = [
                p.text for p in doc.paragraphs if p.text.strip()
            ]

            for table in doc.tables:
                for row in table.rows:
                    paragraphs.append(
                        " ".join(cell.text for cell in row.cells)
                    )

            return "\n".join(paragraphs)

        return ""

    def get_keywords(text):

        words = re.findall(
            r"[A-Za-z][A-Za-z0-9+#.-]{1,}",
            text.lower()
        )

        keywords = [
            word for word in words
            if word not in STOPWORDS and len(word) > 2
        ]

        return Counter(keywords)

    def find_sections(text):

        lower = text.lower()

        section_patterns = {
            "Professional Summary": [
                "summary", "profile", "objective",
                "about me", "ringkasan", "profil"
            ],
            "Work Experience": [
                "experience", "employment", "work history",
                "pengalaman kerja"
            ],
            "Education": [
                "education", "academic", "pendidikan"
            ],
            "Skills": [
                "skills", "competencies", "expertise",
                "keahlian", "keterampilan"
            ],
            "Certifications": [
                "certification", "certifications",
                "sertifikasi", "licenses"
            ],
            "Projects": [
                "projects", "project experience", "proyek"
            ]
        }

        found = {}

        for section, keywords in section_patterns.items():
            found[section] = any(
                keyword in lower for keyword in keywords
            )

        return found

    if st.button(
        "Analyze My CV →",
        type="primary",
        use_container_width=True
    ):

        if uploaded_file is None:

            st.error("Please upload your CV first.")

        else:

            try:

                cv_text = extract_text(uploaded_file)

                if not cv_text.strip():
                    st.error(
                        "No readable text was found. If your PDF is scanned "
                        "or image-based, please upload a text-based PDF or DOCX."
                    )
                    st.stop()

                word_count = len(cv_text.split())
                sections_found = find_sections(cv_text)

                # Contact checks
                has_email = bool(re.search(
                    r"[\w.+-]+@[\w-]+\.[\w.-]+",
                    cv_text
                ))

                has_phone = bool(re.search(
                    r"(\+?\d[\d\s().-]{7,}\d)",
                    cv_text
                ))

                # Structure score: maximum 40
                section_score = (
                    sum(sections_found.values()) / len(sections_found)
                ) * 40

                # Contact score: maximum 10
                contact_score = (
                    int(has_email) * 5 +
                    int(has_phone) * 5
                )

                # Length score: maximum 10
                if 200 <= word_count <= 900:
                    length_score = 10
                elif 100 <= word_count < 200 or 901 <= word_count <= 1200:
                    length_score = 7
                else:
                    length_score = 3

                # Keyword score: maximum 40
                matched = []
                missing = []

                if job_description.strip():

                    job_keywords = get_keywords(job_description)
                    cv_keywords = get_keywords(cv_text)

                    # Focus on distinct job-description terms
                    target_words = set(job_keywords.keys())

                    for word in sorted(target_words):
                        if word in cv_keywords:
                            matched.append(word)
                        else:
                            missing.append(word)

                    if target_words:
                        keyword_score = (
                            len(matched) / len(target_words)
                        ) * 40
                    else:
                        keyword_score = 0

                else:
                    keyword_score = 0

                # Total score
                if job_description.strip():
                    total_score = round(
                        section_score +
                        contact_score +
                        length_score +
                        keyword_score
                    )
                else:
                    # Without job description, score structure only
                    total_score = round(
                        (
                            section_score +
                            contact_score +
                            length_score
                        ) / 60 * 100
                    )

                total_score = max(0, min(100, total_score))

                st.session_state.ats_result = {
                    "score": total_score,
                    "sections": sections_found,
                    "email": has_email,
                    "phone": has_phone,
                    "word_count": word_count,
                    "matched": matched,
                    "missing": missing,
                    "has_job": bool(job_description.strip())
                }

            except Exception as error:
                st.error(f"Unable to analyze this file: {error}")

    # -------------------------------------------------
    # RESULTS
    # -------------------------------------------------

    if "ats_result" in st.session_state:

        result = st.session_state.ats_result

        st.divider()
        st.subheader("Your ATS Analysis Results")

        score_col, detail_col = st.columns([1, 2])

        with score_col:

            st.metric(
                "ATS Readiness Score",
                f"{result['score']}/100"
            )

            st.progress(result["score"] / 100)

            if result["score"] >= 80:
                st.success("Strong initial result")
            elif result["score"] >= 60:
                st.warning("Needs some improvement")
            else:
                st.error("Needs significant improvement")

        with detail_col:

            st.markdown("**CV Overview**")

            st.write(f"Word count: {result['word_count']}")
            st.write(
                "Email detected: " +
                ("Yes" if result["email"] else "No")
            )
            st.write(
                "Phone detected: " +
                ("Yes" if result["phone"] else "No")
            )

            if not result["has_job"]:
                st.info(
                    "Add a job description to calculate keyword relevance. "
                    "The current score only evaluates basic CV readiness."
                )

        st.divider()

        st.subheader("CV Structure Checklist")

        for section, found in result["sections"].items():

            if found:
                st.success(f"✓ {section} detected")
            else:
                st.warning(f"Missing: {section}")

        st.divider()

        st.subheader("Contact Information")

        if result["email"]:
            st.success("Email address detected.")
        else:
            st.warning("Add a professional email address.")

        if result["phone"]:
            st.success("Phone number detected.")
        else:
            st.warning("Add a contact phone number.")

        # Keyword matching
        if result["has_job"]:

            st.divider()
            st.subheader("Job Description Keyword Analysis")

            a, b = st.columns(2)

            with a:
                st.markdown("**Matched Keywords**")

                if result["matched"]:
                    st.success(
                        ", ".join(result["matched"][:40])
                    )
                else:
                    st.info("No matching keywords detected.")

            with b:
                st.markdown("**Potential Missing Keywords**")

                if result["missing"]:
                    st.warning(
                        ", ".join(result["missing"][:40])
                    )
                else:
                    st.success("No missing keywords detected.")

        # Recommendations
        st.divider()
        st.subheader("Recommendations")

        recommendations = []

        if not result["sections"]["Professional Summary"]:
            recommendations.append(
                "Add a professional summary that describes your background and career direction."
            )

        if not result["sections"]["Work Experience"]:
            recommendations.append(
                "Include relevant work or internship experience."
            )

        if not result["sections"]["Education"]:
            recommendations.append(
                "Add your education history."
            )

        if not result["sections"]["Skills"]:
            recommendations.append(
                "Include technical and soft skills relevant to your target role."
            )

        if not result["sections"]["Certifications"]:
            recommendations.append(
                "Add relevant certifications if you have them."
            )

        if not result["email"]:
            recommendations.append(
                "Add a valid email address."
            )

        if not result["phone"]:
            recommendations.append(
                "Add a contact phone number."
            )

        if result["word_count"] < 200:
            recommendations.append(
                "Your CV may be too short. Add relevant accomplishments and details."
            )

        if result["word_count"] > 900:
            recommendations.append(
                "Consider shortening your CV and prioritizing relevant information."
            )

        if result["has_job"] and result["missing"]:
            recommendations.append(
                "Review the missing keywords and include relevant ones naturally "
                "where they accurately describe your experience."
            )

        if recommendations:

            for i, recommendation in enumerate(recommendations, 1):
                st.write(f"{i}. {recommendation}")

        else:
            st.success(
                "Your CV meets the basic checks. Continue tailoring it "
                "to each position you apply for."
            )

        st.caption(
            "This is a rule-based screening aid, not an official ATS score "
            "or a guarantee of passing an employer's recruitment system."
        )

        if st.button("Clear Analysis"):
            del st.session_state.ats_result
            st.rerun()


# =====================================================
# END OF BLOOMCV
# =====================================================
