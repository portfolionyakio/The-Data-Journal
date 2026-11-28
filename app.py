
import streamlit as st
import requests
import json
import base64
import html

# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="The Nyakio Lab | Data & AI Portfolio",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================================
# GITHUB CONFIGURATION
# ==========================================================

GITHUB_OWNER = "portfolionyakio"
GITHUB_REPO = "the-data-journal"
GITHUB_BRANCH = "main"

FILES = {
    "projects": "projects.json",
    "skills": "skills.json",
    "certifications": "certifications.json"
}

# ==========================================================
# DEFAULT PORTFOLIO CONTENT
# ==========================================================

DEFAULT_DATA = {
    "projects": [
        {
            "title": "Swahili & Sheng Review Analyzer",
            "category": "Natural Language Processing",
            "description": "An NLP sentiment and issue analyzer for Kenyan e-commerce reviews written in English, Swahili and Sheng.",
            "tools": "NLP, Sentiment Analysis, Multilingual Text",
            "status": "Completed",
            "github": "https://github.com/portfolionyakio/swahili-sheng-review-analyzer",
            "demo": "",
            "report": ""
        },
        {
            "title": "Kenya E-commerce Analytics",
            "category": "Data Engineering & Analytics",
            "description": "An analytics project exploring consumer behaviour, regional revenue trends and payment patterns in the Kenyan retail market.",
            "tools": "Python, Data Analytics, Data Engineering",
            "status": "Completed",
            "github": "https://github.com/portfolionyakio/Kenya-e-commerce-analytics-",
            "demo": "",
            "report": ""
        },
        {
            "title": "M-Pesa Expense Analyzer",
            "category": "Financial Data Analytics",
            "description": "An application that extracts transaction information from M-Pesa messages and organises spending into useful expense categories.",
            "tools": "Python, Transaction Extraction, Data Analysis",
            "status": "Completed",
            "github": "https://github.com/portfolionyakio/mpesa-expense-analyzer",
            "demo": "",
            "report": ""
        },
        {
            "title": "Main Character App",
            "category": "Other Builds",
            "description": "A personal lifestyle dashboard for mood tracking, journaling, goals, outfit planning, photo memories and daily inspiration.",
            "tools": "Python, Streamlit",
            "status": "Completed",
            "github": "https://github.com/portfolionyakio/main-character-app",
            "demo": "",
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

# ==========================================================
# STREAMLIT SECRETS
# ==========================================================

def get_secret(key, default=""):
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default


GITHUB_TOKEN = get_secret("GITHUB_TOKEN")
ADMIN_PASSWORD = get_secret("ADMIN_PASSWORD")


def github_headers():
    return {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }


def github_url(filename):
    return (
        f"https://api.github.com/repos/"
        f"{GITHUB_OWNER}/{GITHUB_REPO}/contents/{filename}"
    )


# ==========================================================
# LOAD DATA FROM GITHUB
# ==========================================================

def load_data(section):

    filename = FILES[section]

    if not GITHUB_TOKEN:
        return DEFAULT_DATA[section]

    try:
        response = requests.get(
            github_url(filename),
            headers=github_headers(),
            params={"ref": GITHUB_BRANCH},
            timeout=15
        )

        if response.status_code == 404:
            return DEFAULT_DATA[section]

        response.raise_for_status()

        file_data = response.json()

        content = base64.b64decode(
            file_data["content"]
        ).decode("utf-8")

        data = json.loads(content)

        if isinstance(data, type(DEFAULT_DATA[section])):
            return data

        return DEFAULT_DATA[section]

    except Exception as error:
        st.warning(f"Could not load {filename}: {error}")
        return DEFAULT_DATA[section]


# ==========================================================
# SAVE DATA TO GITHUB
# ==========================================================

def save_data(section, data):

    if not GITHUB_TOKEN:
        st.error("GitHub token is missing. Check your Streamlit secrets.")
        return False

    filename = FILES[section]
    url = github_url(filename)

    try:
        response = requests.get(
            url,
            headers=github_headers(),
            params={"ref": GITHUB_BRANCH},
            timeout=15
        )

        sha = None

        if response.status_code == 200:
            sha = response.json().get("sha")

        elif response.status_code != 404:
            response.raise_for_status()

        encoded_content = base64.b64encode(
            json.dumps(
                data,
                indent=4,
                ensure_ascii=False
            ).encode("utf-8")
        ).decode("utf-8")

        payload = {
            "message": f"Update {filename} from The Nyakio Lab",
            "content": encoded_content,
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
        st.error(f"Unable to save changes: {error}")
        return False


# ==========================================================
# LOAD PORTFOLIO CONTENT
# ==========================================================

projects = load_data("projects")
skills = load_data("skills")
certifications = load_data("certifications")

if not isinstance(projects, list):
    projects = []

if not isinstance(skills, list):
    skills = []

if not isinstance(certifications, list):
    certifications = []


# ==========================================================
# CUSTOM CSS
# ==========================================================

st.markdown("""
<style>

.stApp {
    background-color: #F4F8FD;
    color: #193451;
    font-family: 'Segoe UI', sans-serif;
}

.block-container {
    max-width: 1180px;
    padding-top: 1.5rem;
    padding-bottom: 4rem;
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

/* TOP BRAND */

.brand {
    color: #14385F;
    font-size: 23px;
    font-weight: 800;
    letter-spacing: 1px;
}

.brand-subtitle {
    color: #8298B0;
    font-size: 10px;
    letter-spacing: 3px;
    margin-top: 3px;
}

/* HERO SECTION */

.hero {
    background: linear-gradient(
        125deg,
        #102D50 0%,
        #174B7C 60%,
        #347CB6 100%
    );
    border-radius: 25px;
    padding: 55px 45px;
    color: white;
    position: relative;
    overflow: hidden;
    margin: 25px 0;
    box-shadow: 0 15px 40px rgba(20, 60, 100, 0.14);
}

.hero:after {
    content: "";
    position: absolute;
    width: 280px;
    height: 280px;
    border: 35px solid rgba(255,255,255,0.08);
    border-radius: 50%;
    right: -80px;
    top: -100px;
}

.hero-label {
    color: #B9D9F6;
    letter-spacing: 3px;
    font-size: 11px;
    font-weight: 700;
    margin-bottom: 20px;
}

.hero h1 {
    color: white !important;
    font-size: 44px !important;
    line-height: 1.15 !important;
    font-weight: 800 !important;
    margin-bottom: 15px;
}

.hero p {
    color: #E0EDFA !important;
    font-size: 16px;
    line-height: 1.8;
    max-width: 700px;
}

/* HEADINGS */

.section-title {
    color: #173B61;
    font-size: 28px;
    font-weight: 750;
    margin-top: 28px;
    margin-bottom: 5px;
}

.section-description {
    color: #8193A8;
    font-size: 14px;
    margin-bottom: 22px;
}

/* PROJECT CARDS */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF;
    border: 1px solid #E2EAF3;
    border-radius: 17px;
    box-shadow: 0 5px 18px rgba(30, 67, 105, 0.035);
}

/* NAVIGATION */

div[data-testid="stRadio"] > div {
    gap: 7px;
}

div[data-testid="stRadio"] label {
    background: white;
    border: 1px solid #E1EAF4;
    padding: 8px 13px;
    border-radius: 10px;
    color: #23466A;
}

/* BUTTONS */

.stButton button,
.stLinkButton a {
    background: #174B7C;
    color: white !important;
    border: none;
    border-radius: 10px;
    font-weight: 650;
    transition: 0.2s;
}

.stButton button:hover,
.stLinkButton a:hover {
    background: #286DA6;
    color: white !important;
}

/* METRICS */

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E1EAF4;
    border-radius: 15px;
    padding: 16px;
}

div[data-testid="stMetricLabel"] {
    color: #7A8EA5;
}

div[data-testid="stMetricValue"] {
    color: #174B7C;
}

/* INPUTS */

.stTextInput input,
.stTextArea textarea {
    background: white;
    border-radius: 9px;
    border: 1px solid #DCE6F1;
}

/* SKILL TAGS */

.skill-tag {
    display: inline-block;
    background: #E8F2FC;
    color: #205783;
    border: 1px solid #D4E5F6;
    border-radius: 9px;
    padding: 9px 14px;
    margin: 5px 5px 5px 0;
    font-size: 13px;
    font-weight: 650;
}

/* FOOTER */

.footer {
    text-align: center;
    border-top: 1px solid #DDE7F1;
    color: #8A9BAE;
    padding-top: 25px;
    margin-top: 55px;
    font-size: 12px;
    letter-spacing: 1px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# TOP NAVIGATION
# ==========================================================

st.markdown("""
<div style="display:flex; justify-content:space-between;
align-items:center; flex-wrap:wrap;">

    <div>
        <div class="brand">◈ THE NYAKIO LAB</div>
        <div class="brand-subtitle">
            DATA · TECHNOLOGY · INTELLIGENCE
        </div>
    </div>

    <div style="color:#8094AB; font-size:12px;">
        PERSONAL PORTFOLIO
    </div>

</div>
""", unsafe_allow_html=True)

st.write("")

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


# ==========================================================
# HOME PAGE
# ==========================================================

if page == "Home":

    st.markdown("""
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
    """, unsafe_allow_html=True)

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

    with col1:
        st.metric("Projects", len(projects))

    with col2:
        st.metric("Technical Skills", len(skills))

    with col3:
        st.metric("Credentials", len(certifications))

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
                "I am particularly interested in data analytics, "
                "statistical modelling, machine learning and "
                "artificial intelligence."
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

    featured = projects[:2]

    if featured:

        columns = st.columns(2)

        for column, project in zip(columns, featured):

            with column:
                with st.container(border=True):

                    st.markdown(
                        "### " + str(project.get("title", "Untitled"))
                    )

                    st.caption(project.get("category", "Project"))

                    st.write(project.get("description", ""))

                    st.caption(
                        "Tools: " + project.get("tools", "")
                    )

                    if project.get("github"):
                        st.link_button(
                            "Explore Project ↗",
                            project["github"]
                        )

    st.markdown(
        '<div class="footer">'
        'THE NYAKIO LAB · BUILT WITH CURIOSITY AND PURPOSE'
        '</div>',
        unsafe_allow_html=True
    )


# ==========================================================
# PROJECTS PAGE
# ==========================================================

elif page == "Projects":

    st.markdown(
        '<div class="section-title">The Work Collection</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'A collection of projects exploring data, technology '
        'and practical problem-solving.'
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
        "Analytical projects, intelligent applications "
        "and data-driven solutions."
    )

    if data_projects:

        for start in range(0, len(data_projects), 2):

            columns = st.columns(2)

            for column, project in zip(
                columns,
                data_projects[start:start + 2]
            ):

                with column:

                    with st.container(border=True):

                        category = html.escape(
                            str(project.get("category", "PROJECT"))
                        )

                        st.markdown(
                            f"""
                            <div style="
                                color:#4382B5;
                                font-size:11px;
                                letter-spacing:2px;
                                font-weight:750;
                                margin-bottom:12px;">
                                {category.upper()}
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                        st.markdown(
                            "### " + str(project.get("title", "Untitled"))
                        )

                        st.write(project.get("description", ""))

                        st.markdown(
                            f"""
                            <div style="
                                background:#EDF5FC;
                                color:#285A85;
                                padding:11px;
                                border-radius:9px;
                                font-size:12px;">
                                {html.escape(str(project.get("tools", "")))}
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                        st.write("")

                        st.caption(
                            "STATUS · "
                            + str(project.get("status", "In Progress"))
                        )

                        github = project.get("github", "").strip()
                        demo = project.get("demo", "").strip()
                        report = project.get("report", "").strip()

                        if github:
                            st.link_button(
                                "Explore on GitHub ↗",
                                github,
                                use_container_width=True
                            )

                        if demo:
                            st.link_button(
                                "Open Live Demo ↗",
                                demo,
                                use_container_width=True
                            )

                        if report:
                            st.link_button(
                                "Read Project Report ↗",
                                report,
                                use_container_width=True
                            )

    else:
        st.info("Your data projects will appear here.")

    st.divider()

    st.markdown("### 02 — Other Builds")

    st.caption(
        "Creative applications and software experiments."
    )

    if other_projects:

        for project in other_projects:

            with st.container(border=True):

                left, right = st.columns([3, 1])

                with left:

                    st.markdown(
                        "### ✦ " + str(project.get("title", "Untitled"))
                    )

                    st.write(project.get("description", ""))

                    st.caption(project.get("tools", ""))

                with right:

                    st.write("")

                    if project.get("github"):
                        st.link_button(
                            "View Project ↗",
                            project["github"],
                            use_container_width=True
                        )

                    if project.get("demo"):
                        st.link_button(
                            "Live Demo ↗",
                            project["demo"],
                            use_container_width=True
                        )

    else:
        st.info("Other builds will appear here.")

    st.markdown(
        '<div class="footer">'
        'MORE IDEAS · MORE EXPERIMENTS · ALWAYS LEARNING'
        '</div>',
        unsafe_allow_html=True
    )


# ==========================================================
# SKILLS PAGE
# ==========================================================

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

                safe_skill = html.escape(skill_name)

                st.markdown(
                    f'<span class="skill-tag">{safe_skill}</span>',
                    unsafe_allow_html=True
                )

    else:
        st.info("Skills will appear here as they are added.")


# ==========================================================
# EDUCATION PAGE
# ==========================================================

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

                st.markdown("#### " + str(name))

                if provider:
                    st.caption(provider)

                if status:
                    st.write("Status: " + str(status))

    else:
        st.info("Credentials will appear here.")


# ==========================================================
# ABOUT ME PAGE
# ==========================================================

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
            "data-driven solutions and grow within the data "
            "and AI field."
        )


# ==========================================================
# CONTACT PAGE
# ==========================================================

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


# ==========================================================
# ADMIN DASHBOARD
# ==========================================================

elif page == "Admin":

    st.markdown(
        '<div class="section-title">Admin Studio</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Manage your portfolio content without editing app.py.'
        '</div>',
        unsafe_allow_html=True
    )

    if "admin_authenticated" not in st.session_state:
        st.session_state.admin_authenticated = False

    # ------------------------------------------------------
    # LOGIN
    # ------------------------------------------------------

    if not st.session_state.admin_authenticated:

        if not ADMIN_PASSWORD:

            st.error(
                "Admin password is not configured. "
                "Add ADMIN_PASSWORD to Streamlit secrets."
            )

        else:

            password = st.text_input(
                "Admin password",
                type="password"
            )

            if st.button("Login", use_container_width=True):

                if password == ADMIN_PASSWORD:

                    st.session_state.admin_authenticated = True
                    st.rerun()

                else:

                    st.error("Incorrect password.")

    # ------------------------------------------------------
    # ADMIN CONTENT
    # ------------------------------------------------------

    else:

        if st.button("Logout"):

            st.session_state.admin_authenticated = False
            st.rerun()

        tab_projects, tab_skills, tab_certificates = st.tabs([
            "Projects",
            "Skills",
            "Certifications"
        ])

        # ==================================================
        # PROJECT MANAGEMENT
        # ==================================================

        with tab_projects:

            st.markdown("### Add a project")

            with st.form("add_project_form"):

                title = st.text_input("Project title")

                category = st.selectbox(
                    "Project category",
                    [
                        "Data Analytics",
                        "Financial Data Analytics",
                        "Natural Language Processing",
                        "Machine Learning",
                        "Data Engineering & Analytics",
                        "Other Builds"
                    ]
                )

                description = st.text_area("Project description")

                tools = st.text_input("Tools and technologies")

                status = st.selectbox(
                    "Project status",
                    ["Completed", "In Progress", "Planned"]
                )

                github = st.text_input("GitHub repository URL")

                demo = st.text_input("Live demo URL")

                report = st.text_input("Project report URL")

                add_project = st.form_submit_button(
                    "Add project",
                    use_container_width=True
                )

            if add_project:

                if title.strip():

                    projects.append({
                        "title": title.strip(),
                        "category": category,
                        "description": description.strip(),
                        "tools": tools.strip(),
                        "status": status,
                        "github": github.strip(),
                        "demo": demo.strip(),
                        "report": report.strip()
                    })

                    if save_data("projects", projects):

                        st.success("Project added successfully.")
                        st.rerun()

                else:

                    st.warning("Please enter a project title.")

            st.divider()

            st.markdown("### Edit or delete projects")

            if projects:

                selected_project = st.selectbox(
                    "Choose a project",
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
                        "Project title",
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

                    edit_github = st.text_input(
                        "GitHub URL",
                        value=current.get("github", "")
                    )

                    edit_demo = st.text_input(
                        "Live demo URL",
                        value=current.get("demo", "")
                    )

                    edit_report = st.text_input(
                        "Report URL",
                        value=current.get("report", "")
                    )

                    update_project = st.form_submit_button(
                        "Save project changes",
                        use_container_width=True
                    )

                if update_project:

                    if edit_title.strip():

                        projects[selected_project] = {
                            "title": edit_title.strip(),
                            "category": edit_category,
                            "description": edit_description.strip(),
                            "tools": edit_tools.strip(),
                            "status": edit_status,
                            "github": edit_github.strip(),
                            "demo": edit_demo.strip(),
                            "report": edit_report.strip()
                        }

                        if save_data("projects", projects):

                            st.success("Project updated.")
                            st.rerun()

                    else:

                        st.warning("Project title cannot be empty.")

                if st.button(
                    "Delete selected project",
                    key="delete_project"
                ):

                    projects.pop(selected_project)

                    if save_data("projects", projects):

                        st.success("Project deleted.")
                        st.rerun()

            else:

                st.info("There are no projects to edit.")

        # ==================================================
        # SKILL MANAGEMENT
        # ==================================================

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

                    edited_skill = st.text_input(
                        "Skill name",
                        value=skill_names[selected_skill]
                    )

                    update_skill = st.form_submit_button(
                        "Save skill",
                        use_container_width=True
                    )

                if update_skill:

                    if edited_skill.strip():

                        skills[selected_skill] = edited_skill.strip()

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

        # ==================================================
        # CERTIFICATION MANAGEMENT
        # ==================================================

        with tab_certificates:

            st.markdown("### Add a certification or course")

            statuses = [
                "Completed",
                "In Progress",
                "Coursework"
            ]

            with st.form("add_certification_form"):

                cert_name = st.text_input("Name")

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

                with st.form("edit_certification_form"):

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
                        "Save changes",
                        use_container_width=True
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


# ==========================================================
# END OF APPLICATION
# ==========================================================
