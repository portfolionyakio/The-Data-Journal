
import streamlit as st
import requests
import json
import base64
import html
from datetime import datetime

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="The Nyakio Lab | Data & AI Portfolio",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================
# GITHUB CONFIGURATION
# =========================================================

GITHUB_OWNER = "nyakiookariuki"
GITHUB_REPO = "data-science-ai-portfolio"
GITHUB_BRANCH = "main"

FILES = {
    "projects": "projects.json",
    "skills": "skills.json",
    "certifications": "certifications.json"
}

DEFAULT_DATA = {
    "projects": [
        {
            "title": "M-Pesa Transaction Analysis",
            "category": "Data Analytics",
            "description": "An exploration of synthetic mobile money transaction data to identify transaction patterns, customer behaviour and useful business insights.",
            "tools": "Python, Pandas, SQL, Power BI",
            "status": "In Progress",
            "github": "",
            "demo": ""
        }
    ],
    "skills": [
        "Python",
        "SQL",
        "Microsoft Power BI",
        "Data Analysis",
        "Statistics",
        "Machine Learning",
        "Data Visualisation"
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


# =========================================================
# SECRETS
# =========================================================

def get_secret(key, default=""):
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default


GITHUB_TOKEN = get_secret("GITHUB_TOKEN")
ADMIN_PASSWORD = get_secret("ADMIN_PASSWORD")


# =========================================================
# GITHUB DATA STORAGE
# =========================================================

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

        return json.loads(content)

    except Exception:
        st.warning(
            f"Could not load {filename}. "
            "Showing the default content instead."
        )
        return DEFAULT_DATA[section]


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

        content = base64.b64encode(
            json.dumps(data, indent=4, ensure_ascii=False).encode("utf-8")
        ).decode("utf-8")

        payload = {
            "message": f"Update {filename} from portfolio admin",
            "content": content,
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


# =========================================================
# LOAD PORTFOLIO DATA
# =========================================================

projects = load_data("projects")
skills = load_data("skills")
certifications = load_data("certifications")

if not isinstance(projects, list):
    projects = []

if not isinstance(skills, list):
    skills = []

if not isinstance(certifications, list):
    certifications = []


# =========================================================
# CLASSY BLUE AND WHITE DESIGN
# =========================================================

st.markdown("""
<style>

/* Main page */
.stApp {
    background: #f5f8fd;
    color: #142b4a;
    font-family: 'Inter', 'Segoe UI', sans-serif;
}

.block-container {
    max-width: 1180px;
    padding-top: 1.5rem;
    padding-bottom: 4rem;
}

/* Hide Streamlit branding */
#MainMenu, footer {
    visibility: hidden;
}

/* Navigation */
div[data-testid="stRadio"] > div {
    gap: 10px;
}

div[data-testid="stRadio"] label {
    background: white;
    border: 1px solid #e1eaf5;
    padding: 9px 15px;
    border-radius: 12px;
    color: #18385d;
}

/* Hero */
.hero {
    background: linear-gradient(120deg, #102d50, #174c82, #2878b9);
    border-radius: 25px;
    padding: 55px 45px;
    color: white;
    position: relative;
    overflow: hidden;
    margin: 15px 0 30px 0;
    box-shadow: 0 15px 40px rgba(19, 60, 105, 0.16);
}

.hero:after {
    content: "";
    position: absolute;
    width: 270px;
    height: 270px;
    right: -65px;
    top: -95px;
    border-radius: 50%;
    border: 35px solid rgba(255,255,255,0.08);
}

.hero h1 {
    color: white !important;
    font-size: 43px !important;
    font-weight: 750 !important;
    line-height: 1.15;
    margin-bottom: 12px;
}

.hero p {
    color: #dcecff !important;
    font-size: 17px;
    line-height: 1.8;
    max-width: 700px;
}

.eyebrow {
    color: #a9d5ff;
    font-size: 12px;
    letter-spacing: 3px;
    text-transform: uppercase;
    font-weight: 700;
    margin-bottom: 14px;
}

/* Section headings */
.section-heading {
    color: #163657;
    font-size: 27px;
    font-weight: 750;
    margin: 30px 0 8px 0;
}

.section-subtitle {
    color: #71839a;
    font-size: 14px;
    margin-bottom: 22px;
}

/* Cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border: 1px solid #e4edf7;
    border-radius: 17px;
    box-shadow: 0 5px 18px rgba(30, 67, 105, 0.04);
}

/* Metrics */
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e2ebf6;
    border-radius: 16px;
    padding: 17px;
}

div[data-testid="stMetricLabel"] {
    color: #73869d;
}

div[data-testid="stMetricValue"] {
    color: #174c82;
}

/* Buttons */
.stButton button {
    background: #174c82;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 9px 20px;
    font-weight: 650;
    transition: 0.2s;
}

.stButton button:hover {
    background: #2878b9;
    color: white;
    border: none;
}

/* Inputs */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background: white;
    border-radius: 10px;
    border-color: #dce7f3;
}

/* Skill tags */
.skill-tag {
    display: inline-block;
    background: #e8f2fc;
    color: #174c82;
    border: 1px solid #d3e5f8;
    border-radius: 9px;
    padding: 9px 14px;
    margin: 5px 5px 5px 0;
    font-size: 13px;
    font-weight: 650;
}

/* Project icon */
.project-icon {
    background: #eaf3fc;
    color: #174c82;
    width: 43px;
    height: 43px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 13px;
    font-size: 20px;
    margin-bottom: 12px;
}

/* Footer */
.footer {
    border-top: 1px solid #dfe8f2;
    text-align: center;
    color: #8393a6;
    padding-top: 25px;
    margin-top: 55px;
    font-size: 12px;
}

/* Links */
a {
    color: #2472b2 !important;
    font-weight: 600;
    text-decoration: none;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# NAVIGATION
# =========================================================

st.markdown("""
<div style="display:flex; align-items:center; justify-content:space-between;">
    <div style="font-size:22px; font-weight:800; color:#163657;">
        ◈ THE NYAKIO LAB
    </div>
    <div style="font-size:12px; color:#71839a; letter-spacing:2px;">
        DATA · TECHNOLOGY · INTELLIGENCE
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


# =========================================================
# HOME
# =========================================================

if page == "Home":

    st.markdown("""
    <div class="hero">
        <div class="eyebrow">MATHEMATICS • DATA • ARTIFICIAL INTELLIGENCE</div>
        <h1>Turning Data Into<br>Meaningful Insights.</h1>
        <p>
            Hello, I'm Nyakio Kariuki. I explore the intersection of
            mathematics, technology and data to solve problems,
            discover patterns and create intelligent solutions.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">A little about my work</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">A growing journey in data and technology.</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric("Projects", len(projects))

    with c2:
        st.metric("Technical Skills", len(skills))

    with c3:
        st.metric("Credentials", len(certifications))

    st.write("")

    left, right = st.columns([1.2, 0.8])

    with left:
        with st.container(border=True):
            st.markdown("### My approach")
            st.write(
                "I combine analytical thinking, programming and "
                "visualisation to turn complex information into "
                "clear and useful insights."
            )
            st.write(
                "My interests include data analytics, statistical "
                "modelling, machine learning and artificial intelligence."
            )

    with right:
        with st.container(border=True):
            st.markdown("### Areas of interest")
            st.write("◈ Data Analytics")
            st.write("◈ Machine Learning")
            st.write("◈ Artificial Intelligence")
            st.write("◈ Statistical Analysis")
            st.write("◈ Data Visualisation")

    st.markdown(
        '<div class="section-heading">Featured projects</div>',
        unsafe_allow_html=True
    )

    if projects:
        cols = st.columns(2)

        for i, project in enumerate(projects[:4]):
            with cols[i % 2]:
                with st.container(border=True):
                    st.markdown("#### ◈ " + str(project.get("title", "Untitled")))
                    st.caption(project.get("category", "Project"))
                    st.write(project.get("description", ""))
                    st.caption("Tools: " + project.get("tools", "Not specified"))
                    st.caption("Status: " + project.get("status", "In Progress"))

                    if project.get("github"):
                        st.markdown(
                            f"[View on GitHub]({project['github']})"
                        )
    else:
        st.info("Projects will appear here as they are added.")

    st.markdown(
        '<div class="footer">THE NYAKIO LAB · DATA & AI PORTFOLIO</div>',
        unsafe_allow_html=True
    )


# =========================================================
# PROJECTS
# =========================================================


[
  {
    "title": "Swahili & Sheng Review Analyzer",
    "category": "Natural Language Processing",
    "description": "An NLP sentiment and issue analyzer for Kenyan e-commerce reviews written in English, Swahili and Sheng.",
    "tools": "NLP · Sentiment Analysis · Multilingual Text",
    "status": "Completed",
    "github": "https://github.com/portfolionyakio/swahili-sheng-review-analyzer",
    "demo": "",
    "report": ""
  },
  {
    "title": "Kenya E-commerce Analytics",
    "category": "Data Engineering & Analytics",
    "description": "An automated analytics pipeline exploring consumer behaviour, regional revenue trends and M-Pesa payment efficiencies in the Kenyan retail market.",
    "tools": "Python · Data Engineering · Analytics",
    "status": "Completed",
    "github": "https://github.com/portfolionyakio/Kenya-e-commerce-analytics-",
    "demo": "",
    "report": ""
  },
  {
    "title": "M-Pesa Expense Analyzer",
    "category": "Financial Data Analytics",
    "description": "Extracts transaction IDs, amounts, recipients, dates and transaction costs from M-Pesa messages, then categorises spending into useful expense groups.",
    "tools": "Python · Transaction Extraction · Expense Categorisation",
    "status": "Completed",
    "github": "https://github.com/portfolionyakio/mpesa-expense-analyzer",
    "demo": "",
    "report": ""
  },
  {
    "title": "Main Character App",
    "category": "Other Builds",
    "description": "A personal lifestyle dashboard for mood tracking, journaling, goals, outfit planning, photo memories and daily affirmations.",
    "tools": "Python · Streamlit · SQLite",
    "status": "Completed",
    "github": "https://github.com/portfolionyakio/main-character-app",
    "demo": "",
    "report": ""
  }
]


# =========================================================
# SKILLS
# =========================================================

elif page == "Skills":

    st.markdown(
        '<div class="section-heading">Technical Skills</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="section-subtitle">Tools and capabilities I am developing.</div>',
        unsafe_allow_html=True
    )

    categories = {
        "Programming & Data": [
            "Python", "SQL", "Data Analysis", "Pandas"
        ],
        "Visualisation": [
            "Power BI", "Data Visualisation"
        ],
        "Analytical Foundations": [
            "Mathematics", "Statistics", "Problem Solving"
        ],
        "Emerging Technologies": [
            "Machine Learning", "Artificial Intelligence"
        ]
    }

    if skills:
        st.markdown("#### My toolkit")

        for skill in skills:
            if isinstance(skill, dict):
                skill_name = skill.get("name", "")
            else:
                skill_name = str(skill)

            if skill_name:
                st.markdown(
                    f'<span class="skill-tag">{html.escape(skill_name)}</span>',
                    unsafe_allow_html=True
                )
    else:
        st.info("Skills will appear here as they are added.")


# =========================================================
# EDUCATION
# =========================================================

elif page == "Education":

    st.markdown(
        '<div class="section-heading">Education & Learning</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):
        st.markdown("### Mathematics and Computer Science")
        st.caption("Kenya Methodist University")
        st.write(
            "Academic foundation in mathematics, computing, "
            "analytical reasoning and problem solving."
        )

    st.markdown("### Professional Development")

    if certifications:
        for cert in certifications:
            if isinstance(cert, dict):
                name = cert.get("name", "Untitled")
                provider = cert.get("provider", "")
                status = cert.get("status", "")
            else:
                name = str(cert)
                provider = ""
                status = ""

            with st.container(border=True):
                st.markdown("#### " + name)
                if provider:
                    st.caption(provider)
                if status:
                    st.write("Status: " + status)


# =========================================================
# ABOUT ME
# =========================================================

elif page == "About Me":

    st.markdown(
        '<div class="section-heading">About Me</div>',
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
            "I enjoy using analytical thinking and technology to "
            "understand complex problems, uncover patterns and "
            "communicate insights."
        )

        st.write(
            "I am continuously developing my skills through "
            "professional learning, practical projects and exploration "
            "of emerging technologies."
        )

        st.write(
            "My long-term goal is to contribute to meaningful "
            "data-driven solutions and grow within the data and AI field."
        )


# =========================================================
# CONTACT
# =========================================================


elif page == "Contact":

    st.markdown(
        """<div class="section-heading">Let's Connect</div>""",
        unsafe_allow_html=True
    )

    st.write(
        "Interested in data, technology, collaboration or opportunities? "
        "I'd be happy to connect."
    )

    with st.container(border=True):
        st.markdown("### Nyakio Kariuki")
        st.write("✉️ nyakiookariuki@gmail.com")

        st.markdown(
            "[GitHub – Nyakio](https://github.com/nyakiookariuki)"
        )

        st.markdown(
            "[GitHub – Portfolio](https://github.com/portfolionyakio)"
        )

        st.markdown(
            "[Email me](mailto:nyakiookariuki@gmail.com)"
        )



# =========================================================
# ADMIN DASHBOARD
# =========================================================

elif page == "Admin":

    st.markdown(
        '<div class="section-heading">Portfolio Admin</div>',
        unsafe_allow_html=True
    )
    st.caption("Manage your portfolio content from one place.")

    if "admin_authenticated" not in st.session_state:
        st.session_state.admin_authenticated = False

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

            if st.button("Login"):
                if password == ADMIN_PASSWORD:
                    st.session_state.admin_authenticated = True
                    st.rerun()
                else:
                    st.error("Incorrect password.")

    else:

        if st.button("Logout"):
            st.session_state.admin_authenticated = False
            st.rerun()

        tab1, tab2, tab3 = st.tabs([
            "Projects",
            "Skills",
            "Certifications"
        ])

        # -------------------------------------------------
        # PROJECT MANAGEMENT
        # -------------------------------------------------

        with tab1:

            st.markdown("### Add a new project")

            with st.form("add_project_form"):
                title = st.text_input("Project title")
                category = st.text_input("Category")
                description = st.text_area("Project description")
                tools = st.text_input("Tools and technologies")
                status = st.selectbox(
                    "Project status",
                    ["Completed", "In Progress", "Planned"]
                )
                github = st.text_input("GitHub link")
                demo = st.text_input("Live demo link")

                add_project = st.form_submit_button("Add project")

            if add_project:
                if title.strip():
                    projects.append({
                        "title": title.strip(),
                        "category": category.strip(),
                        "description": description.strip(),
                        "tools": tools.strip(),
                        "status": status,
                        "github": github.strip(),
                        "demo": demo.strip()
                    })

                    if save_data("projects", projects):
                        st.success("Project added successfully.")
                        st.rerun()
                else:
                    st.warning("Please enter a project title.")

            st.divider()
            st.markdown("### Edit or delete a project")

            if projects:
                project_names = [
                    p.get("title", "Untitled") for p in projects
                ]

                selected_project = st.selectbox(
                    "Select project",
                    range(len(projects)),
                    format_func=lambda i: project_names[i]
                )

                current = projects[selected_project]

                with st.form("edit_project_form"):
                    new_title = st.text_input(
                        "Title",
                        value=current.get("title", "")
                    )
                    new_category = st.text_input(
                        "Category",
                        value=current.get("category", "")
                    )
                    new_description = st.text_area(
                        "Description",
                        value=current.get("description", "")
                    )
                    new_tools = st.text_input(
                        "Tools",
                        value=current.get("tools", "")
                    )
                    new_status = st.selectbox(
                        "Status",
                        ["Completed", "In Progress", "Planned"],
                        index=(
                            ["Completed", "In Progress", "Planned"].index(
                                current.get("status", "In Progress")
                            )
                            if current.get("status") in
                            ["Completed", "In Progress", "Planned"]
                            else 1
                        )
                    )
                    new_github = st.text_input(
                        "GitHub URL",
                        value=current.get("github", "")
                    )
                    new_demo = st.text_input(
                        "Demo URL",
                        value=current.get("demo", "")
                    )

                    update_project = st.form_submit_button("Save changes")

                if update_project:
                    projects[selected_project] = {
                        "title": new_title.strip(),
                        "category": new_category.strip(),
                        "description": new_description.strip(),
                        "tools": new_tools.strip(),
                        "status": new_status,
                        "github": new_github.strip(),
                        "demo": new_demo.strip()
                    }

                    if save_data("projects", projects):
                        st.success("Project updated.")
                        st.rerun()

                if st.button("Delete selected project"):
                    projects.pop(selected_project)

                    if save_data("projects", projects):
                        st.success("Project deleted.")
                        st.rerun()
            else:
                st.info("No projects to edit yet.")

        # -------------------------------------------------
        # SKILL MANAGEMENT
        # -------------------------------------------------

        with tab2:

            st.markdown("### Add a skill")

            with st.form("add_skill_form"):
                new_skill = st.text_input("Skill name")
                add_skill = st.form_submit_button("Add skill")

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
                    "Select skill",
                    range(len(skills)),
                    format_func=lambda i: skill_names[i]
                )

                old_skill = skill_names[selected_skill]

                with st.form("edit_skill_form"):
                    edited_skill = st.text_input(
                        "Skill name",
                        value=old_skill
                    )
                    update_skill = st.form_submit_button("Update skill")

                if update_skill:
                    if edited_skill.strip():
                        skills[selected_skill] = edited_skill.strip()

                        if save_data("skills", skills):
                            st.success("Skill updated.")
                            st.rerun()

                if st.button("Delete selected skill"):
                    skills.pop(selected_skill)

                    if save_data("skills", skills):
                        st.success("Skill deleted.")
                        st.rerun()
            else:
                st.info("No skills added yet.")

        # -------------------------------------------------
        # CERTIFICATION MANAGEMENT
        # -------------------------------------------------

        with tab3:

            st.markdown("### Add a certification or course")

            with st.form("add_cert_form"):
                cert_name = st.text_input("Name")
                cert_provider = st.text_input("Provider")
                cert_status = st.selectbox(
                    "Status",
                    ["Completed", "In Progress", "Coursework"]
                )

                add_cert = st.form_submit_button("Add credential")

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
                    st.warning("Enter a name.")

            st.divider()
            st.markdown("### Edit or delete a credential")

            if certifications:
                cert_names = [
                    c.get("name", "Untitled") if isinstance(c, dict)
                    else str(c)
                    for c in certifications
                ]

                selected_cert = st.selectbox(
                    "Select credential",
                    range(len(certifications)),
                    format_func=lambda i: cert_names[i]
                )

                current_cert = certifications[selected_cert]

                if not isinstance(current_cert, dict):
                    current_cert = {
                        "name": str(current_cert),
                        "provider": "",
                        "status": "Completed"
                    }

                statuses = ["Completed", "In Progress", "Coursework"]

                with st.form("edit_cert_form"):
                    edited_name = st.text_input(
                        "Name",
                        value=current_cert.get("name", "")
                    )
                    edited_provider = st.text_input(
                        "Provider",
                        value=current_cert.get("provider", "")
                    )
                    current_status = current_cert.get("status", "Completed")

                    edited_status = st.selectbox(
                        "Status",
                        statuses,
                        index=(
                            statuses.index(current_status)
                            if current_status in statuses else 0
                        )
                    )

                    update_cert = st.form_submit_button("Save changes")

                if update_cert:
                    certifications[selected_cert] = {
                        "name": edited_name.strip(),
                        "provider": edited_provider.strip(),
                        "status": edited_status
                    }

                    if save_data("certifications", certifications):
                        st.success("Credential updated.")
                        st.rerun()

                if st.button("Delete selected credential"):
                    certifications.pop(selected_cert)

                    if save_data("certifications", certifications):
                        st.success("Credential deleted.")
                        st.rerun()
            else:
                st.info("No credentials added yet.")


# =========================================================
# END
# =========================================================
