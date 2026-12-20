
import streamlit as st
import io
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable
)

from docx import Document
from docx.shared import Inches, Pt, RGBColor

# ==================================================
# BLOOMCV | HOME + CV BUILDER
# ==================================================

st.set_page_config(
    page_title="BloomCV | Build Your Future",
    page_icon="💙",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==================================================
# SESSION STATE
# ==================================================

if "page" not in st.session_state:
    st.session_state.page = "home"

def navigate(page):
    st.session_state.page = page

# ==================================================
# DESIGN SYSTEM
# ==================================================

st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');

:root {
    --navy: #24476B;
    --blue: #638DB8;
    --soft: #A9C8E8;
    --powder: #DCEAF7;
    --ice: #F2F7FC;
    --text: #475467;
}

.stApp {
    background: #FFFFFF;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] {
    background: #FFFFFF;
}

[data-testid="stSidebar"] {
    display: none;
}

.block-container {
    max-width: 1200px;
    padding-top: 0.5rem;
    padding-bottom: 3rem;
}

h1, h2, h3, p {
    font-family: 'DM Sans', sans-serif;
}

/* NAVBAR */

.brand {
    color: var(--navy);
    font-size: 30px;
    font-weight: 800;
    letter-spacing: -1.5px;
    padding-top: 4px;
}

.nav-note {
    color: var(--text);
    font-size: 13px;
}

/* HERO */

.hero {
    background: linear-gradient(135deg, #F2F7FC, #DCEAF7);
    border: 1px solid #DCEAF7;
    border-radius: 24px;
    padding: 42px 36px;
    min-height: 345px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.eyebrow {
    display: inline-block;
    background: #FFFFFF;
    color: #638DB8;
    padding: 9px 15px;
    border-radius: 30px;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.2px;
    width: fit-content;
}

.hero h1 {
    color: #24476B;
    font-family: 'Playfair Display', serif;
    font-size: 46px;
    line-height: 1.16;
    margin: 23px 0 16px;
}

.hero p {
    color: #475467;
    font-size: 14px;
    line-height: 1.9;
    max-width: 490px;
}

/* CV PREVIEW */

.cv-frame {
    background: #F2F7FC;
    border: 1px solid #DCEAF7;
    border-radius: 24px;
    padding: 23px;
}

.cv-paper {
    background: white;
    border-radius: 9px;
    padding: 27px;
    min-height: 345px;
    box-shadow: 0 8px 25px rgba(36,71,107,.08);
}

.cv-name {
    color: #24476B;
    font-size: 23px;
    font-weight: 800;
    border-bottom: 2px solid #638DB8;
    padding-bottom: 12px;
}

.cv-contact {
    color: #667085;
    font-size: 9px;
    margin-top: 9px;
}

.cv-heading {
    color: #638DB8;
    font-size: 10px;
    font-weight: 800;
    margin-top: 21px;
    letter-spacing: .5px;
}

.cv-line {
    height: 5px;
    background: #DCEAF7;
    border-radius: 5px;
    margin-top: 8px;
}

.cv-caption {
    color: #638DB8;
    font-size: 10px;
    text-align: center;
    font-weight: 700;
    letter-spacing: 1px;
    margin-top: 15px;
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

/* FEATURES */

.feature-card {
    background: #F2F7FC;
    border: 1px solid #E4EEF8;
    border-radius: 16px;
    padding: 22px;
    min-height: 175px;
    height: 100%;
}

.feature-icon {
    font-size: 27px;
    margin-bottom: 12px;
}

.feature-card h3 {
    color: #24476B;
    font-size: 16px;
    font-weight: 700;
    margin-bottom: 8px;
}

.feature-card p {
    color: #667085;
    font-size: 12px;
    line-height: 1.8;
}

/* TEMPLATES */

.template-card {
    border: 1px solid #E4EEF8;
    background: #FFFFFF;
    padding: 14px;
    border-radius: 16px;
    height: 100%;
}

.template-paper {
    background: #F2F7FC;
    border-radius: 9px;
    padding: 19px;
    min-height: 205px;
}

.paper-name {
    color: #24476B;
    font-size: 16px;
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
    margin-top: 8px;
}

.template-card h3 {
    color: #24476B;
    font-size: 15px;
    margin-top: 14px;
}

.template-card p {
    color: #667085;
    font-size: 12px;
    line-height: 1.7;
}

/* HOW IT WORKS */

.step-card {
    background: #F2F7FC;
    border-radius: 16px;
    padding: 23px 15px;
    text-align: center;
    min-height: 175px;
}

.step-number {
    background: #DCEAF7;
    color: #24476B;
    width: 39px;
    height: 39px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 14px;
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
    padding: 40px 22px;
    text-align: center;
}

.cta h2 {
    color: #FFFFFF;
    font-family: 'Playfair Display', serif;
    font-size: 29px;
}

.cta p {
    color: #EAF2FA;
    font-size: 13px;
    line-height: 1.8;
}

/* FOOTER */

.footer {
    border-top: 1px solid #E4EEF8;
    margin-top: 42px;
    padding-top: 24px;
    text-align: center;
    color: #667085;
    font-size: 12px;
}

/* BUTTONS */

div.stButton > button {
    min-height: 43px;
    border-radius: 10px;
    font-family: 'DM Sans', sans-serif;
    font-weight: 700;
}

div.stButton > button[kind="primary"] {
    background: #638DB8;
    border: 1px solid #638DB8;
    color: white;
}

div.stButton > button[kind="primary"]:hover {
    background: #24476B;
    border-color: #24476B;
    color: white;
}

div.stButton > button[kind="secondary"] {
    border: 1px solid #DCEAF7;
    color: #24476B;
}

@media(max-width: 700px) {
    .hero {
        padding: 27px 22px;
        min-height: auto;
    }

    .hero h1 {
        font-size: 35px;
    }

    .section-title {
        font-size: 25px;
    }
}
</style>
""")

# ==================================================
# NAVBAR
# ==================================================

# Spacer agar navbar tidak bertabrakan dengan toolbar
st.html('<div style="height:55px;"></div>')

nav1, nav2, nav3, nav4, nav_space = st.columns(
    [2.3, 0.9, 1.0, 1.1, 0.8],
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

# ==================================================
# HOME PAGE
# ==================================================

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

        if st.button(
            "Create My CV →",
            type="primary",
            use_container_width=True
        ):
            navigate("builder")
            st.rerun()

        st.caption(
            "Simple. Professional. Ready for your next opportunity."
        )

    with right:

        st.html("""
        <div class="cv-frame">
            <div class="cv-paper">

                <div class="cv-name">YOUR NAME</div>

                <div class="cv-contact">
                    email@example.com | +62 812 3456 7890
                </div>

                <div class="cv-heading">
                    PROFESSIONAL SUMMARY
                </div>
                <div class="cv-line"></div>
                <div class="cv-line" style="width:85%"></div>

                <div class="cv-heading">
                    WORK EXPERIENCE
                </div>
                <div style="font-size:10px;color:#344054;margin-top:8px">
                    Job Position | Company Name
                </div>
                <div class="cv-line"></div>
                <div class="cv-line" style="width:90%"></div>

                <div class="cv-heading">EDUCATION</div>
                <div class="cv-line"></div>

                <div class="cv-heading">SKILLS</div>
                <div class="cv-line" style="width:80%"></div>

            </div>

            <div class="cv-caption">
                YOUR NEXT OPPORTUNITY STARTS HERE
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

    cols = st.columns(4)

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
    <div class="section-title">
        Find Your Perfect CV Style
    </div>
    <div class="section-subtitle">
        Professional layouts for every career journey.
    </div>
    """)

    templates = [
        ("Classic Professional",
         "Clean, simple, and suitable for any industry."),
        ("Modern Minimalist",
         "A modern look with subtle blue accents."),
        ("Executive",
         "A polished layout for experienced professionals.")
    ]

    cols = st.columns(3)

    for col, template in zip(cols, templates):
        with col:
            st.html(f"""
            <div class="template-card">
                <div class="template-paper">

                    <div class="paper-name">YOUR NAME</div>

                    <div style="font-size:8px;color:#667085;margin-top:6px">
                        email@example.com | Phone Number
                    </div>

                    <div class="paper-heading">
                        PROFESSIONAL SUMMARY
                    </div>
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

    cols = st.columns(3)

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

    # CTA

    st.html("""
    <div class="cta">
        <h2>Ready for Your Next Opportunity?</h2>
        <p>
            Start building a CV that represents your skills,
            experience, and potential.
        </p>
    </div>
    """)

    if st.button(
        "Start Building Your CV →",
        type="primary",
        use_container_width=True
    ):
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

# ==================================================
# FEATURES PAGE
# ==================================================

elif st.session_state.page == "features":

    st.title("Everything You Need to Stand Out")
    st.caption("Explore the tools available in BloomCV.")

    features = [
        ("📄", "CV Builder",
         "Create professional resumes with structured information."),
        ("🌐", "Bilingual CV",
         "Prepare your CV in Indonesian or English."),
        ("🎨", "CV Templates",
         "Choose a design that represents your career goals."),
        ("🔎", "ATS Checker",
         "Review CV structure and important keywords."),
        ("🎯", "Job Matcher",
         "Compare your CV with a job description."),
        ("📥", "PDF and Word Export",
         "Prepare documents for your job applications.")
    ]

    cols = st.columns(3)

    for col, item in zip(cols * 2, features):
        with col:
            st.html(f"""
            <div class="feature-card">
                <div class="feature-icon">{item[0]}</div>
                <h3>{item[1]}</h3>
                <p>{item[2]}</p>
            </div>
            """)

    st.write("")

    if st.button("← Back to Home"):
        navigate("home")
        st.rerun()

# ==================================================
# CV BUILDER PAGE
# ==================================================

elif st.session_state.page == "builder":

    st.title("Create Your CV")
    st.caption("Your professional journey starts here.")

    if st.button("← Back to Home"):
        navigate("home")
        st.rerun()

    st.divider()

    st.subheader("Personal Information")

    name = st.text_input("Full Name")
    email = st.text_input("Email Address")
    phone = st.text_input("Phone Number")
    location = st.text_input("City / Location")
    linkedin = st.text_input("LinkedIn Profile")

    st.subheader("Professional Summary")

    summary = st.text_area(
        "Write a short professional summary",
        height=110
    )

    st.subheader("Education")

    education = st.text_area(
        "Education History",
        placeholder="University, major, graduation year, GPA..."
    )

    st.subheader("Work Experience")

    experience = st.text_area(
        "Work Experience",
        placeholder="Position, company, period, responsibilities..."
    )

    st.subheader("Organization Experience")

    organization = st.text_area(
        "Organization Experience",
        placeholder="Organization, position, period, activities..."
    )

    st.subheader("Skills")

    skills = st.text_area(
        "Your Skills",
        placeholder="Communication, Microsoft Excel, Python..."
    )

    st.subheader("Certifications and Projects")

    certifications = st.text_area("Certifications")
    projects = st.text_area("Projects")

    st.divider()

    st.subheader("CV Preview")

    if name or email or phone:

        st.markdown(f"## {name or 'Your Name'}")
        st.write(" | ".join(
            item for item in [email, phone, location, linkedin] if item
        ))

        st.markdown("**PROFESSIONAL SUMMARY**")
        st.write(summary or "Not filled yet.")

        st.markdown("**EDUCATION**")
        st.write(education or "Not filled yet.")

        st.markdown("**WORK EXPERIENCE**")
        st.write(experience or "Not filled yet.")

        st.markdown("**ORGANIZATION EXPERIENCE**")
        st.write(organization or "Not filled yet.")

        st.markdown("**SKILLS**")
        st.write(skills or "Not filled yet.")

        st.markdown("**CERTIFICATIONS**")
        st.write(certifications or "Not filled yet.")

        st.markdown("**PROJECTS**")
        st.write(projects or "Not filled yet.")

    else:
        st.info("Fill in your information to see your CV preview.")

    st.warning(
        "PDF and Word export will be developed in the next stage."
    )
