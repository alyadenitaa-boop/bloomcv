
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
# 2. AUTHENTICATION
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
    padding: 1.5rem 2rem 3rem;
}

/* BRAND */

.brand {
    color: #24476B;
    font-size: 28px;
    font-weight: 800;
    letter-spacing: -1px;
}

/* HERO */

.hero {
    background: linear-gradient(120deg, #DCEAF7, #A9C8E8);
    padding: 60px 50px;
    border-radius: 24px;
    margin: 25px 0 40px;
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
    margin: 0 0 18px;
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
    margin-bottom: 24px;
}

/* FEATURE GRID */

.home-feature-grid {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 18px;
    width: 100%;
    align-items: stretch;
    margin-bottom: 35px;
}

/* ALL FEATURE CARDS HAVE EXACT SAME SIZE */

.home-feature-card {
    width: 100%;
    height: 300px;
    min-height: 300px;
    max-height: 300px;

    box-sizing: border-box;
    background: #FFFFFF;
    border: 1px solid #DCEAF7;
    border-radius: 22px;

    padding: 30px 22px;

    display: flex;
    flex-direction: column;

    overflow: hidden;
    transition: border-color 0.2s ease,
                box-shadow 0.2s ease,
                transform 0.2s ease;
}

.home-feature-card:hover {
    border-color: #A9C8E8;
    box-shadow: 0 8px 22px rgba(36,71,107,0.07);
    transform: translateY(-3px);
}

.home-feature-icon {
    width: 55px;
    height: 55px;
    min-height: 55px;

    display: flex;
    align-items: center;
    justify-content: flex-start;

    font-size: 32px;
    margin-bottom: 25px;
    flex-shrink: 0;
}

.home-feature-card h3 {
    color: #24476B;
    font-size: 18px;
    font-weight: 700;
    line-height: 1.4;

    margin: 0 0 15px;
    min-height: 26px;
    flex-shrink: 0;
}

.home-feature-card p {
    color: #718096;
    font-size: 14px;
    line-height: 1.8;
    margin: 0;
}

/* HOW IT WORKS */

.steps-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 18px;
    align-items: stretch;
    margin: 20px 0 35px;
}

.step-card {
    background: #FFFFFF;
    border: 1px solid #E2ECF5;
    border-radius: 17px;
    padding: 25px;
    min-height: 170px;
    box-sizing: border-box;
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
    line-height: 1.7;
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

/* TABLET */

@media (max-width: 1100px) {
    .home-feature-grid {
        grid-template-columns: repeat(3, minmax(0, 1fr));
    }
}

/* MOBILE */

@media (max-width: 768px) {

    div[data-testid="stAppViewContainer"] section.main
    > div.block-container {
        padding: 1rem 1rem 2rem;
    }

    .brand {
        font-size: 24px;
    }

    .hero {
        padding: 35px 24px;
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

    .home-feature-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 12px;
    }

    .home-feature-card {
        height: 245px;
        min-height: 245px;
        max-height: 245px;
        padding: 20px 16px;
        border-radius: 17px;
    }

    .home-feature-icon {
        margin-bottom: 17px;
        font-size: 28px;
    }

    .home-feature-card h3 {
        font-size: 16px;
    }

    .home-feature-card p {
        font-size: 12px;
    }

    .steps-grid {
        grid-template-columns: 1fr;
    }

    .cta {
        padding: 28px 18px;
    }
}

/* VERY SMALL MOBILE */

@media (max-width: 380px) {
    .home-feature-grid {
        grid-template-columns: 1fr;
    }

    .home-feature-card {
        height: 220px;
        min-height: 220px;
        max-height: 220px;
    }
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# 4. HEADER
# =========================================================

left, right = st.columns([4, 1])

with left:
    st.markdown(
        '<div class="brand">🌸 BloomCV</div>',
        unsafe_allow_html=True
    )

with right:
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
        st.page_link(path, label=label, use_container_width=True)

st.divider()

# =========================================================
# 6. HERO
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

left_button, right_button = st.columns(2)

with left_button:
    if st.button(
        "Create Your CV →",
        type="primary",
        use_container_width=True
    ):
        st.switch_page("pages/3_Create_CV.py")

with right_button:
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
    {
        "icon": "📝",
        "title": "CV Builder",
        "description": "Build your CV with multiple experience entries."
    },
    {
        "icon": "✨",
        "title": "AI Assistant",
        "description": "Improve your CV writing with AI."
    },
    {
        "icon": "🤖",
        "title": "ATS Checker",
        "description": "Review your CV and identify areas for improvement."
    },
    {
        "icon": "🎯",
        "title": "Job Matcher",
        "description": "Compare your CV with a job description."
    },
    {
        "icon": "💾",
        "title": "My CV",
        "description": "Save, edit, and manage your CV documents."
    }
]

cards_html = ""

for feature in features:
    cards_html += f"""
    <div class="home-feature-card">

        <div class="home-feature-icon">
            {feature['icon']}
        </div>

        <h3>{feature['title']}</h3>

        <p>{feature['description']}</p>

    </div>
    """

st.markdown(
    f'<div class="home-feature-grid">{cards_html}</div>',
    unsafe_allow_html=True
)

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
    ("01", "Build", "Fill in your professional information."),
    ("02", "Improve", "Use AI to polish your CV content."),
    ("03", "Download", "Export your CV and get ready to apply.")
]

steps_html = ""

for number, title, description in steps:
    steps_html += f"""
    <div class="step-card">

        <div class="step-number">{number}</div>

        <h3>{title}</h3>

        <p>{description}</p>

    </div>
    """

st.markdown(
    f'<div class="steps-grid">{steps_html}</div>',
    unsafe_allow_html=True
)

# =========================================================
# 9. CALL TO ACTION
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
# 10. FOOTER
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
