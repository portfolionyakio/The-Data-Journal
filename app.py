import base64
import html
import hmac
import json
import textwrap
import requests
import streamlit as st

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
# GITHUB CONFIGURATION & SECRETS
# ============================================================
def get_secret(key, default=""):
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default

GITHUB_OWNER = get_secret("GITHUB_OWNER", "portfolionyakio")
GITHUB_REPO = get_secret("GITHUB_REPO", "the-data-journal")
GITHUB_BRANCH = get_secret("GITHUB_BRANCH", "main")
GITHUB_TOKEN = get_secret("GITHUB_TOKEN")
ADMIN_PASSWORD = get_secret("ADMIN_PASSWORD", "admin123")

# ============================================================
# STYLES (NAVY / BLUE / WHITE THEME)
# ============================================================
st.markdown(
    """
<style>
    /* Main layout & background */
    .stApp {
        background-color: #0d1b2a;
        color: #e0e1dd;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Headers & Text */
    h1, h2, h3, h4, h5, h6 {
        color: #ffffff !important;
        font-weight: 600;
    }
    
    .brand {
        font-size: 1.5rem;
        font-weight: 700;
        letter-spacing: 1.5px;
        color: #4cc9f0;
    }
    .brand-subtitle {
        font-size: 0.75rem;
        letter-spacing: 2px;
        color: #a5a5a5;
    }
    
    /* Hero Section */
    .hero {
        padding: 2.5rem 0 1.5rem 0;
        border-bottom: 1px solid #1b263b;
        margin-bottom: 2rem;
    }
    .hero-label {
        font-size: 0.85rem;
        letter-spacing: 2px;
        color: #4cc9f0;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    .hero h1 {
        font-size: 2.8rem;
        line-height: 1.2;
        margin-bottom: 1rem;
    }
    .hero p {
        font-size: 1.1rem;
        color: #e0e1dd;
        max-width: 700px;
        line-height: 1.6;
    }
    
    /* Project Cards */
    .project-card {
        background-color: #1b263b;
        border: 1px solid #415a77;
        border-radius: 8px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .project-category {
        font-size: 0.75rem;
        letter-spacing: 1.5px;
        color: #4cc9f0;
        text-transform: uppercase;
        font-weight: 600;
        margin-bottom: 0.4rem;
    }
    .project-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: #ffffff;
        margin-bottom: 0.5rem;
    }
    .project-desc {
        font-size: 0.95rem;
        color: #e0e1dd;
        margin-bottom: 1rem;
        line-height: 1.5;
    }
    .project-tech {
        font-size: 0.8rem;
        color: #778da9;
        margin-bottom: 1rem;
    }
    
    /* Buttons */
    .stButton>button {
        background-color: #415a77;
        color: #ffffff;
        border: none;
        border-radius: 4px;
        padding: 0.4rem 1rem;
        font-weight: 500;
        transition: all 0.2s ease;
    }
    .stButton>button:hover {
        background-color: #4cc9f0;
        color: #0d1b2a;
    }
    
    /* Custom link buttons */
    .btn-link {
        display: inline-block;
        background-color: #4cc9f0;
        color: #0d1b2a !important;
        padding: 0.4rem 0.8rem;
        border-radius: 4px;
        text-decoration: none;
        font-weight: 600;
        font-size: 0.85rem;
        margin-right: 0.5rem;
    }
    .btn-link-outline {
        display: inline-block;
        background-color: transparent;
        color: #ffffff !important;
        border: 1px solid #415a77;
        padding: 0.4rem 0.8rem;
        border-radius: 4px;
        text-decoration: none;
        font-weight: 500;
        font-size: 0.85rem;
    }
</style>
""",
    unsafe_allow_html=True,
)

# ============================================================
# INITIAL DATA STRUCTURES
# ============================================================
DEFAULT_PROJECTS = [
    {
        "id": "nlp-review-analyzer",
        "category": "NATURAL LANGUAGE PROCESSING",
        "title": "Swahili & Sheng Review Analyzer",
        "description": "Analyse multilingual Kenyan customer reviews and explore sentiment patterns using NLP.",
        "tech": "Python · NLP · Sentiment Analysis · Streamlit",
        "github_url": "https://github.com/portfolionyakio/swahili-sheng-analyzer",
        "app_url": "",
        "featured": True,
        "type": "data",
    },
    {
        "id": "mpesa-dashboard",
        "category": "DATA ANALYTICS & VISUALIZATION",
        "title": "M-Pesa Transaction Analytics Dashboard",
        "description": "Interactive analytics dashboard for spending patterns and transaction behaviors.",
        "tech": "Python · Power BI · Pandas · SQL",
        "github_url": "https://github.com/portfolionyakio/mpesa-dashboard",
        "app_url": "",
        "featured": True,
        "type": "data",
    },
    {
        "id": "cybersecurity-qa",
        "category": "EXPLORATORY QA & SECURITY",
        "title": "Cybersecurity & Vulnerability Assessment",
        "description": "Exploratory testing suite and security assessment report for web platforms.",
        "tech": "QA Testing · Security Analysis · Python",
        "github_url": "https://github.com/portfolionyakio/cybersecurity-qa",
        "app_url": "",
        "featured": True,
        "type": "data",
    },
    {
        "id": "main-character-app",
        "category": "CREATIVE APPLICATION",
        "title": "Main Character Energy Generator",
        "description": "Fun interactive web app exploring personality archetypes and personalized insights.",
        "tech": "Python · Streamlit · Creative Tech",
        "github_url": "https://github.com/portfolionyakio/main-character-app",
        "app_url": "",
        "featured": False,
        "type": "creative",
    },
]

# Initialize Session State
if "projects" not in st.session_state:
    st.session_state.projects = DEFAULT_PROJECTS

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

# ============================================================
# TOP NAVIGATION
# ============================================================
st.markdown(
    textwrap.dedent(
        """
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; padding-bottom: 1rem; border-bottom: 1px solid #1b263b;">
        <div>
            <div class="brand">◈ THE NYAKIO LAB</div>
            <div class="brand-subtitle">MATHEMATICS · DATA · ARTIFICIAL INTELLIGENCE</div>
        </div>
        <div style="color:#778da9; font-size:12px; letter-spacing: 1px;">
            PERSONAL PORTFOLIO
        </div>
    </div>
    """
    ),
    unsafe_allow_html=True,
)

# Navigation tabs
tab_home, tab_projects, tab_creative, tab_admin = st.tabs(
    ["Home", "Data & AI Projects", "Other Builds", "Admin"]
)

# ============================================================
# TAB 1: HOME
# ============================================================
with tab_home:
    st.markdown(
        textwrap.dedent(
            """
        <div class="hero">
            <div class="hero-label">MATHEMATICS · DATA · ARTIFICIAL INTELLIGENCE</div>
            <h1>Turning Data Into<br>Meaningful Insights.</h1>
            <p>
                Hello, I'm Maureen Nyakio Kariuki. I explore the intersection of mathematics, technology, 
                and data science to solve complex problems, discover hidden patterns, and build functional solutions.
            </p>
        </div>
        """
        ),
        unsafe_allow_html=True,
    )

    st.subheader("Featured Projects")

    featured_projects = [p for p in st.session_state.projects if p.get("featured", False)]
    cols = st.columns(len(featured_projects) if featured_projects else 1)

    for idx, proj in enumerate(featured_projects):
        with cols[idx]:
            app_btn = (
                f'<a href="{proj["app_url"]}" target="_blank" class="btn-link">Launch App</a>'
                if proj.get("app_url")
                else ""
            )
            github_btn = (
                f'<a href="{proj["github_url"]}" target="_blank" class="btn-link-outline">View GitHub</a>'
                if proj.get("github_url")
                else ""
            )

            st.markdown(
                textwrap.dedent(
                    f"""
                <div class="project-card">
                    <div>
                        <div class="project-category">{proj['category']}</div>
                        <div class="project-title">{proj['title']}</div>
                        <div class="project-desc">{proj['description']}</div>
                        <div class="project-tech">{proj['tech']}</div>
                    </div>
                    <div>
                        {app_btn}
                        {github_btn}
                    </div>
                </div>
                """
                ),
                unsafe_allow_html=True,
            )

# ============================================================
# TAB 2: DATA & AI PROJECTS
# ============================================================
with tab_projects:
    st.header("Data Science & Analytics Projects")
    st.write("A collection of data analytics, machine learning, and NLP applications.")

    data_projects = [p for p in st.session_state.projects if p.get("type") == "data"]
    
    col1, col2 = st.columns(2)
    for idx, proj in enumerate(data_projects):
        target_col = col1 if idx % 2 == 0 else col2
        with target_col:
            app_btn = (
                f'<a href="{proj["app_url"]}" target="_blank" class="btn-link">Launch App</a>'
                if proj.get("app_url")
                else ""
            )
            github_btn = (
                f'<a href="{proj["github_url"]}" target="_blank" class="btn-link-outline">View GitHub</a>'
                if proj.get("github_url")
                else ""
            )

            st.markdown(
                textwrap.dedent(
                    f"""
                <div class="project-card">
                    <div>
                        <div class="project-category">{proj['category']}</div>
                        <div class="project-title">{proj['title']}</div>
                        <div class="project-desc">{proj['description']}</div>
                        <div class="project-tech">{proj['tech']}</div>
                    </div>
                    <div>
                        {app_btn}
                        {github_btn}
                    </div>
                </div>
                """
                ),
                unsafe_allow_html=True,
            )

# ============================================================
# TAB 3: OTHER BUILDS / CREATIVE
# ============================================================
with tab_creative:
    st.header("Other Builds & Creative Tech")
    st.write("Interactive web applications, web tools, and experimental projects.")

    creative_projects = [p for p in st.session_state.projects if p.get("type") == "creative"]

    col1, col2 = st.columns(2)
    for idx, proj in enumerate(creative_projects):
        target_col = col1 if idx % 2 == 0 else col2
        with target_col:
            app_btn = (
                f'<a href="{proj["app_url"]}" target="_blank" class="btn-link">Launch App</a>'
                if proj.get("app_url")
                else ""
            )
            github_btn = (
                f'<a href="{proj["github_url"]}" target="_blank" class="btn-link-outline">View GitHub</a>'
                if proj.get("github_url")
                else ""
            )

            st.markdown(
                textwrap.dedent(
                    f"""
                <div class="project-card">
                    <div>
                        <div class="project-category">{proj['category']}</div>
                        <div class="project-title">{proj['title']}</div>
                        <div class="project-desc">{proj['description']}</div>
                        <div class="project-tech">{proj['tech']}</div>
                    </div>
                    <div>
                        {app_btn}
                        {github_btn}
                    </div>
                </div>
                """
                ),
                unsafe_allow_html=True,
            )

# ============================================================
# TAB 4: ADMIN DASHBOARD
# ============================================================
with tab_admin:
    st.header("Admin Control Panel")

    if not st.session_state.authenticated:
        password_input = st.text_input("Enter Admin Password", type="password")
        if st.button("Login"):
            if hmac.compare_digest(password_input, ADMIN_PASSWORD):
                st.session_state.authenticated = True
                st.success("Authenticated successfully!")
                st.rerun()
            else:
                st.error("Incorrect password.")
    else:
        st.success("Logged in as Admin")

        if st.button("Logout"):
            st.session_state.authenticated = False
            st.rerun()

        st.markdown("---")
        st.subheader("Manage Projects & App URLs")

        project_titles = [p["title"] for p in st.session_state.projects]
        selected_title = st.selectbox("Select Project to Edit", project_titles)

        selected_project = next(
            p for p in st.session_state.projects if p["title"] == selected_title
        )

        with st.form("edit_project_form"):
            new_title = st.text_input("Title", value=selected_project["title"])
            new_category = st.text_input("Category", value=selected_project["category"])
            new_desc = st.text_area("Description", value=selected_project["description"])
            new_tech = st.text_input("Tech Stack", value=selected_project["tech"])
            new_github = st.text_input("GitHub URL", value=selected_project["github_url"])
            new_app_url = st.text_input("Streamlit application URL", value=selected_project["app_url"])
            new_type = st.selectbox(
                "Project Type",
                ["data", "creative"],
                index=0 if selected_project.get("type") == "data" else 1,
            )
            new_featured = st.checkbox("Featured on Home Page", value=selected_project.get("featured", False))

            submit_button = st.form_submit_on_save = st.form_submit_button("Save Changes")

            if submit_button:
                selected_project["title"] = new_title
                selected_project["category"] = new_category
                selected_project["description"] = new_desc
                selected_project["tech"] = new_tech
                selected_project["github_url"] = new_github
                selected_project["app_url"] = new_app_url
                selected_project["type"] = new_type
                selected_project["featured"] = new_featured

                st.success(f"Updated '{new_title}' successfully!")
                st.rerun()
