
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
        st.warning(
            f"Could not load {filename}. Using default content. "
            f"Details: {error}"
        )
        return DEFAULT_DATA[section].copy()


def save_data(section, data):

    if not GITHUB_TOKEN:
        st.error(
            "GitHub token is missing. Add GITHUB_TOKEN "
            "to your Streamlit secrets."
        )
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

        content = json.dumps(
            data,
            indent=4,
            ensure_ascii=False
        )

        encoded = base64.b64encode(
            content.encode("utf-8")
        ).decode("utf-8")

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
        font-family: 'Segoe UI', sans-serif;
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
    <div style="
        display:flex;
        justify-content:space-between;
        align-items:center;
        flex-wrap:wrap;
        gap:15px;">

        <div>
            <div class="brand">◈ THE NYAKIO LAB</div>
            <div class="brand-subtitle">
                DATA · TECHNOLOGY · INTELLIGENCE
            </div>
        </div>

        <div style="
            color:#8094AB;
            font-size:11px;
            letter-spacing:2px;">
            PERSONAL PORTFOLIO
        </div>

    </div>
    """),
    unsafe_allow_html=True
)

st.write("")


# ============================================================
# NAVIGATION
# ============================================================

pages = [
    "Home",
    "Projects",
    "Skills",
    "Education",
    "About Me",
    "Contact",
    "Admin"
]

page = st.radio(
    "Navigation",
    pages,
    horizontal=True,
    label_visibility="collapsed"
)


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

        st.markdown(
            f'<div class="project-category">{category.upper()}</div>',
            unsafe_allow_html=True
        )

        st.markdown(f"### {title}")

        st.write(description)

        st.markdown(
            f'<div class="project-tools">{tools}</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            f'<div class="project-status">STATUS · {status.upper()}</div>',
            unsafe_allow_html=True
        )

        st.write("")

        # Launch application first, GitHub second.
        button_columns = st.columns(2)

        if valid_url(app_url):
            with button_columns[0]:
                st.link_button(
                    "Launch App ↗",
                    app_url,
                    use_container_width=True
                )

        if valid_url(github):
            with button_columns[1]:
                st.link_button(
                    "View GitHub ↗",
                    github,
                    use_container_width=True
                )

        if valid_url(report):
            st.link_button(
                "Read Project Report ↗",
                report,
                use_container_width=True
            )


# ============================================================
# HOME PAGE
# ============================================================

if page == "Home":

    st.markdown(
        textwrap.dedent("""
        <div class="hero">

            <div class="hero-label">
                MATHEMATICS · DATA · ARTIFICIAL INTELLIGENCE
            </div>

            <h1>
                Turning Data Into<br>
                Meaningful Insights.
            </h1>

            <p>
                Hello, I'm Nyakio Kariuki. I explore the intersection
                of mathematics, technology and data to solve problems,
                discover patterns and create meaningful solutions.
            </p>

        </div>
        """),
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-title">The Work Behind the Numbers</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'A growing journey through data, technology and innovation.'
        '</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Projects", len(projects))
    col2.metric("Technical Skills", len(skills))
    col3.metric("Credentials", len(certifications))

    st.write("")

    left, right = st.columns([1.2, 0.8])

    with left:

        with st.container(border=True):

            st.markdown("### My Approach")

            st.write(
                "I combine mathematical thinking, programming "
                "and analytical reasoning to understand complex "
                "problems and communicate useful insights."
            )

            st.write(
                "My interests include data analytics, statistical "
                "modelling, machine learning and artificial intelligence."
            )

    with right:

        with st.container(border=True):

            st.markdown("### Areas of Interest")

            st.write("◈ Data Analytics")
            st.write("◈ Artificial Intelligence")
            st.write("◈ Machine Learning")
            st.write("◈ Statistical Analysis")
            st.write("◈ Data Visualisation")

    st.markdown(
        '<div class="section-title">Featured Projects</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'A first look at selected work.'
        '</div>',
        unsafe_allow_html=True
    )

    featured = [
        p for p in projects
        if p.get("category") != "Other Builds"
    ][:2]

    if featured:

        columns = st.columns(2)

        for column, project in zip(columns, featured):

            with column:
                render_project(project)

    st.markdown(
        '<div class="footer">'
        'THE NYAKIO LAB · BUILT WITH CURIOSITY AND PURPOSE'
        '</div>',
        unsafe_allow_html=True
    )


# ============================================================
# PROJECTS PAGE
# ============================================================

elif page == "Projects":

    st.markdown(
        '<div class="section-title">The Work Collection</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Explore my applications, analytical work and technical experiments.'
        '</div>',
        unsafe_allow_html=True
    )

    data_projects = [
        p for p in projects
        if p.get("category") != "Other Builds"
    ]

    other_projects = [
        p for p in projects
        if p.get("category") == "Other Builds"
    ]

    st.markdown("### 01 — Data & Artificial Intelligence")

    st.caption(
        "Projects focused on data, analytics, NLP and intelligent solutions."
    )

    if data_projects:

        for start in range(0, len(data_projects), 2):

            columns = st.columns(2)

            for column, project in zip(
                columns,
                data_projects[start:start + 2]
            ):

                with column:
                    render_project(project)

    else:

        st.info("Data projects will appear here.")

    st.divider()

    st.markdown("### 02 — Other Builds")

    st.caption(
        "Creative applications and software experiments."
    )

    if other_projects:

        for project in other_projects:
            render_project(project)

    else:

        st.info("Other projects will appear here.")

    st.markdown(
        '<div class="footer">'
        'MORE IDEAS · MORE EXPERIMENTS · ALWAYS LEARNING'
        '</div>',
        unsafe_allow_html=True
    )


# ============================================================
# SKILLS PAGE
# ============================================================

elif page == "Skills":

    st.markdown(
        '<div class="section-title">Technical Toolkit</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'The tools and capabilities I am developing.'
        '</div>',
        unsafe_allow_html=True
    )

    if skills:

        for skill in skills:

            if isinstance(skill, dict):
                skill_name = skill.get("name", "")
            else:
                skill_name = str(skill)

            if skill_name:

                st.markdown(
                    f'<span class="skill-tag">'
                    f'{html.escape(skill_name)}</span>',
                    unsafe_allow_html=True
                )

    else:

        st.info("Skills will appear here.")


# ============================================================
# EDUCATION PAGE
# ============================================================

elif page == "Education":

    st.markdown(
        '<div class="section-title">Education & Learning</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Academic foundations and continued professional development.'
        '</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        st.markdown("### Mathematics & Computer Science")

        st.caption("Kenya Methodist University")

        st.write(
            "Academic foundation in mathematics, computing, "
            "analytical reasoning and problem-solving."
        )

    st.markdown("### Professional Development")

    if certifications:

        for certificate in certifications:

            if isinstance(certificate, dict):

                name = certificate.get("name", "Untitled")
                provider = certificate.get("provider", "")
                status = certificate.get("status", "")

            else:

                name = str(certificate)
                provider = ""
                status = ""

            with st.container(border=True):

                st.markdown(f"#### {name}")

                if provider:
                    st.caption(provider)

                if status:
                    st.write(f"Status · {status}")

    else:

        st.info("Credentials will appear here.")


# ============================================================
# ABOUT ME PAGE
# ============================================================

elif page == "About Me":

    st.markdown(
        '<div class="section-title">A Little About Me</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'The person behind the projects.'
        '</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        st.markdown("### Hello, I'm Nyakio.")

        st.write(
            "I have an academic background in Mathematics and "
            "Computer Science, with a growing focus on data science, "
            "analytics and artificial intelligence."
        )

        st.write(
            "I enjoy using analytical thinking and technology "
            "to understand complex problems, uncover patterns "
            "and communicate insights."
        )

        st.write(
            "I continue to develop my skills through professional "
            "learning, practical projects and exploration of "
            "emerging technologies."
        )

        st.write(
            "My long-term goal is to contribute to meaningful "
            "data-driven solutions and grow within the data and AI field."
        )


# ============================================================
# CONTACT PAGE
# ============================================================

elif page == "Contact":

    st.markdown(
        '<div class="section-title">Let\'s Connect</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Open to conversations, collaboration and opportunities.'
        '</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        st.markdown("### Nyakio Kariuki")

        st.write("✉️ nyakiookariuki@gmail.com")

        st.markdown(
            "[GitHub — Nyakio](https://github.com/nyakiookariuki)"
        )

        st.markdown(
            "[GitHub — Portfolio](https://github.com/portfolionyakio)"
        )

        st.markdown(
            "[Send me an email](mailto:nyakiookariuki@gmail.com)"
        )


# ============================================================
# ADMIN DASHBOARD
# ============================================================

elif page == "Admin":

    st.markdown(
        '<div class="section-title">Admin Studio</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Manage projects, application links, skills and credentials.'
        '</div>',
        unsafe_allow_html=True
    )

    if "admin_authenticated" not in st.session_state:
        st.session_state.admin_authenticated = False

    # --------------------------------------------------------
    # ADMIN LOGIN
    # --------------------------------------------------------

    if not st.session_state.admin_authenticated:

        if not ADMIN_PASSWORD:

            st.error(
                "Admin password is not configured. "
                "Add ADMIN_PASSWORD to your Streamlit secrets."
            )

        else:

            password = st.text_input(
                "Admin password",
                type="password"
            )

            if st.button("Login", use_container_width=True):

                if hmac.compare_digest(
                    password,
                    str(ADMIN_PASSWORD)
                ):

                    st.session_state.admin_authenticated = True
                    st.rerun()

                else:

                    st.error("Incorrect password.")

    else:

        if st.button("Logout"):
            st.session_state.admin_authenticated = False
            st.rerun()

        tab_projects, tab_skills, tab_certs = st.tabs([
            "Projects",
            "Skills",
            "Certifications"
        ])

        # ====================================================
        # PROJECT ADMIN
        # ====================================================

        with tab_projects:

            st.markdown("### Add a new project")

            with st.form("add_project_form"):

                new_title = st.text_input("Project title")

                new_category = st.selectbox(
                    "Category",
                    [
                        "Data Analytics",
                        "Financial Data Analytics",
                        "Natural Language Processing",
                        "Machine Learning",
                        "Data Engineering & Analytics",
                        "Other Builds"
                    ]
                )

                new_description = st.text_area(
                    "Project description"
                )

                new_tools = st.text_input(
                    "Tools and technologies"
                )

                new_status = st.selectbox(
                    "Status",
                    ["Completed", "In Progress", "Planned"]
                )

                new_app = st.text_input(
                    "Streamlit application URL",
                    placeholder="https://your-app.streamlit.app"
                )

                new_github = st.text_input(
                    "GitHub repository URL"
                )

                new_report = st.text_input(
                    "Project report URL (optional)"
                )

                add_project = st.form_submit_button(
                    "Add project",
                    use_container_width=True
                )

            if add_project:

                if not new_title.strip():

                    st.warning("Enter a project title.")

                else:

                    projects.append({
                        "title": new_title.strip(),
                        "category": new_category,
                        "description": new_description.strip(),
                        "tools": new_tools.strip(),
                        "status": new_status,
                        "app": new_app.strip(),
                        "github": new_github.strip(),
                        "report": new_report.strip()
                    })

                    if save_data("projects", projects):
                        st.success("Project added successfully.")
                        st.rerun()

            st.divider()

            st.markdown("### Edit existing projects")

            if projects:

                selected_project = st.selectbox(
                    "Select project",
                    range(len(projects)),
                    format_func=lambda i: projects[i].get(
                        "title", "Untitled"
                    ),
                    key="edit_project_select"
                )

                current = projects[selected_project]

                categories = [
                    "Data Analytics",
                    "Financial Data Analytics",
                    "Natural Language Processing",
                    "Machine Learning",
                    "Data Engineering & Analytics",
                    "Other Builds"
                ]

                statuses = [
                    "Completed",
                    "In Progress",
                    "Planned"
                ]

                current_category = current.get(
                    "category", "Data Analytics"
                )

                current_status = current.get(
                    "status", "In Progress"
                )

                with st.form("edit_project_form"):

                    edit_title = st.text_input(
                        "Title",
                        value=current.get("title", "")
                    )

                    edit_category = st.selectbox(
                        "Category",
                        categories,
                        index=(
                            categories.index(current_category)
                            if current_category in categories else 0
                        )
                    )

                    edit_description = st.text_area(
                        "Description",
                        value=current.get("description", "")
                    )

                    edit_tools = st.text_input(
                        "Tools",
                        value=current.get("tools", "")
                    )

                    edit_status = st.selectbox(
                        "Status",
                        statuses,
                        index=(
                            statuses.index(current_status)
                            if current_status in statuses else 1
                        )
                    )

                    edit_app = st.text_input(
                        "Streamlit application URL",
                        value=current.get("app", ""),
                        placeholder="https://your-app.streamlit.app"
                    )

                    edit_github = st.text_input(
                        "GitHub repository URL",
                        value=current.get("github", "")
                    )

                    edit_report = st.text_input(
                        "Project report URL",
                        value=current.get("report", "")
                    )

                    update_project = st.form_submit_button(
                        "Save project changes",
                        use_container_width=True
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
                            "report": edit_report.strip()
                        }

                        if save_data("projects", projects):
                            st.success("Project updated.")
                            st.rerun()

                if st.button(
                    "Delete selected project",
                    key="delete_project"
                ):

                    projects.pop(selected_project)

                    if save_data("projects", projects):
                        st.success("Project deleted.")
                        st.rerun()

            else:

                st.info("No projects have been added.")

        # ====================================================
        # SKILLS ADMIN
        # ====================================================

        with tab_skills:

            st.markdown("### Add a skill")

            with st.form("add_skill_form"):

                new_skill = st.text_input("Skill name")

                add_skill = st.form_submit_button(
                    "Add skill",
                    use_container_width=True
                )

            if add_skill:

                if new_skill.strip():

                    skills.append(new_skill.strip())

                    if save_data("skills", skills):
                        st.success("Skill added.")
                        st.rerun()

                else:

                    st.warning("Enter a skill name.")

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
                    key="edit_skill_select"
                )

                with st.form("edit_skill_form"):

                    edit_skill = st.text_input(
                        "Skill name",
                        value=skill_names[selected_skill]
                    )

                    update_skill = st.form_submit_button(
                        "Save skill"
                    )

                if update_skill:

                    if edit_skill.strip():

                        skills[selected_skill] = edit_skill.strip()

                        if save_data("skills", skills):
                            st.success("Skill updated.")
                            st.rerun()

                    else:

                        st.warning("Skill name cannot be empty.")

                if st.button(
                    "Delete selected skill",
                    key="delete_skill"
                ):

                    skills.pop(selected_skill)

                    if save_data("skills", skills):
                        st.success("Skill deleted.")
                        st.rerun()

            else:

                st.info("No skills available.")

        # ====================================================
        # CERTIFICATION ADMIN
        # ====================================================

        with tab_certs:

            st.markdown("### Add a credential")

            statuses = [
                "Completed",
                "In Progress",
                "Coursework"
            ]

            with st.form("add_cert_form"):

                cert_name = st.text_input("Credential name")

                cert_provider = st.text_input("Provider")

                cert_status = st.selectbox(
                    "Status",
                    statuses
                )

                add_cert = st.form_submit_button(
                    "Add credential",
                    use_container_width=True
                )

            if add_cert:

                if cert_name.strip():

                    certifications.append({
                        "name": cert_name.strip(),
                        "provider": cert_provider.strip(),
                        "status": cert_status
                    })

                    if save_data("certifications", certifications):
                        st.success("Credential added.")
                        st.rerun()

                else:

                    st.warning("Enter a credential name.")

            st.divider()

            st.markdown("### Edit or delete a credential")

            if certifications:

                cert_names = [
                    c.get("name", "Untitled")
                    if isinstance(c, dict)
                    else str(c)
                    for c in certifications
                ]

                selected_cert = st.selectbox(
                    "Choose a credential",
                    range(len(certifications)),
                    format_func=lambda i: cert_names[i],
                    key="edit_cert_select"
                )

                current_cert = certifications[selected_cert]

                if not isinstance(current_cert, dict):
                    current_cert = {
                        "name": str(current_cert),
                        "provider": "",
                        "status": "Completed"
                    }

                current_cert_status = current_cert.get(
                    "status", "Completed"
                )

                with st.form("edit_cert_form"):

                    edit_cert_name = st.text_input(
                        "Credential name",
                        value=current_cert.get("name", "")
                    )

                    edit_cert_provider = st.text_input(
                        "Provider",
                        value=current_cert.get("provider", "")
                    )

                    edit_cert_status = st.selectbox(
                        "Status",
                        statuses,
                        index=(
                            statuses.index(current_cert_status)
                            if current_cert_status in statuses else 0
                        )
                    )

                    update_cert = st.form_submit_button(
                        "Save credential"
                    )

                if update_cert:

                    if edit_cert_name.strip():

                        certifications[selected_cert] = {
                            "name": edit_cert_name.strip(),
                            "provider": edit_cert_provider.strip(),
                            "status": edit_cert_status
                        }

                        if save_data("certifications", certifications):
                            st.success("Credential updated.")
                            st.rerun()

                    else:

                        st.warning("Credential name cannot be empty.")

                if st.button(
                    "Delete selected credential",
                    key="delete_cert"
                ):

                    certifications.pop(selected_cert)

                    if save_data("certifications", certifications):
                        st.success("Credential deleted.")
                        st.rerun()

            else:

                st.info("No credentials available.")


# ============================================================
# END
# ============================================================
