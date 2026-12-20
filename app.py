
import streamlit as st

# ==========================================
# BLOOMCV
# ==========================================

st.set_page_config(
    page_title="BloomCV | Build Your Future",
    page_icon="💙",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# COLOR PALETTE
# ==========================================

NAVY = "#24476B"
DUSTY_BLUE = "#638DB8"
POWDER = "#DCEAF7"
ICE = "#F2F7FC"
WHITE = "#FFFFFF"
TEXT = "#475467"

# ==========================================
# SESSION STATE
# ==========================================

if "page" not in st.session_state:
    st.session_state.page = "home"


def go_home():
    st.session_state.page = "home"


def go_builder():
    st.session_state.page = "builder"


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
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
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

.brand {
    color: #24476B;
    font-size: 28px;
    font-weight: 800;
}

.hero {
    background: linear-gradient(135deg, #F2F7FC, #DCEAF7);
    border: 1px solid #DCEAF7;
    border-radius: 25px;
    padding: 42px 35px;
}

.eyebrow {
    display: inline-block;
    background: white;
    color: #638DB8;
    padding: 8px 14px;
    border-radius: 30px;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1px;
}

.hero h1 {
    color: #24476B;
    font-family: 'Playfair Display', serif;
    font-size: 48px;
    line-height: 1.15;
    margin: 22px 0 15px 0;
}

.hero p {
    color: #475467;
    font-size: 15px;
    line-height: 1.8;
}

.section-title {
    color: #24476B;
    font-family: 'Playfair Display', serif;
    font-size: 30px;
    text-align: center;
    font-weight: 700;
}

.section-subtitle {
    color: #667085;
    text-align: center;
    font-size: 14px;
    margin-bottom: 30px;
}

.feature-card {
    background: #F2F7FC;
    border: 1px solid #E4EEF8;
    border-radius: 17px;
    padding: 22px;
    min-height: 175px;
}

.feature-icon {
    font-size: 27px;
}

.feature-card h3 {
    color: #24476B;
    font-size: 17px;
}

.feature-card p {
    color: #667085;
    font-size: 13px;
    line-height: 1.7;
}

.template-card {
    border: 1px solid #E4EEF8;
    border-radius: 16px;
    padding: 15px;
    background: white;
}

.template-paper {
    background: #F2F7FC;
    border-radius: 10px;
    padding: 20px;
    min-height: 190px;
}

.paper-name {
    color: #24476B;
    font-size: 17px;
    font-weight: 800;
    border-bottom: 2px solid #638DB8;
    padding-bottom: 10px;
}

.paper-heading {
    color: #638DB8;
    font-size: 10px;
    font-weight: 800;
    margin-top: 15px;
}

.paper-line {
    height: 5px;
    background: #C9D9E9;
    border-radius: 5px;
    margin-top: 8px;
}

.step-card {
    text-align: center;
    padding: 22px 15px;
    background: #F2F7FC;
    border-radius: 16px;
    min-height: 170px;
}

.step-number {
    background: #DCEAF7;
    color: #24476B;
    width: 38px;
    height: 38px;
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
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
    padding: 38px 20px;
    text-align: center;
}

.cta h2 {
    color: white;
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
    padding: 25px 0;
    text-align: center;
    color: #667085;
    font-size: 12px;
}

div.stButton > button {
    border-radius: 10px;
    min-height: 43px;
    font-weight: 700;
}

div.stButton > button[kind="primary"] {
    background: #638DB8;
    border-color: #638DB8;
    color: white;
}

div.stButton > button[kind="primary"]:hover {
    background: #24476B;
    border-color: #24476B;
    color: white;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# NAVIGATION BAR
# ==========================================

nav1, nav2, nav3, nav4 = st.columns([2.5, 1, 1, 1.2])

with nav1:
    st.markdown(
        '<div class="brand">BloomCV.</div>',
        unsafe_allow_html=True
    )

with nav2:
    if st.button("Home", use_container_width=True):
        go_home()
        st.rerun()

with nav3:
    if st.button("Features", use_container_width=True):
        st.session_state.page = "features"
        st.rerun()

with nav4:
    if st.button("Create CV", type="primary", use_container_width=True):
        go_builder()
        st.rerun()

st.divider()


# ==========================================
# HOME PAGE
# ==========================================

if st.session_state.page == "home":

    left, right = st.columns([1.1, 0.9], gap="large")

    with left:
        st.markdown("""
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
        """, unsafe_allow_html=True)

        st.write("")

        if st.button(
            "Create My CV →",
            type="primary",
            use_container_width=True
        ):
            go_builder()
            st.rerun()

        st.caption(
            "Simple. Professional. Ready for your next opportunity."
        )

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
                background:white;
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
                ">YOUR NAME</div>

                <div style="font-size:9px;color:#667085;margin-top:8px;">
                    email@example.com | Phone Number
                </div>

                <div style="font-size:12px;color:#638DB8;font-weight:800;margin-top:23px;">
                    PROFESSIONAL SUMMARY
                </div>
                <div style="height:5px;background:#DCEAF7;border-radius:5px;margin-top:8px;"></div>
                <div style="height:5px;background:#DCEAF7;border-radius:5px;margin-top:7px;width:85%;"></div>

                <div style="font-size:12px;color:#638DB8;font-weight:800;margin-top:20px;">
                    WORK EXPERIENCE
                </div>
                <div style="font-size:10px;color:#344054;margin-top:8px;">
                    Job Position | Company Name
                </div>
                <div style="height:5px;background:#DCEAF7;border-radius:5px;margin-top:8px;"></div>
                <div style="height:5px;background:#DCEAF7;border-radius:5px;margin-top:7px;width:90%;"></div>

                <div style="font-size:12px;color:#638DB8;font-weight:800;margin-top:20px;">
                    EDUCATION
                </div>
                <div style="height:5px;background:#DCEAF7;border-radius:5px;margin-top:8px;"></div>
            </div>

            <div style="text-align:center;color:#638DB8;font-size:12px;font-weight:700;margin-top:15px;">
                YOUR NEXT OPPORTUNITY STARTS HERE
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)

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
        ("🎨", "Professional Templates", "Choose from carefully designed professional CV layouts."),
        ("🔎", "ATS Checker", "Review your CV structure, content, and important keywords."),
        ("⬇️", "Easy Download", "Export your finished CV into convenient document formats.")
    ]

    cols = st.columns(4)

    for col, item in zip(cols, features):
        with col:
            st.markdown(f"""
            <div class="feature-card">
                <div class="feature-icon">{item[0]}</div>
                <h3>{item[1]}</h3>
                <p>{item[2]}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)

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

    cols = st.columns(3)

    for col, template in zip(cols, templates):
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
                <h4 style="color:#24476B;font-size:16px;margin:14px 0 5px;">
                    {template[0]}
                </h4>
                <p style="color:#667085;font-size:12px;">
                    {template[1]}
                </p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)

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

    cols = st.columns(3)

    for col, step in zip(cols, steps):
        with col:
            st.markdown(f"""
            <div class="step-card">
                <div class="step-number">{step[0]}</div>
                <h3>{step[1]}</h3>
                <p>{step[2]}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="cta">
        <h2>Ready for Your Next Opportunity?</h2>
        <p>
            Start building a CV that represents your skills,
            experience, and potential.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    if st.button(
        "Start Building Your CV →",
        type="primary",
        use_container_width=True
    ):
        go_builder()
        st.rerun()

    st.markdown("""
    <div class="footer">
        <div style="font-size:20px;font-weight:800;color:#24476B;">
            BloomCV.
        </div>
        <p>Build your future, one CV at a time.</p>
        <p>© 2026 BloomCV. Made to support your next career journey.</p>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# FEATURES PAGE
# ==========================================

elif st.session_state.page == "features":

    st.title("BloomCV Features")
    st.caption("Everything you need to build a professional CV.")

    st.info(
        "Our platform is being developed to provide "
        "CV building, ATS checking, template selection, "
        "and document exporting."
    )

    if st.button("← Back to Home"):
        go_home()
        st.rerun()


# ==========================================
# CV BUILDER PAGE
# ==========================================

elif st.session_state.page == "builder":

    st.title("Create Your CV")
    st.caption("Your professional journey starts here.")

    if st.button("← Back to Home"):
        go_home()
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
        height=120
    )

    st.subheader("Education")

    education = st.text_area(
        "Education history",
        placeholder="University, major, graduation year, GPA..."
    )

    st.subheader("Work Experience")

    experience = st.text_area(
        "Work experience",
        placeholder="Position, company, employment period, responsibilities..."
    )

    st.subheader("Skills")

    skills = st.text_area(
        "Your skills",
        placeholder="Communication, Microsoft Excel, Python..."
    )

    st.divider()

    st.subheader("Your Information Preview")

    if name or email or phone:
        st.markdown(f"### {name if name else 'Your Name'}")
        st.write(email)
        st.write(phone)
        st.write(location)
        st.write(linkedin)

        st.markdown("**Professional Summary**")
        st.write(summary if summary else "Not filled yet.")

        st.markdown("**Education**")
        st.write(education if education else "Not filled yet.")

        st.markdown("**Work Experience**")
        st.write(experience if experience else "Not filled yet.")

        st.markdown("**Skills**")
        st.write(skills if skills else "Not filled yet.")
    else:
        st.caption("Fill in your information to see a preview here.")

    st.warning(
        "This is the initial CV Builder form. "
        "PDF and Word export will be added in the next development stage."
    )
