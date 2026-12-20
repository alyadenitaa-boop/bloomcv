
import streamlit as st

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="BloomCV | Features",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================
# 2. AUTHENTICATION CHECK
# =========================================================

if st.session_state.get("auth_user") is None:
    st.switch_page("app.py")

user = st.session_state.auth_user
user_email = getattr(user, "email", "User")

# =========================================================
# 3. CUSTOM CSS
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

header[data-testid="stHeader"] {
    background: transparent;
}

div[data-testid="stAppViewContainer"] section.main
> div.block-container {
    max-width: 1450px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    padding-left: 2rem;
    padding-right: 2rem;
}

/* BRAND */

.brand {
    color: #24476B;
    font-size: 28px;
    font-weight: 800;
    letter-spacing: -1px;
}

.brand span {
    margin-right: 8px;
}

/* PAGE HERO */

.page-hero {
    background: linear-gradient(
        120deg,
        #DCEAF7,
        #A9C8E8
    );
    padding: 45px 40px;
    border-radius: 22px;
    margin: 25px 0 35px;
}

.page-label {
    display: inline-block;
    background: rgba(255,255,255,0.65);
    color: #24476B;
    padding: 7px 14px;
    border-radius: 30px;
    font-size: 12px;
    font-weight: 700;
    margin-bottom: 15px;
}

.page-hero h1 {
    color: #24476B;
    font-size: clamp(32px, 4vw, 46px);
    font-weight: 800;
    line-height: 1.2;
    margin-bottom: 12px;
}

.page-hero p {
    color: #365675;
    font-size: 15px;
    line-height: 1.8;
    max-width: 720px;
}

/* SECTION */

.section-heading {
    color: #24476B;
    font-size: 25px;
    font-weight: 800;
    margin-bottom: 8px;
}

.section-description {
    color: #718096;
    font-size: 14px;
    margin-bottom: 24px;
}

/* FEATURE CARDS - UNIFORM SIZE */

.feature-card {
    background: #FFFFFF;
    border: 1px solid #E2ECF5;
    border-radius: 17px;
    padding: 25px;
    height: 245px;
    min-height: 245px;
    box-sizing: border-box;
    margin-bottom: 15px;
    display: flex;
    flex-direction: column;
    transition: all 0.2s ease;
}

.feature-card:hover {
    border-color: #A9C8E8;
    transform: translateY(-3px);
    box-shadow: 0 8px 22px rgba(36,71,107,0.07);
}

.feature-icon {
    width: 53px;
    height: 53px;
    flex-shrink: 0;
    background: #F2F7FC;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 27px;
    margin-bottom: 18px;
}

.feature-card h3 {
    color: #24476B;
    font-size: 18px;
    font-weight: 700;
    margin: 0 0 9px 0;
    min-height: 27px;
}

.feature-card p {
    color: #718096;
    font-size: 13px;
    line-height: 1.8;
    margin: 0;
}

.feature-tag {
    display: inline-block;
    color: #638DB8;
    background: #F2F7FC;
    padding: 5px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
    margin-top: auto;
    align-self: flex-start;
}

/* TEMPLATE CARDS */

.template-card {
    background: white;
    border: 1px solid #E2ECF5;
    border-radius: 16px;
    padding: 22px;
    min-height: 175px;
    height: 175px;
    box-sizing: border-box;
}

.template-card h3 {
    color: #24476B;
    font-size: 17px;
}

.template-card p {
    color: #718096;
    font-size: 13px;
    line-height: 1.7;
}

/* INFORMATION */

.info-box {
    background: #E6F0F9;
    border-left: 4px solid #638DB8;
    border-radius: 10px;
    padding: 20px;
    margin: 25px 0;
}

.info-box h4 {
    color: #24476B;
    margin-bottom: 7px;
}

.info-box p {
    color: #52677D;
    font-size: 13px;
    line-height: 1.7;
}

/* BUTTONS */

div.stButton > button {
    border-radius: 11px;
    min-height: 45px;
    font-family: 'DM Sans', sans-serif;
    font-weight: 600;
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

/* FOOTER */

.footer {
    text-align: center;
    padding: 35px 0 10px;
    color: #718096;
    font-size: 12px;
    line-height: 1.8;
}

/* MOBILE RESPONSIVE */

@media (max-width: 768px) {

    div[data-testid="stAppViewContainer"] section.main
    > div.block-container {
        padding: 1rem 1rem 2rem;
    }

    .brand {
        font-size: 24px;
    }

    .page-hero {
        padding: 32px 23px;
        border-radius: 18px;
    }

    .page-hero h1 {
        font-size: 32px;
    }

    .page-hero p {
        font-size: 14px;
    }

    .section-heading {
        font-size: 22px;
    }

    .feature-card {
        height: auto;
        min-height: 220px;
        padding: 21px;
    }

    .template-card {
        height: auto;
        min-height: 175px;
    }
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# 4. HEADER
# =========================================================

header_left, header_right = st.columns([4, 1])

with header_left:
    st.markdown(
        '<div class="brand">🌸 BloomCV</div>',
        unsafe_allow_html=True
    )

with header_right:
    if st.button("Log Out", use_container_width=True):
        try:
            st.session_state.supabase_client.auth.sign_out()
        except Exception:
            pass

        st.session_state.auth_user = None
        st.session_state.supabase_client = None
        st.switch_page("app.py")

st.caption(f"Logged in as {user_email}")

# =========================================================
# 5. NAVIGATION
# =========================================================

nav_items = [
    ("Home", "pages/1_Home.py"),
    ("Features", "pages/2_Features.py"),
    ("Create CV", "pages/3_Create_CV.py"),
    ("AI Assistant", "pages/4_AI_Assistant.py"),
    ("ATS Checker", "pages/5_ATS_Checker.py"),
    ("Job Matcher", "pages/6_Job_Matcher.py"),
    ("My CV", "pages/7_My_CV.py")
]

nav_columns = st.columns(7)

for column, (label, path) in zip(nav_columns, nav_items):
    with column:
        st.page_link(
            path,
            label=label,
            use_container_width=True
        )

st.divider()

# =========================================================
# 6. PAGE HERO
# =========================================================

st.markdown("""
<div class="page-hero">

    <div class="page-label">
        DISCOVER BLOOMCV
    </div>

    <h1>
        Everything You Need<br>
        to Build a Better CV.
    </h1>

    <p>
        From creating your first CV to improving your professional
        profile, BloomCV brings together practical tools to help
        you prepare for your next career opportunity.
    </p>

</div>
""", unsafe_allow_html=True)

# =========================================================
# 7. MAIN FEATURES
# =========================================================

st.markdown("""
<div class="section-heading">
    Explore Our Features
</div>

<div class="section-description">
    Discover the tools designed to make your CV creation process easier.
</div>
""", unsafe_allow_html=True)

features = [
    {
        "icon": "📝",
        "title": "CV Builder",
        "description": (
            "Build a structured and professional CV by entering "
            "your personal information, education, work experience, "
            "organization experience, certifications, projects, and skills."
        ),
        "tag": "CV CREATION",
        "button": "Create Your CV",
        "page": "pages/3_Create_CV.py"
    },
    {
        "icon": "✨",
        "title": "AI Assistant",
        "description": (
            "Get writing assistance to improve your professional "
            "summary, work experience, and other CV sections. "
            "The AI helps refine your wording while preserving your facts."
        ),
        "tag": "AI POWERED",
        "button": "Try AI Assistant",
        "page": "pages/4_AI_Assistant.py"
    },
    {
        "icon": "🤖",
        "title": "ATS Checker",
        "description": (
            "Review your CV structure, contact information, "
            "important sections, and relevant keywords to identify "
            "potential improvements before submitting your application."
        ),
        "tag": "CV ANALYSIS",
        "button": "Check My CV",
        "page": "pages/5_ATS_Checker.py"
    },
    {
        "icon": "🎯",
        "title": "Job Matcher",
        "description": (
            "Compare your CV with a job description to identify "
            "matching keywords, relevant skills, and qualifications "
            "that may need further attention."
        ),
        "tag": "CAREER MATCHING",
        "button": "Find My Match",
        "page": "pages/6_Job_Matcher.py"
    },
    {
        "icon": "💾",
        "title": "My CV",
        "description": (
            "Keep your saved CV documents organized in one place. "
            "View, edit, download, or delete your CV whenever you need."
        ),
        "tag": "CV MANAGEMENT",
        "button": "View My CV",
        "page": "pages/7_My_CV.py"
    }
]

for start in range(0, len(features), 2):

    row = features[start:start + 2]
    columns = st.columns(2)

    for column, feature in zip(columns, row):

        with column:

            st.markdown(f"""
            <div class="feature-card">

                <div class="feature-icon">
                    {feature['icon']}
                </div>

                <h3>{feature['title']}</h3>

                <p>{feature['description']}</p>

                <span class="feature-tag">
                    {feature['tag']}
                </span>

            </div>
            """, unsafe_allow_html=True)

            if st.button(
                feature["button"] + " →",
                key="feature_" + feature["title"],
                use_container_width=True
            ):
                st.switch_page(feature["page"])

# =========================================================
# 8. CV TEMPLATE SECTION
# =========================================================

st.divider()

st.markdown("""
<div class="section-heading">
    Choose Your CV Style
</div>

<div class="section-description">
    Present your professional profile with a design that suits you.
</div>
""", unsafe_allow_html=True)

templates = [
    {
        "icon": "📄",
        "name": "Classic Professional",
        "description": (
            "A clean and traditional layout suitable for "
            "formal applications and various industries."
        )
    },
    {
        "icon": "✨",
        "name": "Modern Minimalist",
        "description": (
            "A simple and modern design with balanced spacing "
            "and a clean visual hierarchy."
        )
    },
    {
        "icon": "💼",
        "name": "Executive",
        "description": (
            "A polished and structured design for experienced "
            "professionals and leadership-oriented roles."
        )
    }
]

template_columns = st.columns(3)

for column, template in zip(template_columns, templates):

    with column:

        st.markdown(f"""
        <div class="template-card">

            <div style="font-size:30px;margin-bottom:12px">
                {template['icon']}
            </div>

            <h3>{template['name']}</h3>

            <p>{template['description']}</p>

        </div>
        """, unsafe_allow_html=True)

# =========================================================
# 9. HOW BLOOMCV HELPS
# =========================================================

st.divider()

st.markdown("""
<div class="section-heading">
    Your CV Journey, Simplified
</div>

<div class="section-description">
    Use BloomCV as your companion throughout the CV creation process.
</div>
""", unsafe_allow_html=True)

steps = [
    ("01", "Create", "Build your CV with structured sections."),
    ("02", "Improve", "Refine your content with AI assistance."),
    ("03", "Review", "Check your CV and compare it with job requirements."),
    ("04", "Save", "Keep your documents ready for future applications.")
]

step_columns = st.columns(4)

for column, step in zip(step_columns, steps):

    with column:

        st.markdown(f"""
        <div class="template-card">

            <div style="
                color:#638DB8;
                font-size:25px;
                font-weight:800;
                margin-bottom:12px;
            ">
                {step[0]}
            </div>

            <h3>{step[1]}</h3>

            <p>{step[2]}</p>

        </div>
        """, unsafe_allow_html=True)

# =========================================================
# 10. INFORMATION NOTE
# =========================================================

st.markdown("""
<div class="info-box">

    <h4>💡 A Note About BloomCV</h4>

    <p>
        BloomCV provides tools and preliminary analysis to help
        improve your CV. ATS Checker and Job Matcher results are
        intended as guidance, not guarantees of recruitment success
        or official results from an employer's applicant tracking system.
        Always ensure that your CV accurately represents your
        qualifications and experience.
    </p>

</div>
""", unsafe_allow_html=True)

# =========================================================
# 11. CALL TO ACTION
# =========================================================

st.markdown("""
<div style="
    background:#24476B;
    border-radius:20px;
    padding:35px 25px;
    text-align:center;
">

    <h2 style="color:white;font-weight:800">
        Ready to Create Your CV?
    </h2>

    <p style="color:#DCEAF7;font-size:14px">
        Start building a professional CV with BloomCV today.
    </p>

</div>
""", unsafe_allow_html=True)

if st.button(
    "Start Creating My CV →",
    type="primary",
    use_container_width=True
):
    st.switch_page("pages/3_Create_CV.py")

# =========================================================
# 12. FOOTER
# =========================================================

st.markdown("""
<div class="footer">

    <strong style="color:#24476B;font-size:17px">
        🌸 BloomCV
    </strong>

    <br>

    Build your future, one CV at a time.

    <br><br>

    © 2026 BloomCV. All rights reserved.

</div>
""", unsafe_allow_html=True)
