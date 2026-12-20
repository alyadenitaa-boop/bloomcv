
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

# =========================================================
# 3. BRAND COLORS
# =========================================================

NAVY = "#24476B"
DUSTY = "#638DB8"
SOFT = "#A9C8E8"
POWDER = "#DCEAF7"
ICE = "#F2F7FC"
TEXT = "#263B50"
MUTED = "#718096"

# =========================================================
# 4. CUSTOM CSS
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
    max-width: 1250px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    padding-left: 2rem;
    padding-right: 2rem;
}

/* NAVBAR */

.navbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 0 20px;
    border-bottom: 1px solid #DCEAF7;
    margin-bottom: 35px;
}

.brand {
    font-size: 28px;
    font-weight: 800;
    color: #24476B;
    letter-spacing: -1px;
}

.brand span {
    margin-right: 8px;
}

/* HERO */

.hero {
    background: linear-gradient(
        120deg,
        #DCEAF7 0%,
        #A9C8E8 100%
    );
    padding: 65px 55px;
    border-radius: 24px;
    margin-bottom: 45px;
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

/* SECTION */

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

/* FEATURE CARDS */

.feature-card {
    background: white;
    border: 1px solid #E2ECF5;
    border-radius: 17px;
    padding: 23px;
    min-height: 175px;
    margin-bottom: 12px;
    transition: 0.2s ease;
}

.feature-card:hover {
    border-color: #A9C8E8;
    transform: translateY(-3px);
}

.feature-icon {
    font-size: 27px;
    margin-bottom: 12px;
}

.feature-card h3 {
    color: #24476B;
    font-size: 17px;
    font-weight: 700;
}

.feature-card p {
    color: #718096;
    font-size: 13px;
    line-height: 1.7;
}

/* HOW IT WORKS */

.step-card {
    background: white;
    border-radius: 16px;
    padding: 23px;
    border: 1px solid #E2ECF5;
    min-height: 150px;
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

/* CTA */

.cta {
    background: #24476B;
    border-radius: 20px;
    padding: 38px;
    margin-top: 35px;
    text-align: center;
}

.cta h2 {
    color: white;
    font-size: 27px;
    font-weight: 800;
}

.cta p {
    color: #DCEAF7;
    font-size: 14px;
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

/* MOBILE */

@media (max-width: 768px) {
    div[data-testid="stAppViewContainer"] section.main
    > div.block-container {
        padding: 1rem 1rem 2rem;
    }

    .navbar {
        margin-bottom: 22px;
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

    .cta {
        padding: 28px 18px;
    }
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# 5. NAVBAR
# =========================================================

user = st.session_state.auth_user
user_email = getattr(user, "email", "User")

nav_left, nav_right = st.columns([4, 1])

with nav_left:
    st.markdown("""
    <div class="navbar">
        <div class="brand">
            <span>🌸</span>BloomCV
        </div>
    </div>
    """, unsafe_allow_html=True)

with nav_right:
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
# 6. NAVIGATION MENU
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
# 7. HERO SECTION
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
        Create a professional, ATS-friendly CV that
        highlights your potential. Get support from AI,
        explore customizable templates, and prepare
        yourself for your next career opportunity.
    </p>

</div>
""", unsafe_allow_html=True)

hero_left, hero_right = st.columns([1.4, 1])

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
# 8. FEATURES SECTION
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
        "Create a professional CV with customizable templates and structured sections."
    ),
    (
        "✨",
        "AI Assistant",
        "Improve your professional summary and work experience with AI."
    ),
    (
        "🤖",
        "ATS Checker",
        "Review your CV structure and identify potential areas for improvement."
    ),
    (
        "🎯",
        "Job Matcher",
        "Compare your CV with job descriptions and identify relevant keywords."
    ),
    (
        "💾",
        "My CV",
        "Save, edit, download, and manage your CV documents in one place."
    ),
    (
        "🎨",
        "Professional Templates",
        "Choose a CV design that matches your professional identity."
    )
]

feature_columns = st.columns(3)

for index, feature in enumerate(features):
    with feature_columns[index % 3]:
        st.markdown(f"""
        <div class="feature-card">
            <div class="feature-icon">{feature[0]}</div>
            <h3>{feature[1]}</h3>
            <p>{feature[2]}</p>
        </div>
        """, unsafe_allow_html=True)

# =========================================================
# 9. HOW IT WORKS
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
        "Enter your personal information, education, experience, and skills."
    ),
    (
        "02",
        "Improve",
        "Use AI-powered assistance to polish your CV content."
    ),
    (
        "03",
        "Download",
        "Preview and export your professional CV."
    )
]

step_columns = st.columns(3)

for column, step in zip(step_columns, steps):
    with column:
        st.markdown(f"""
        <div class="step-card">
            <div class="step-number">{step[0]}</div>
            <h3>{step[1]}</h3>
            <p>{step[2]}</p>
        </div>
        """, unsafe_allow_html=True)

# =========================================================
# 10. CALL TO ACTION
# =========================================================

st.markdown("""
<div class="cta">
    <h2>Ready to Build Your Next CV?</h2>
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
# 11. FOOTER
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
