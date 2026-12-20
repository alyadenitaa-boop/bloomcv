
import streamlit as st

# =====================================================
# BLOOMCV - HOME PAGE
# =====================================================

st.set_page_config(
    page_title="BloomCV | Build Your Future",
    page_icon="💙",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =====================================================
# COLOR PALETTE & CUSTOM CSS
# =====================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');

:root {
    --powder: #DCEAF7;
    --soft-blue: #A9C8E8;
    --dusty-blue: #638DB8;
    --navy: #24476B;
    --ice: #F2F7FC;
    --white: #FFFFFF;
    --text: #475467;
}

.stApp {
    background-color: #FFFFFF;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    display: none;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}

h1, h2, h3, p {
    font-family: 'DM Sans', sans-serif;
}

.hero {
    background: linear-gradient(135deg, #F2F7FC 0%, #DCEAF7 100%);
    border-radius: 26px;
    padding: 55px 45px;
    margin-top: 18px;
    border: 1px solid #DCEAF7;
}

.eyebrow {
    display: inline-block;
    background: #FFFFFF;
    color: #638DB8;
    padding: 8px 15px;
    border-radius: 30px;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.3px;
}

.hero h1 {
    color: #24476B;
    font-family: 'Playfair Display', serif;
    font-size: clamp(36px, 5vw, 56px);
    line-height: 1.15;
    margin: 22px 0 16px 0;
    font-weight: 700;
}

.hero p {
    color: #475467;
    font-size: 16px;
    line-height: 1.8;
    max-width: 570px;
}

.section-title {
    color: #24476B;
    font-family: 'Playfair Display', serif;
    font-size: 32px;
    font-weight: 700;
    text-align: center;
    margin-bottom: 10px;
}

.section-subtitle {
    color: #667085;
    text-align: center;
    font-size: 14px;
    line-height: 1.7;
    margin-bottom: 30px;
}

.feature-card {
    background: #F2F7FC;
    border: 1px solid #E4EEF8;
    border-radius: 17px;
    padding: 23px;
    min-height: 175px;
    height: 100%;
}

.feature-icon {
    font-size: 27px;
    margin-bottom: 12px;
}

.feature-card h3 {
    color: #24476B;
    font-size: 17px;
    margin: 0 0 8px 0;
}

.feature-card p {
    color: #667085;
    font-size: 13px;
    line-height: 1.7;
    margin: 0;
}

.template-card {
    background: #FFFFFF;
    border: 1px solid #E4EEF8;
    border-radius: 17px;
    padding: 14px;
    height: 100%;
}

.template-paper {
    background: #F2F7FC;
    border-radius: 10px;
    padding: 18px;
    min-height: 195px;
}

.paper-name {
    color: #24476B;
    font-size: 16px;
    font-weight: 800;
    border-bottom: 2px solid #638DB8;
    padding-bottom: 8px;
}

.paper-line {
    height: 5px;
    background: #C9D9E9;
    border-radius: 5px;
    margin-top: 9px;
}

.paper-heading {
    color: #638DB8;
    font-size: 9px;
    font-weight: 800;
    margin-top: 13px;
}

.step-card {
    text-align: center;
    padding: 22px 14px;
    background: #F2F7FC;
    border-radius: 16px;
    height: 100%;
}

.step-number {
    background: #DCEAF7;
    color: #24476B;
    width: 38px;
    height: 38px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    margin: 0 auto 13px auto;
}

.step-card h3 {
    color: #24476B;
    font-size: 16px;
}

.step-card p {
    color: #667085;
    font-size: 12px;
    line-height: 1.6;
}

.cta {
    background: linear-gradient(135deg, #24476B, #638DB8);
    border-radius: 22px;
    padding: 38px 25px;
    text-align: center;
    margin-top: 20px;
}

.cta h2 {
    color: #FFFFFF;
    font-family: 'Playfair Display', serif;
    font-size: 30px;
}

.cta p {
    color: #EAF2FA;
    font-size: 14px;
}

.footer {
    border-top: 1px solid #E4EEF8;
    margin-top: 45px;
    padding: 20px 0 5px 0;
    text-align: center;
    color: #667085;
    font-size: 12px;
}

div.stButton > button,
div.stLinkButton > a {
    border-radius: 10px;
    font-weight: 700;
}

div.stButton > button[kind="primary"] {
    background: #638DB8;
    border: 1px solid #638DB8;
    color: white;
    min-height: 45px;
}

div.stButton > button[kind="primary"]:hover {
    background: #24476B;
    border-color: #24476B;
    color: white;
}

div.stButton > button[kind="secondary"] {
    color: #24476B;
    border: 1px solid #A9C8E8;
    min-height: 45px;
}

@media(max-width: 700px) {
    .hero {
        padding: 30px 23px;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# NAVIGATION BAR
# =====================================================

nav1, nav2, nav3, nav4 = st.columns([2.4, 1, 1, 1.2])

with nav1:
    st.markdown(
        "<h2 style='color:#24476B; margin:0;'>BloomCV<span style='color:#638DB8;'>.</span></h2>",
        unsafe_allow_html=True
    )

with nav2:
    st.markdown(
        "<p style='color:#24476B; text-align:center; padding-top:8px; font-weight:600;'>Home</p>",
        unsafe_allow_html=True
    )

with nav3:
    st.markdown(
        "<p style='color:#667085; text-align:center; padding-top:8px;'>Features</p>",
        unsafe_allow_html=True
    )

with nav4:
    st.markdown(
        "<p style='color:#667085; text-align:center; padding-top:8px;'>Templates</p>",
        unsafe_allow_html=True
    )


st.divider()


# =====================================================
# HERO SECTION
# =====================================================

left, right = st.columns([1.15, 0.85], gap="large")

with left:

    st.markdown("""
    <div class="hero">
        <span class="eyebrow">YOUR CAREER JOURNEY STARTS HERE</span>

        <h1>Build a CV<br>That Opens Doors.</h1>

        <p>
            Your experience deserves a professional presentation.
            Create a clean, ATS-friendly CV that tells your story
            and brings you closer to your next opportunity.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    st.page_link(
        "pages/1_CV_Builder.py",
        label="Create My CV →",
        icon=":material/description:"
    )

    st.caption("Simple. Professional. Ready for your next opportunity.")


with right:

    st.markdown("""
    <div style="
        background:#F2F7FC;
        border-radius:24px;
        padding:25px;
        margin-top:18px;
        border:1px solid #DCEAF7;
    ">
        <div style="
            background:#FFFFFF;
            border-radius:12px;
            padding:25px;
            box-shadow:0 8px 25px rgba(36,71,107,0.08);
        ">
            <div style="
                font-size:21px;
                color:#24476B;
                font-weight:800;
                border-bottom:2px solid #638DB8;
                padding-bottom:12px;
            ">
                YOUR NAME
            </div>

            <div style="font-size:9px;color:#667085;margin-top:8px;">
                email@example.com | +62 812 3456 7890
            </div>

            <div style="font-size:12px;color:#638DB8;font-weight:800;margin-top:23px;">
                PROFESSIONAL SUMMARY
            </div>
            <div style="height:5px;background:#DCEAF7;border-radius:5px;margin-top:8px;"></div>
            <div style="height:5px;background:#DCEAF7;border-radius:5px;margin-top:7px;width:85%;"></div>

            <div style="font-size:12px;color:#638DB8;font-weight:800;margin-top:20px;">
                WORK EXPERIENCE
            </div>
            <div style="font-size:10px;color:#344054;font-weight:700;margin-top:8px;">
                Job Position | Company Name
            </div>
            <div style="height:5px;background:#DCEAF7;border-radius:5px;margin-top:8px;"></div>
            <div style="height:5px;background:#DCEAF7;border-radius:5px;margin-top:7px;width:90%;"></div>

            <div style="font-size:12px;color:#638DB8;font-weight:800;margin-top:20px;">
                EDUCATION
            </div>
            <div style="height:5px;background:#DCEAF7;border-radius:5px;margin-top:8px;"></div>
        </div>
        <div style="
            text-align:center;
            color:#638DB8;
            font-size:12px;
            font-weight:700;
            margin-top:15px;
        ">
            YOUR NEXT OPPORTUNITY STARTS HERE
        </div>
    </div>
    """, unsafe_allow_html=True)


st.markdown("<div style='height:45px'></div>", unsafe_allow_html=True)


# =====================================================
# FEATURES SECTION
# =====================================================

st.markdown(
    '<div class="section-title">Everything You Need to Stand Out</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-subtitle">The tools you need to create a professional CV with confidence.</div>',
    unsafe_allow_html=True
)

features = [
    ("📄", "ATS-Friendly CV", "Create clean, structured resumes designed for easy system readability."),
    ("🎨", "Professional Templates", "Choose from carefully designed and professional CV layouts."),
    ("🔎", "ATS Checker", "Review your CV structure, content, and important keywords."),
    ("⬇️", "Easy Download", "Export your finished CV into convenient document formats.")
]

cols = st.columns(4)

for col, feature in zip(cols, features):
    with col:
        st.markdown(f"""
        <div class="feature-card">
            <div class="feature-icon">{feature[0]}</div>
            <h3>{feature[1]}</h3>
            <p>{feature[2]}</p>
        </div>
        """, unsafe_allow_html=True)


st.markdown("<div style='height:55px'></div>", unsafe_allow_html=True)


# =====================================================
# TEMPLATES SECTION
# =====================================================

st.markdown(
    '<div class="section-title">Find Your Perfect CV Style</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-subtitle">Professional layouts for every career journey.</div>',
    unsafe_allow_html=True
)

templates = [
    ("Classic Professional", "Clean, simple, and suitable for any industry."),
    ("Modern Minimalist", "A modern look with subtle blue accents."),
    ("Executive", "A polished layout for experienced professionals.")
]

template_cols = st.columns(3)

for col, template in zip(template_cols, templates):

    with col:

        st.markdown(f"""
        <div class="template-card">
            <div class="template-paper">
                <div class="paper-name">YOUR NAME</div>
                <div style="font-size:8px;color:#667085;margin-top:6px;">
                    email@example.com | Phone Number
                </div>

                <div class="paper-heading">PROFESSIONAL SUMMARY</div>
                <div class="paper-line"></div>
                <div class="paper-line" style="width:80%;"></div>

                <div class="paper-heading">EXPERIENCE</div>
                <div class="paper-line"></div>
                <div class="paper-line" style="width:90%;"></div>

                <div class="paper-heading">EDUCATION</div>
                <div class="paper-line" style="width:75%;"></div>
            </div>
            <h4 style="color:#24476B;margin:14px 0 5px 0;font-size:16px;">
                {template[0]}
            </h4>
            <p style="color:#667085;font-size:12px;margin:0;">
                {template[1]}
            </p>
        </div>
        """, unsafe_allow_html=True)


st.markdown("<div style='height:55px'></div>", unsafe_allow_html=True)


# =====================================================
# HOW IT WORKS
# =====================================================

st.markdown(
    '<div class="section-title">Create Your CV in 3 Simple Steps</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-subtitle">From your experience to a professional resume, made simple.</div>',
    unsafe_allow_html=True
)

steps = [
    ("01", "Enter Your Details", "Add your personal information, education, experience, and skills."),
    ("02", "Choose Your Template", "Select a professional layout that suits your career goals."),
    ("03", "Download Your CV", "Review your resume and download your finished document.")
]

step_cols = st.columns(3)

for col, step in zip(step_cols, steps):

    with col:
        st.markdown(f"""
        <div class="step-card">
            <div class="step-number">{step[0]}</div>
            <h3>{step[1]}</h3>
            <p>{step[2]}</p>
        </div>
        """, unsafe_allow_html=True)


st.markdown("<div style='height:45px'></div>", unsafe_allow_html=True)


# =====================================================
# CALL TO ACTION
# =====================================================

st.markdown("""
<div class="cta">
    <h2>Ready for Your Next Opportunity?</h2>
    <p>
        Start building a CV that represents your skills,
        experience, and potential.
    </p>
</div>
""", unsafe_allow_html=True)

st.page_link(
    "pages/1_CV_Builder.py",
    label="Start Building Your CV →",
    icon=":material/arrow_forward:"
)


# =====================================================
# FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    <div style="font-size:19px;font-weight:800;color:#24476B;">
        BloomCV.
    </div>
    <p>
        Build your future, one CV at a time.
    </p>
    <p>
        © 2026 BloomCV. Made to support your next career journey.
    </p>
</div>
""", unsafe_allow_html=True)

