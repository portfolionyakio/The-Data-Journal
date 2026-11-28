import streamlit as st
import requests
import json
import base64
import html
import hmac
from urllib.parse import urlparse

# ============================================================
# PAGE CONFIGURATION
# ============================================================
st.set_page_config(
    page_title="The Nyakio Lab",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ============================================================
# GITHUB SETTINGS
# Add these values in Streamlit Cloud > App settings > Secrets.
# Never put your GitHub token directly in this file.
# ============================================================
def get_secret(key, default=""):
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default


GITHUB_OWNER = get_secret("GITHUB_OWNER", "portfolionyakio")
GITHUB_REPO = get_secret("GITHUB_REPO", "the-data-journal")
GITHUB_BRANCH = get_secret("GITHUB_BRANCH", "main")
GITHUB_TOKEN = get_secret("GITHUB_TOKEN", "")
ADMIN_PASSWORD = str(get_secret("ADMIN_PASSWORD", ""))

DATA_FILES = {
    "projects": "projects.json",
    "skills": "skills.json",
    "certifications": "certifications.json",
}

# ============================================================
# DEFAULT PORTFOLIO CONTENT
# These are used until the JSON files are created in your repo.
# ============================================================
DEFAULT_DATA = {
    "projects": [
        {
            "title": "Swahili & Sheng Review Analyzer",
            "category": "Natural Language Processing",
            "description": (
                "An NLP project exploring sentiment and customer feedback "
                "in Kenyan e-commerce reviews written in English, Swahili and Sheng."
            ),
            "tools": "Python · NLP · Sentiment Analysis",
            "status": "Completed",
            "github": "https://github.com/portfolionyakio/swahili-sheng-review-analyzer",
            "app": "",
            "report": "",
        },
        {
            "title": "Kenya E-commerce Analytics",
            "category": "Data Engineering & Analytics",
            "description": (
                "An analytics project exploring consumer behaviour, regional "
                "revenue trends and payment patterns in the Kenyan retail market."
            ),
            "tools": "Python · Data Analytics · Data Engineering",
            "status": "Completed",
            "github": "https://github.com/portfolionyakio/Kenya-e-commerce-analytics-",
            "app": "",
            "report": "",
        },
        {
            "title": "M-Pesa Expense Analyzer",
            "category": "Financial Data Analytics",
            "description": (
                "An application that extracts transaction information from "
                "M-Pesa messages and organises spending into useful expense categories."
            ),
            "tools": "Python · Transaction Extraction · Data Analysis",
            "status": "Completed",
            "github": "https://github.com/portfolionyakio/mpesa-expense-analyzer",
            "app": "",
            "report": "",
        },
        {
            "title": "Main Character App",
            "category": "Other Builds",
            "description": (
                "A personal lifestyle dashboard for mood tracking, journaling, "
                "goals, outfit planning, photo memories and daily inspiration."
            ),
            "tools": "Python · Streamlit",
            "status": "Completed",
            "github": "https://github.com/portfolionyakio/main-character-app",
            "app": "",
            "report": "",
        },
    ],
    "skills": [
        "Python",
        "SQL",
        "Microsoft Power BI",
        "Data Analysis",
        "Statistics",
        "Data Visualisation",
        "Machine Learning",
        "Artificial Intelligence",
    ],
    "certifications": [
        {"name": "ALX Data Analytics", "provider": "ALX", "status": "Completed"},
        {
            "name": "Practical SQL for Data Analysis",
            "provider": "Udemy",
            "status": "Coursework",
        },
        {
            "name": "Microsoft Power BI / PL-300 Preparation",
            "provider": "Udemy",
            "status": "In Progress",
        },
    ],
}


# ============================================================
# GITHUB DATA FUNCTIONS
# ============================================================
def github_headers():
    return {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def github_file_url(filename):
    return (
        f"https://api.github.com/repos/"
        f"{GITHUB_OWNER}/{GITHUB_REPO}/contents/{filename}"
    )


def load_data(section):
    filename = DATA_FILES[section]

    if not GITHUB_TOKEN:
        return DEFAULT_DATA[section].copy()

    try:
        response = requests.get(
            github_file_url(filename),
            headers=github_headers(),
            params={"ref": GITHUB_BRANCH},
            timeout=15,
        )

        if response.status_code == 404:
            return DEFAULT_DATA[section].copy()

        response.raise_for_status()
        file_info = response.json()
        encoded = file_info.get("content", "")
        decoded = base64.b64decode(encoded).decode("utf-8")
        data = json.loads(decoded)

        if isinstance(data, list):
            return data

        st.warning(f"{filename} does not contain a JSON list. Using default content.")
        return DEFAULT_DATA[section].copy()

    except Exception as error:
        st.warning(f"Could not load {filename}. Using default content. Details: {error}")
        return DEFAULT_DATA[section].copy()


def save_data(section, data):
    if not GITHUB_TOKEN:
        st.error(
            "GitHub token is missing. Add GITHUB_TOKEN to your Streamlit secrets."
        )
        return False

    filename = DATA_FILES[section]
    url = github_file_url(filename)

    try:
        current = requests.get(
            url,
            headers=github_headers(),
            params={"ref": GITHUB_BRANCH},
            timeout=15,
        )

        sha = None
        if current.status_code == 200:
            sha = current.json().get("sha")
        elif current.status_code != 404:
            current.raise_for_status()

        raw_json = json.dumps(data, indent=4, ensure_ascii=False)
        encoded = base64.b64encode(raw_json.encode("utf-8")).decode("utf-8")

        payload = {
            "message": f"Update {filename} from The Nyakio Lab",
            "content": encoded,
            "branch": GITHUB_BRANCH,
        }
        if sha:
            payload["sha"] = sha

        result = requests.put(
            url,
            headers=github_headers(),
            json=payload,
            timeout=20,
        )
        result.raise_for_status()
        return True

    except requests.HTTPError as error:
        details = ""
        try:
            details = error.response.json().get("message", "")
        except Exception:
            pass
        st.error(f"GitHub could not save {filename}. {details or error}")
        return False
    except Exception as error:
        st.error(f"Could not save changes to {filename}: {error}")
        return False


projects = load_data("projects")
skills = load_data("skills")
certifications = load_data("certifications")

if not isinstance(projects, list):
    projects = []
if not isinstance(skills, list):
    skills = []
if not isinstance(certifications, list):
    certifications = []


# ============================================================
# HELPERS
# ============================================================
def valid_url(value):
    if not value:
        return False
    try:
        parsed = urlparse(str(value).strip())
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False


def safe_text(value):
    return html.escape(str(value or ""))


def section_heading(title, subtitle=""):
    st.markdown(f'<div class="section-title">{safe_text(title)}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(
            f'<div class="section-subtitle">{safe_text(subtitle)}</div>',
            unsafe_allow_html=True,
        )


def render_project(project):
    title = safe_text(project.get("title", "Untitled project"))
    category = safe_text(project.get("category", "Project"))
    description = safe_text(project.get("description", ""))
    tools = safe_text(project.get("tools", ""))
    status = safe_text(project.get("status", "In Progress"))
    github = str(project.get("github", "")).strip()
    app_url = str(project.get("app", "")).strip()
    report = str(project.get("report", "")).strip()

    with st.container(border=True):
        st.markdown(
            f'<div class="project-category">{category.upper()}</div>',
            unsafe_allow_html=True,
        )
        st.markdown(f'<div class="project-title">{title}</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="project-description">{description}</div>',
            unsafe_allow_html=True,
        )
        if tools:
            st.markdown(
                f'<div class="project-tools">{tools}</div>',
                unsafe_allow_html=True,
            )
        st.markdown(
            f'<div class="project-status">STATUS&nbsp; · &nbsp;{status.upper()}</div>',
            unsafe_allow_html=True,
        )

        link_columns = st.columns(2)
        if valid_url(app_url):
            with link_columns[0]:
                st.link_button("↗  Launch App", app_url, use_container_width=True)
        if valid_url(github):
            with link_columns[1]:
                st.link_button("⌘  View GitHub", github, use_container_width=True)
        if valid_url(report):
            st.link_button("Read Project Report ↗", report, use_container_width=True)


# ============================================================
# VISUAL DESIGN
# All text colours are explicitly set for readable contrast.
# ============================================================
st.markdown(
    """
    <style>
    :root {
        color-scheme: light;
    }

    .stApp {
        background: #F3F7FC;
        color: #20364D;
        font-family: "Segoe UI", Arial, sans-serif;
    }

    [data-testid="stAppViewContainer"] {
        background: #F3F7FC;
    }

    .block-container {
        max-width: 1180px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    #MainMenu, footer {
        visibility: hidden;
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    /* Global readable text */
    html, body, [class*="css"], p, li, label, span, div {
        color: inherit;
    }

    .stMarkdown, .stMarkdown p, .stMarkdown li,
    [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {
        color: #40566D;
    }

    h1, h2, h3, h4, h5, h6 {
        color: #173B60 !important;
        font-weight: 750 !important;
    }

    label, [data-testid="stWidgetLabel"] p {
        color: #263F58 !important;
        font-weight: 600 !important;
    }

    .brand-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 18px;
        padding: 12px 2px 24px 2px;
        border-bottom: 1px solid #DCE7F2;
    }

    .brand {
        color: #12385F !important;
        font-size: 24px;
        font-weight: 850;
        letter-spacing: 1.2px;
        line-height: 1.2;
    }

    .brand-subtitle {
        color: #647F99 !important;
        font-size: 10px;
        letter-spacing: 3px;
        margin-top: 6px;
        font-weight: 700;
    }

    .portfolio-label {
        color: #54718D !important;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 2px;
        text-align: right;
    }

    .hero {
        background: linear-gradient(120deg, #102F52 0%, #174B79 65%, #367DB4 100%);
        border-radius: 25px;
        padding: 58px 52px;
        color: #FFFFFF !important;
        margin-top: 30px;
        margin-bottom: 32px;
        position: relative;
        overflow: hidden;
        box-shadow: 0 18px 42px rgba(20, 60, 100, .14);
    }

    .hero:after {
        content: "";
        position: absolute;
        width: 270px;
        height: 270px;
        border: 38px solid rgba(255,255,255,.09);
        border-radius: 50%;
        right: -100px;
        top: -105px;
    }

    .hero-label {
        color: #C5E1F8 !important;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 3px;
        margin-bottom: 20px;
    }

    .hero h1 {
        color: #FFFFFF !important;
        font-size: clamp(34px, 5vw, 52px) !important;
        line-height: 1.12 !important;
        font-weight: 850 !important;
        margin: 0 0 18px 0;
    }

    .hero p {
        color: #EAF3FB !important;
        font-size: 16px;
        line-height: 1.85;
        max-width: 700px;
        margin: 0;
    }

    .section-title {
        color: #173B60 !important;
        font-size: 29px;
        font-weight: 850;
        margin-top: 24px;
        margin-bottom: 6px;
    }

    .section-subtitle {
        color: #71869B !important;
        font-size: 14px;
        line-height: 1.7;
        margin-bottom: 22px;
    }

    .project-category {
        color: #3677A9 !important;
        font-size: 10px;
        font-weight: 850;
        letter-spacing: 2px;
        margin-bottom: 12px;
    }

    .project-title {
        color: #173B60 !important;
        font-size: 21px;
        font-weight: 800;
        line-height: 1.35;
        margin-bottom: 10px;
    }

    .project-description {
        color: #4A6076 !important;
        font-size: 14px;
        line-height: 1.75;
        min-height: 72px;
    }

    .project-tools {
        background: #EDF5FC;
        border: 1px solid #DCEAF6;
        border-radius: 10px;
        color: #285B87 !important;
        padding: 10px 12px;
        font-size: 12px;
        font-weight: 650;
        margin-top: 14px;
    }

    .project-status {
        color: #71869B !important;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 1.2px;
        margin-top: 15px;
        margin-bottom: 14px;
    }

    .skill-tag {
        display: inline-block;
        background: #E7F1FB;
        color: #225781 !important;
        border: 1px solid #D5E5F4;
        border-radius: 10px;
        padding: 10px 15px;
        margin: 5px 6px 5px 0;
        font-size: 13px;
        font-weight: 700;
    }

    .footer {
        text-align: center;
        border-top: 1px solid #DCE7F2;
        color: #71869B !important;
        padding-top: 24px;
        margin-top: 55px;
        font-size: 10px;
        font-weight: 750;
        letter-spacing: 2px;
    }

    /* Cards and containers */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #FFFFFF;
        border: 1px solid #DFE8F1;
        border-radius: 17px;
        box-shadow: 0 6px 20px rgba(30,67,105,.045);
        padding: 4px;
    }

    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #DFE8F1;
        border-radius: 15px;
        padding: 16px;
    }

    [data-testid="stMetricLabel"] p {
        color: #71869B !important;
        font-weight: 650 !important;
    }

    [data-testid="stMetricValue"] {
        color: #174B7C !important;
        font-weight: 850 !important;
    }

    /* Navigation */
    div[role="radiogroup"] {
        gap: 8px;
        flex-wrap: wrap;
    }

    div[role="radiogroup"] label {
        background: #FFFFFF;
        border: 1px solid #DCE7F2;
        border-radius: 11px;
        padding: 9px 15px;
        color: #254968 !important;
    }

    div[role="radiogroup"] label p {
        color: #254968 !important;
        font-weight: 650 !important;
    }

    /* Buttons */
    .stButton button, .stLinkButton a, button[kind="primary"] {
        border-radius: 10px !important;
        font-weight: 700 !important;
        min-height: 42px;
    }

    .stButton button[kind="primary"],
    .stLinkButton a {
        background: #174B7C !important;
        border: 1px solid #174B7C !important;
        color: #FFFFFF !important;
    }

    .stButton button[kind="primary"]:hover,
    .stLinkButton a:hover {
        background: #286DA6 !important;
        border-color: #286DA6 !important;
        color: #FFFFFF !important;
    }

    .stButton button[kind="secondary"] {
        background: #FFFFFF !important;
        border: 1px solid #CBD9E7 !important;
        color: #234766 !important;
    }

    .stButton button[kind="secondary"]:hover {
        background: #EDF5FC !important;
        color: #173B60 !important;
        border-color: #9DBAD4 !important;
    }

    /* Inputs: white field, dark typed text and placeholder */
    .stTextInput input, .stTextArea textarea,
    .stNumberInput input {
        background: #FFFFFF !important;
        color: #20364D !important;
        -webkit-text-fill-color: #20364D !important;
        border: 1px solid #C9D8E7 !important;
        border-radius: 9px !important;
    }

    .stTextInput input::placeholder,
    .stTextArea textarea::placeholder {
        color: #8295A8 !important;
        -webkit-text-fill-color: #8295A8 !important;
        opacity: 1 !important;
    }

    [data-baseweb="select"] > div {
        background: #FFFFFF !important;
        color: #20364D !important;
        border-color: #C9D8E7 !important;
    }

    [data-baseweb="select"] input {
        color: #20364D !important;
    }

    [data-baseweb="tab-list"] button p {
        color: #31516E !important;
        font-weight: 700 !important;
    }

    [data-testid="stAlert"] p {
        color: #263F58 !important;
    }

    a {
        color: #1B6399;
    }

    @media (max-width: 700px) {
        .hero {
            padding: 38px 25px;
        }
        .hero p {
            font-size: 14px;
        }
        .brand-row {
            align-items: flex-start;
            flex-direction: column;
        }
        .portfolio-label {
            text-align: left;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# BRAND HEADER
# ============================================================
st.markdown(
    """
    <div class="brand-row">
        <div>
            <div class="brand">◇ THE NYAKIO LAB</div>
            <div class="brand-subtitle">DATA · TECHNOLOGY · INTELLIGENCE</div>
        </div>
        <div class="portfolio-label">PERSONAL PORTFOLIO</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# NAVIGATION
# ============================================================
pages = ["Home", "Projects", "Skills", "Education", "About Me", "Contact", "Admin"]
page = st.radio(
    "Navigation",
    pages,
    horizontal=True,
    label_visibility="collapsed",
)

# ============================================================
# HOME
# ============================================================
if page == "Home":
    st.markdown(
        """
        <div class="hero">
            <div class="hero-label">MATHEMATICS · DATA · ARTIFICIAL INTELLIGENCE</div>
            <h1>Turning Data Into<br>Meaningful Insights.</h1>
            <p>
                Hello, I'm Nyakio Kariuki. I explore the intersection of mathematics,
                technology and data to solve problems, discover patterns and create
                meaningful solutions.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    section_heading(
        "The Work Behind the Numbers",
        "A growing journey through data, technology and innovation.",
    )

    metric1, metric2, metric3 = st.columns(3)
    metric1.metric("Projects", len(projects))
    metric2.metric("Technical Skills", len(skills))
    metric3.metric("Credentials", len(certifications))

    left, right = st.columns([1.2, 0.8])
    with left:
        with st.container(border=True):
            st.markdown("### My Approach")
            st.write(
                "I combine mathematical thinking, programming and analytical "
                "reasoning to understand complex problems and communicate useful insights."
            )
            st.write(
                "My interests include data analytics, statistical modelling, "
                "machine learning and artificial intelligence."
            )

    with right:
        with st.container(border=True):
            st.markdown("### Areas of Interest")
            st.write("◈  Data Analytics")
            st.write("◈  Artificial Intelligence")
            st.write("◈  Machine Learning")
            st.write("◈  Statistical Analysis")
            st.write("◈  Data Visualisation")

    section_heading("Featured Projects", "A first look at selected work.")
    featured = [p for p in projects if p.get("category") != "Other Builds"][:2]
    if featured:
        cols = st.columns(2)
        for col, project in zip(cols, featured):
            with col:
                render_project(project)
    else:
        st.info("Projects will appear here as they are added.")

    st.markdown(
        '<div class="footer">THE NYAKIO LAB · BUILT WITH CURIOSITY AND PURPOSE</div>',
        unsafe_allow_html=True,
    )

# ============================================================
# PROJECTS
# ============================================================
elif page == "Projects":
    section_heading(
        "The Work Collection",
        "Explore my applications, analytical work and technical experiments.",
    )

    data_projects = [p for p in projects if p.get("category") != "Other Builds"]
    other_projects = [p for p in projects if p.get("category") == "Other Builds"]

    st.markdown("### 01 — Data & Artificial Intelligence")
    st.caption("Projects focused on data, analytics, NLP and intelligent solutions.")

    if data_projects:
        for start in range(0, len(data_projects), 2):
            cols = st.columns(2)
            for col, project in zip(cols, data_projects[start:start + 2]):
                with col:
                    render_project(project)
    else:
        st.info("Data projects will appear here.")

    st.divider()
    st.markdown("### 02 — Other Builds")
    st.caption("Creative applications and software experiments.")

    if other_projects:
        for start in range(0, len(other_projects), 2):
            cols = st.columns(2)
            for col, project in zip(cols, other_projects[start:start + 2]):
                with col:
                    render_project(project)
    else:
        st.info("Other projects will appear here.")

    st.markdown(
        '<div class="footer">MORE IDEAS · MORE EXPERIMENTS · ALWAYS LEARNING</div>',
        unsafe_allow_html=True,
    )

# ============================================================
# SKILLS
# ============================================================
elif page == "Skills":
    section_heading(
        "Technical Toolkit",
        "The tools and capabilities I am developing.",
    )

    if skills:
        tags = []
        for skill in skills:
            name = skill.get("name", "") if isinstance(skill, dict) else str(skill)
            if name.strip():
                tags.append(
                    f'<span class="skill-tag">{safe_text(name)}</span>'
                )
        st.markdown("".join(tags), unsafe_allow_html=True)
    else:
        st.info("Skills will appear here.")

# ============================================================
# EDUCATION
# ============================================================
elif page == "Education":
    section_heading(
        "Education & Learning",
        "Academic foundations and continued professional development.",
    )

    with st.container(border=True):
        st.markdown("### Mathematics & Computer Science")
        st.caption("Kenya Methodist University")
        st.write(
            "Academic foundation in mathematics, computing, analytical reasoning "
            "and problem-solving."
        )

    st.markdown("### Professional Development")
    if certifications:
        for cert in certifications:
            if isinstance(cert, dict):
                name = cert.get("name", "Untitled")
                provider = cert.get("provider", "")
                status = cert.get("status", "")
            else:
                name, provider, status = str(cert), "", ""

            with st.container(border=True):
                st.markdown(f"#### {safe_text(name)}")
                if provider:
                    st.caption(provider)
                if status:
                    st.write(f"Status · {status}")
    else:
        st.info("Credentials will appear here.")

# ============================================================
# ABOUT
# ============================================================
elif page == "About Me":
    section_heading("A Little About Me", "The person behind the projects.")

    with st.container(border=True):
        st.markdown("### Hello, I'm Nyakio.")
        st.write(
            "I have an academic background in Mathematics and Computer Science, "
            "with a growing focus on data science, analytics and artificial intelligence."
        )
        st.write(
            "I enjoy using analytical thinking and technology to understand complex "
            "problems, uncover patterns and communicate insights."
        )
        st.write(
            "I continue to develop my skills through professional learning, practical "
            "projects and exploration of emerging technologies."
        )
        st.write(
            "My long-term goal is to contribute to meaningful data-driven solutions "
            "and grow within the data and AI field."
        )

# ============================================================
# CONTACT
# ============================================================
elif page == "Contact":
    section_heading(
        "Let's Connect",
        "Open to conversations, collaboration and opportunities.",
    )

    with st.container(border=True):
        st.markdown("### Nyakio Kariuki")
        st.write("✉️  nyakiookariuki@gmail.com")
        st.markdown("[GitHub — Nyakio](https://github.com/nyakiookariuki)")
        st.markdown("[GitHub — Portfolio](https://github.com/portfolionyakio)")
        st.markdown("[Send me an email](mailto:nyakiookariuki@gmail.com)")

# ============================================================
# ADMIN DASHBOARD
# ============================================================
elif page == "Admin":
    section_heading(
        "Admin Studio",
        "Manage projects, application links, skills and credentials.",
    )

    if "admin_authenticated" not in st.session_state:
        st.session_state.admin_authenticated = False

    if not st.session_state.admin_authenticated:
        if not ADMIN_PASSWORD:
            st.error(
                "Admin password is not configured. Add ADMIN_PASSWORD "
                "to your Streamlit secrets."
            )
        else:
            password = st.text_input("Admin password", type="password")
            if st.button("Login", type="primary", use_container_width=True):
                if hmac.compare_digest(password, ADMIN_PASSWORD):
                    st.session_state.admin_authenticated = True
                    st.rerun()
                else:
                    st.error("Incorrect password.")

    else:
        if st.button("Logout"):
            st.session_state.admin_authenticated = False
            st.rerun()

        tab_projects, tab_skills, tab_certs = st.tabs(
            ["Projects", "Skills", "Certifications"]
        )

        # ----------------------------------------------------
        # PROJECT MANAGEMENT
        # ----------------------------------------------------
        with tab_projects:
            st.markdown("### Add a new project")
            categories = [
                "Data Analytics",
                "Financial Data Analytics",
                "Natural Language Processing",
                "Machine Learning",
                "Data Engineering & Analytics",
                "Other Builds",
            ]
            statuses = ["Completed", "In Progress", "Planned"]

            with st.form("add_project_form", clear_on_submit=True):
                new_title = st.text_input("Project title")
                new_category = st.selectbox("Category", categories)
                new_description = st.text_area("Project description")
                new_tools = st.text_input("Tools and technologies")
                new_status = st.selectbox("Status", statuses)
                new_app = st.text_input(
                    "Streamlit app URL",
                    placeholder="https://your-app.streamlit.app",
                )
                new_github = st.text_input(
                    "GitHub repository URL",
                    placeholder="https://github.com/username/repository",
                )
                new_report = st.text_input(
                    "Project report URL (optional)",
                    placeholder="https://...",
                )
                add_project = st.form_submit_button(
                    "Add project", use_container_width=True
                )

            if add_project:
                if not new_title.strip():
                    st.warning("Enter a project title.")
                else:
                    projects.append(
                        {
                            "title": new_title.strip(),
                            "category": new_category,
                            "description": new_description.strip(),
                            "tools": new_tools.strip(),
                            "status": new_status,
                            "app": new_app.strip(),
                            "github": new_github.strip(),
                            "report": new_report.strip(),
                        }
                    )
                    if save_data("projects", projects):
                        st.success("Project added successfully.")
                        st.rerun()

            st.divider()
            st.markdown("### Edit or delete an existing project")

            if projects:
                selected_project = st.selectbox(
                    "Select project",
                    range(len(projects)),
                    format_func=lambda i: projects[i].get("title", "Untitled"),
                    key="edit_project_select",
                )
                current = projects[selected_project]
                current_category = current.get("category", categories[0])
                current_status = current.get("status", "In Progress")

                with st.form("edit_project_form"):
                    edit_title = st.text_input(
                        "Title", value=current.get("title", "")
                    )
                    edit_category = st.selectbox(
                        "Category",
                        categories,
                        index=categories.index(current_category)
                        if current_category in categories else 0,
                    )
                    edit_description = st.text_area(
                        "Description", value=current.get("description", "")
                    )
                    edit_tools = st.text_input(
                        "Tools", value=current.get("tools", "")
                    )
                    edit_status = st.selectbox(
                        "Status",
                        statuses,
                        index=statuses.index(current_status)
                        if current_status in statuses else 1,
                    )
                    edit_app = st.text_input(
                        "Streamlit app URL", value=current.get("app", "")
                    )
                    edit_github = st.text_input(
                        "GitHub repository URL", value=current.get("github", "")
                    )
                    edit_report = st.text_input(
                        "Project report URL", value=current.get("report", "")
                    )
                    update_project = st.form_submit_button(
                        "Save project changes", use_container_width=True
                    )

                if update_project:
                    if not edit_title.strip():
                        st.warning("Project title cannot be empty.")
                    else:
                        projects[selected_project] = {
                            "title": edit_title.strip(),
                            "category": edit_category,
                            "description": edit_description.strip(),
                            "tools": edit_tools.strip(),
                            "status": edit_status,
                            "app": edit_app.strip(),
                            "github": edit_github.strip(),
                            "report": edit_report.strip(),
                        }
                        if save_data("projects", projects):
                            st.success("Project updated.")
                            st.rerun()

                if st.button("Delete selected project", key="delete_project"):
                    projects.pop(selected_project)
                    if save_data("projects", projects):
                        st.success("Project deleted.")
                        st.rerun()
            else:
                st.info("No projects have been added.")

        # ----------------------------------------------------
        # SKILLS MANAGEMENT
        # ----------------------------------------------------
        with tab_skills:
            st.markdown("### Add a skill")
            with st.form("add_skill_form", clear_on_submit=True):
                new_skill = st.text_input("Skill name")
                add_skill = st.form_submit_button(
                    "Add skill", use_container_width=True
                )

            if add_skill:
                if not new_skill.strip():
                    st.warning("Enter a skill name.")
                elif any(
                    (s.get("name", "") if isinstance(s, dict) else str(s)).lower()
                    == new_skill.strip().lower()
                    for s in skills
                ):
                    st.warning("That skill is already on your list.")
                else:
                    skills.append(new_skill.strip())
                    if save_data("skills", skills):
                        st.success("Skill added.")
                        st.rerun()

            st.divider()
            st.markdown("### Edit or delete a skill")

            if skills:
                skill_names = [
                    s.get("name", "") if isinstance(s, dict) else str(s)
                    for s in skills
                ]
                selected_skill = st.selectbox(
                    "Choose a skill",
                    range(len(skills)),
                    format_func=lambda i: skill_names[i],
                    key="edit_skill_select",
                )
                with st.form("edit_skill_form"):
                    edit_skill = st.text_input(
                        "Skill name", value=skill_names[selected_skill]
                    )
                    update_skill = st.form_submit_button("Save skill")

                if update_skill:
                    if edit_skill.strip():
                        skills[selected_skill] = edit_skill.strip()
                        if save_data("skills", skills):
                            st.success("Skill updated.")
                            st.rerun()
                    else:
                        st.warning("Skill name cannot be empty.")

                if st.button("Delete selected skill", key="delete_skill"):
                    skills.pop(selected_skill)
                    if save_data("skills", skills):
                        st.success("Skill deleted.")
                        st.rerun()
            else:
                st.info("No skills available.")

        # ----------------------------------------------------
        # CERTIFICATION MANAGEMENT
        # ----------------------------------------------------
        with tab_certs:
            st.markdown("### Add a credential")
            cert_statuses = ["Completed", "In Progress", "Coursework"]

            with st.form("add_cert_form", clear_on_submit=True):
                cert_name = st.text_input("Credential name")
                cert_provider = st.text_input("Provider")
                cert_status = st.selectbox("Status", cert_statuses)
                add_cert = st.form_submit_button(
                    "Add credential", use_container_width=True
                )

            if add_cert:
                if cert_name.strip():
                    certifications.append(
                        {
                            "name": cert_name.strip(),
                            "provider": cert_provider.strip(),
                            "status": cert_status,
                        }
                    )
                    if save_data("certifications", certifications):
                        st.success("Credential added.")
                        st.rerun()
                else:
                    st.warning("Enter a credential name.")

            st.divider()
            st.markdown("### Edit or delete a credential")

            if certifications:
                cert_names = [
                    c.get("name", "Untitled") if isinstance(c, dict) else str(c)
                    for c in certifications
                ]
                selected_cert = st.selectbox(
                    "Choose a credential",
                    range(len(certifications)),
                    format_func=lambda i: cert_names[i],
                    key="edit_cert_select",
                )
                current_cert = certifications[selected_cert]
                if not isinstance(current_cert, dict):
                    current_cert = {
                        "name": str(current_cert),
                        "provider": "",
                        "status": "Completed",
                    }

                current_cert_status = current_cert.get("status", "Completed")
                with st.form("edit_cert_form"):
                    edit_cert_name = st.text_input(
                        "Credential name", value=current_cert.get("name", "")
                    )
                    edit_cert_provider = st.text_input(
                        "Provider", value=current_cert.get("provider", "")
                    )
                    edit_cert_status = st.selectbox(
                        "Status",
                        cert_statuses,
                        index=cert_statuses.index(current_cert_status)
                        if current_cert_status in cert_statuses else 0,
                    )
                    update_cert = st.form_submit_button("Save credential")

                if update_cert:
                    if edit_cert_name.strip():
                        certifications[selected_cert] = {
                            "name": edit_cert_name.strip(),
                            "provider": edit_cert_provider.strip(),
                            "status": edit_cert_status,
                        }
                        if save_data("certifications", certifications):
                            st.success("Credential updated.")
                            st.rerun()
                    else:
                        st.warning("Credential name cannot be empty.")

                if st.button("Delete selected credential", key="delete_cert"):
                    certifications.pop(selected_cert)
                    if save_data("certifications", certifications):
                        st.success("Credential deleted.")
                        st.rerun()
            else:
                st.info("No credentials available.")

# ============================================================
# FOOTER
# ============================================================
if page not in ("Home", "Projects"):
    st.markdown(
        '<div class="footer">THE NYAKIO LAB · BUILT WITH CURIOSITY AND PURPOSE</div>',
        unsafe_allow_html=True,
    )
