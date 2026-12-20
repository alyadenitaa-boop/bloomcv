
import streamlit as st

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="BloomCV | Home",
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

/* =====================================================
   BRAND
===================================================== */

.brand {
    color: #24476B;
    font-size: 28px;
    font-weight: 800;
    letter-spacing: -1px;
}

.brand span {
    margin-right: 8px;
}

/* =====================================================
   HERO SECTION
===================================================== */

.hero {
    background: linear-gradient(
        120deg,
        #DCEAF7 0%,
        #A9C8E8 100%
    );
    padding: 65px 55px;
    border-radius: 24px;
    margin: 25px 0 45px;
}

.hero-label {
    display: inline-block;
    background: rgba(255,255,255,0.65);
    color: #24476B;
    padding: 7px 15px;
    border-radius: 30px;
    font-size: 12px;
    font-weight: 700;
    margin-bottom: 18px;
}

.hero h1 {
    color: #24476B;
    font-size: clamp(34px, 5vw, 55px);
    font-weight: 800;
    line-height: 1.15;
    letter-spacing: -1.8px;
    margin-bottom: 18px;
}

.hero p {
    color: #365675;
    font-size: 16px;
    line-height: 1.8;
    max-width: 650px;
}

/* =====================================================
   SECTION HEADINGS
===================================================== */

.section-heading {
    color: #24476B;
    font-size: 27px;
    font-weight: 800;
    margin-bottom: 8px;
}

.section-description {
    color: #718096;
    font-size: 14px;
    margin-bottom: 25px;
}

/* =====================================================
   FEATURE CARDS - ALL EQUAL SIZE
===================================================== */

.home-feature-card {
    width: 100%;
    height: 265px !important;
    min-height: 265px !important;
    max-height: 265px !important;
    box-sizing: border-box !important;

    background: #FFFFFF;
    border: 1px solid #E2ECF5;
    border-radius: 17px;

    padding: 24px 20px;
    margin-bottom: 15px;

    display: flex;
    flex-direction: column;

    overflow: hidden;
    transition: border-color 0.2s ease,
                box-shadow 0.2s ease;
}

.home-feature-card:hover {
    border-color: #A9C8E8;
    box-shadow: 0 8px 22px rgba(36,71,107,0.07);
}

.home-feature-icon {
    width: 53px;
    height: 53px;
    min-height: 53px;
    flex-shrink: 0;

    background: #F2F7FC;
    border-radius: 14px;

    display: flex;
    align-items: center;
    justify-content: center;

    font-size: 27px;
    margin-bottom: 18px;
}

.home-feature-card h3 {
    color: #24476B;
    font-size: 18px;
    font-weight: 700;

    line-height: 1.4;
    min-height: 27px;
    margin: 0 0 12px 0;

    flex-shrink: 0;
}

.home-feature-card p {
    color: #718096;
    font-size: 13px;
    line-height: 1.8;
    margin: 0;
}

/* =====================================================
   HOW IT WORKS CARDS
===================================================== */

.step-card {
    background: #FFFFFF;
    border: 1px solid #E2ECF5;
    border-radius: 16px;

    height: 175px;
    min-height: 175px;
    box-sizing: border-box;

    padding: 23px;
    margin-bottom: 12px;
}

.step-number {
    color: #638DB8;
    font-size: 25px;
    font-weight: 800;
}

.step-card h3 {
    color: #24476B;
    font-size: 17px;
}

.step-card p {
    color: #718096;
    font-size: 13px;
    line-height: 1.6;
}

/* =====================================================
   CTA
===================================================== */

.cta {
    background: #24476B;
    border-radius: 20px;
    padding: 38px;
    margin-top: 35px;
    text-align: center;
}

.cta h2 {
    color: #FFFFFF;
    font-size: 27px;
    font-weight: 800;
}

.cta p {
    color: #DCEAF7;
    font-size: 14px;
}

/* =====================================================
   BUTTONS
===================================================== */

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

/* =====================================================
   FOOTER
===================================================== */

.footer {
    text-align: center;
    padding: 35px 0 10px;
    color: #718096;
    font-size: 12px;
    line-height: 1.8;
}

/* =====================================================
   TABLET
===================================================== */

@media (max-width: 1100px) {
    .home-feature-card {
        height: 265px !important;
        min-height: 265px !important;
        max-height: 265px !important;
    }
}

/* =====================================================
   MOBILE
===================================================== */

@media (max-width: 768px) {

    div[data-testid="stAppViewContainer"] section.main
    > div.block-container {
        padding: 1rem 1rem 2rem;
    }

    .brand {
        font-size: 24px;
    }

    .hero {
        padding: 35px 25px;
        border-radius: 18px;
    }

    .hero h1 {
        font-size: 34px;
    }

    .hero p {
        font-size: 14px;
    }

    .section-heading {
        font-size: 23px;
    }

    .home-feature-card {
        height: 220px !important;
        min-height: 220px !important;
        max-height: 220px !important;
        padding: 21px;
    }

    .step-card {
        height: auto;
        min-height: 150px;
    }

    .cta {
        padding: 28px 18px;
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

st.caption(f"Welcome back, {user_email}!")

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
# 6. HERO SECTION
# =========================================================

st.markdown("""
<div class="hero">

    <div class="hero-label">
        YOUR CAREER JOURNEY STARTS HERE
    </div>

    <h1>
        Build Your Future,<br>
        One CV at a Time.
    </h1>

    <p>
        Create a professional, ATS-friendly CV that helps you
        present your potential and take the next step in your career.
        Get support from AI, explore customizable templates,
        and prepare yourself for your next opportunity.
    </p>

</div>
""", unsafe_allow_html=True)

hero_left, hero_right = st.columns(2)

with hero_left:
    if st.button(
        "Create Your CV →",
        type="primary",
        use_container_width=True
    ):
        st.switch_page("pages/3_Create_CV.py")

with hero_right:
    if st.button(
        "Explore Features",
        use_container_width=True
    ):
        st.switch_page("pages/2_Features.py")

st.write("")

# =========================================================
# 7. FEATURES SECTION
# =========================================================

st.markdown("""
<div class="section-heading">
    Everything You Need to Grow
</div>

<div class="section-description">
    Powerful tools to help you build a stronger professional profile.
</div>
""", unsafe_allow_html=True)

features = [
    (
        "📝",
        "CV Builder",
        "Build your CV with multiple experience entries."
    ),
    (
        "✨",
        "AI Assistant",
        "Improve your CV writing with AI."
    ),
    (
        "🤖",
        "ATS Checker",
        "Review your CV and identify areas for improvement."
    ),
    (
        "🎯",
        "Job Matcher",
        "Compare your CV with a job description."
    ),
    (
        "💾",
        "My CV",
        "Save, edit, and manage your CV documents."
    )
]

feature_columns = st.columns(5)

for column, feature in zip(feature_columns, features):

    with column:

        st.markdown(f"""
        <div class="home-feature-card">

            <div class="home-feature-icon">
                {feature[0]}
            </div>

            <h3>
                {feature[1]}
            </h3>

            <p>
                {feature[2]}
            </p>

        </div>
        """, unsafe_allow_html=True)

# =========================================================
# 8. HOW IT WORKS
# =========================================================

st.markdown("""
<div class="section-heading">
    How BloomCV Works
</div>

<div class="section-description">
    Three simple steps to prepare your professional CV.
</div>
""", unsafe_allow_html=True)

steps = [
    (
        "01",
        "Build",
        "Fill in your professional information."
    ),
    (
        "02",
        "Improve",
        "Use AI to polish your CV content."
    ),
    (
        "03",
        "Download",
        "Export your CV and get ready to apply."
    )
]

step_columns = st.columns(3)

for column, step in zip(step_columns, steps):

    with column:

        st.markdown(f"""
        <div class="step-card">

            <div class="step-number">
                {step[0]}
            </div>

            <h3>{step[1]}</h3>

            <p>{step[2]}</p>

        </div>
        """, unsafe_allow_html=True)

# =========================================================
# 9. CALL TO ACTION
# =========================================================

st.markdown("""
<div class="cta">

    <h2>
        Ready to Build Your Next CV?
    </h2>

    <p>
        Take the next step in your career with BloomCV.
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
# 10. FOOTER
# =========================================================

st.markdown("""
<div class="footer">

    <span style="
        color:#24476B;
        font-weight:800;
        font-size:17px;
    ">
        🌸 BloomCV
    </span>

    <br>

    Build your future, one CV at a time.

    <br><br>

    © 2026 BloomCV. All rights reserved.

</div>
""", unsafe_allow_html=True)
