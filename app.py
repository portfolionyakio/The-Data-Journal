import streamlit as st
import requests
import json
import base64
import html
import textwrap
import hmac

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="The Nyakio Lab",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============================================================
# GITHUB CONFIGURATION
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
ADMIN_PASSWORD = get_secret("ADMIN_PASSWORD")

DATA_FILES = {
    "projects": "projects.json",
    "skills": "skills.json",
    "certifications": "certifications.json"
}

# ============================================================
# DEFAULT CONTENT
# ============================================================

DEFAULT_DATA = {
    "projects": [
        {
            "title": "Swahili & Sheng Review Analyzer",
            "category": "Natural Language Processing",
            "description": "An NLP project exploring sentiment and customer feedback in Kenyan e-commerce reviews written in English, Swahili and Sheng.",
            "tools": "Python · NLP · Sentiment Analysis",
            "status": "Completed",
            "github": "https://github.com/portfolionyakio/swahili-sheng-review-analyzer",
            "app": "",
            "report": ""
        },
        {
            "title": "Kenya E-commerce Analytics",
            "category": "Data Engineering & Analytics",
            "description": "An analytics project exploring consumer behaviour, regional revenue trends and payment patterns in the Kenyan retail market.",
            "tools": "Python · Data Analytics · Data Engineering",
            "status": "Completed",
            "github": "https://github.com/portfolionyakio/Kenya-e-commerce-analytics-",
            "app": "",
            "report": ""
        },
        {
            "title": "M-Pesa Expense Analyzer",
            "category": "Financial Data Analytics",
            "description": "An application that extracts transaction information from M-Pesa messages and organises spending into useful expense categories.",
            "tools": "Python · Transaction Extraction · Data Analysis",
            "status": "Completed",
            "github": "https://github.com/portfolionyakio/mpesa-expense-analyzer",
            "app": "",
            "report": ""
        },
        {
            "title": "Main Character App",
            "category": "Other Builds",
            "description": "A personal lifestyle dashboard for mood tracking, journaling, goals, outfit planning, photo memories and daily inspiration.",
            "tools": "Python · Streamlit",
            "status": "Completed",
            "github": "https://github.com/portfolionyakio/main-character-app",
            "app": "",
            "report": ""
        }
    ],

    "skills": [
        "Python",
        "SQL",
        "Microsoft Power BI",
        "Data Analysis",
        "Statistics",
        "Data Visualisation",
        "Machine Learning",
        "Artificial Intelligence"
    ],

    "certifications": [
        {
            "name": "ALX Data Analytics",
            "provider": "ALX",
            "status": "Completed"
        },
        {
            "name": "Practical SQL for Data Analysis",
            "provider": "Udemy",
            "status": "Coursework"
        },
        {
            "name": "Microsoft Power BI / PL-300 Preparation",
            "provider": "Udemy",
            "status": "In Progress"
        }
    ]
}

# ============================================================
# GITHUB API HELPERS
# ============================================================

def github_headers():
    return {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }

def github_file_url(filename):
    return f"https://api.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPO}/contents/{filename}"

def load_data(section):
    filename = DATA_FILES[section]

    if not GITHUB_TOKEN:
        return DEFAULT_DATA[section].copy()

    try:
        response = requests.get(
            github_file_url(filename),
            headers=github_headers(),
            params={"ref": GITHUB_BRANCH},
            timeout=15
        )

        if response.status_code == 404:
            return DEFAULT_DATA[section].copy()

        response.raise_for_status()

        file_info = response.json()
        encoded = file_info.get("content", "")
        decoded = base64.b64decode(encoded).decode("utf-8")
        data = json.loads(decoded)

        if isinstance(data, type(DEFAULT_DATA[section])):
            return data

        return DEFAULT_DATA[section].copy()

    except Exception as error:
        st.warning(f"Could not load {filename}. Using default content. Details: {error}")
        return DEFAULT_DATA[section].copy()

def save_data(section, data):
    if not GITHUB_TOKEN:
        st.error("GitHub token is missing. Add GITHUB_TOKEN to your Streamlit secrets.")
        return False

    filename = DATA_FILES[section]
    url = github_file_url(filename)

    try:
        current = requests.get(
            url,
            headers=github_headers(),
            params={"ref": GITHUB_BRANCH},
            timeout=15
        )

        sha = None
        if current.status_code == 200:
            sha = current.json().get("sha")
        elif current.status_code != 404:
            current.raise_for_status()

        content = json.dumps(data, indent=4, ensure_ascii=False)
        encoded = base64.b64encode(content.encode("utf-8")).decode("utf-8")

        payload = {
            "message": f"Update {filename} from The Nyakio Lab",
            "content": encoded,
            "branch": GITHUB_BRANCH
        }

        if sha:
            payload["sha"] = sha

        result = requests.put(
            url,
            headers=github_headers(),
            json=payload,
            timeout=20
        )

        result.raise_for_status()
        return True

    except Exception as error:
        st.error(f"Could not save changes: {error}")
        return False

# ============================================================
# LOAD PORTFOLIO DATA
# ============================================================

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
# URL VALIDATION
# ============================================================

def valid_url(url):
    if not url:
        return False
    url = str(url).strip().lower()
    return url.startswith("https://") or url.startswith("http://")

# ============================================================
# CUSTOM DESIGN
# ============================================================

st.markdown(
    textwrap.dedent("""
    <style>

    .stApp {
        background: #F3F7FC;
        color: #193653;
        font-family: "Segoe UI", sans-serif;
    }

    .block-container {
        max-width: 1180px;
        padding-top: 1.7rem;
        padding-bottom: 4rem;
    }

    #MainMenu, footer {
        visibility: hidden;
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    .brand {
        color: #12385F;
        font-size: 24px;
        font-weight: 850;
        letter-spacing: 1.2px;
    }

    .brand-subtitle {
        color: #7E94AC;
        font-size: 10px;
        letter-spacing: 3px;
        margin-top: 4px;
    }

    .hero {
        background: linear-gradient(
            120deg,
            #102F52,
            #174B79 65%,
            #367DB4
        );
        border-radius: 24px;
        padding: 58px 48px;
        color: white;
        margin-top: 28px;
        margin-bottom: 32px;
        position: relative;
        overflow: hidden;
        box-shadow: 0 15px 40px rgba(20, 60, 100, .13);
    }

    .hero:after {
        content: "";
        position: absolute;
        width: 280px;
        height: 280px;
        border: 40px solid rgba(255,255,255,.08);
        border-radius: 50%;
        right: -90px;
        top: -105px;
    }

    .hero-label {
        color: #BBDCF7;
        font-size: 11px;
        font-weight: 750;
        letter-spacing: 3px;
        margin-bottom: 20px;
    }

    .hero h1 {
        color: #FFFFFF !important;
        font-size: 45px !important;
        line-height: 1.15 !important;
        font-weight: 800 !important;
        margin-bottom: 18px;
    }

    .hero p {
        color: #E4EFFA !important;
        font-size: 16px;
        line-height: 1.8;
        max-width: 690px;
    }

    .section-title {
        color: #173B61;
        font-size: 28px;
        font-weight: 800;
        margin-top: 24px;
        margin-bottom: 6px;
    }

    .section-description {
        color: #8296AC;
        font-size: 14px;
        margin-bottom: 23px;
    }

    .project-category {
        color: #4382B5;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 2px;
        margin-bottom: 12px;
    }

    .project-tools {
        background: #EDF5FC;
        border: 1px solid #DFEBF7;
        border-radius: 9px;
        color: #285B87;
        padding: 10px 12px;
        font-size: 12px;
        margin-top: 12px;
    }

    .project-status {
        color: #7B91A8;
        font-size: 10px;
        font-weight: 750;
        letter-spacing: 1px;
        margin-top: 14px;
    }

    .skill-tag {
        display: inline-block;
        background: #E7F1FB;
        color: #225781;
        border: 1px solid #D5E5F4;
        border-radius: 9px;
        padding: 9px 14px;
        margin: 5px 5px 5px 0;
        font-size: 13px;
        font-weight: 650;
    }

    .footer {
        text-align: center;
        border-top: 1px solid #DCE7F2;
        color: #8B9DB0;
        padding-top: 24px;
        margin-top: 55px;
        font-size: 11px;
        letter-spacing: 2px;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #FFFFFF;
        border: 1px solid #E2EAF3;
        border-radius: 16px;
        box-shadow: 0 5px 18px rgba(30,67,105,.035);
    }

    .stButton button,
    .stLinkButton a {
        border-radius: 10px;
        font-weight: 650;
    }

    .stLinkButton a {
        background: #174B7C;
        border: 1px solid #174B7C;
        color: white !important;
    }

    .stLinkButton a:hover {
        background: #286DA6;
        border-color: #286DA6;
        color: white !important;
    }

    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #E1EAF4;
        border-radius: 14px;
        padding: 15px;
    }

    div[data-testid="stMetricValue"] {
        color: #174B7C;
    }

    .stTextInput input,
    .stTextArea textarea {
        background: white;
        border-radius: 9px;
        border: 1px solid #DCE6F1;
    }

    </style>
    """),
    unsafe_allow_html=True
)

# ============================================================
# HEADER
# ============================================================

st.markdown(
    textwrap.dedent("""
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:15px;">
        <div>
            <div class="brand">◈ THE NYAKIO LAB</div>
            <div class="brand-subtitle">DATA · TECHNOLOGY · INTELLIGENCE</div>
        </div>
        <div style="color:#8094AB; font-size:11px; letter-spacing:2px;">PERSONAL PORTFOLIO</div>
    </div>
    """),
    unsafe_allow_html=True
)

st.write("")

# ============================================================
# NAVIGATION
# ============================================================

pages = ["Home", "Projects", "Skills", "Education", "About Me", "Contact", "Admin"]
page = st.radio("Navigation", pages, horizontal=True, label_visibility="collapsed")

# ============================================================
# PROJECT CARD
# ============================================================

def render_project(project):
    title = html.escape(str(project.get("title", "Untitled")))
    category = html.escape(str(project.get("category", "Project")))
    description = html.escape(str(project.get("description", "")))
    tools = html.escape(str(project.get("tools", "")))
    status = html.escape(str(project.get("status", "In Progress")))

    github = str(project.get("github", "")).strip()
    app_url = str(project.get("app", "")).strip()
    report = str(project.get("report", "")).strip()

    with st.container(border=True):
        st.markdown(f'<div class="project-category">{category.upper()}</div>', unsafe_allow_html=True)
        st.markdown(f"### {title}")
        st.write(description)
        st.markdown(f'<div class="project-tools">{tools}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="project-status">STATUS · {status.upper()}</div>', unsafe_allow_html=True
