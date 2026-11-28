
import streamlit as st
import requests
import json
import base64

st.set_page_config(
    page_title="Nyakio Kariuki | Data Science & AI",
    page_icon="✦",
    layout="wide"
)

# =====================================
# CONFIGURATION
# =====================================

GITHUB_TOKEN = st.secrets.get("GITHUB_TOKEN", "")
GITHUB_OWNER = st.secrets.get("GITHUB_OWNER", "nyakiookariuki")
GITHUB_REPO = st.secrets.get("GITHUB_REPO", "data-science-ai-portfolio")
GITHUB_BRANCH = st.secrets.get("GITHUB_BRANCH", "main")
ADMIN_PASSWORD = st.secrets.get("ADMIN_PASSWORD", "")

API_URL = (
    f"https://api.github.com/repos/"
    f"{GITHUB_OWNER}/{GITHUB_REPO}/contents"
)

HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
}

# =====================================
# PROFILE
# =====================================

NAME = "Nyakio Kariuki"
EMAIL = "nyakiookariuki@gmail.com"
GITHUB = "https://github.com/nyakiookariuki"

# =====================================
# STYLING
# =====================================

st.markdown("""
<style>
@import url(
'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;600;700;800&display=swap'
);

.stApp {
    background: #f6f8f7;
    color: #17232f;
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3 {
    font-family: 'Manrope', sans-serif;
    color: #17232f;
}

[data-testid="stSidebar"] {
    background: #172a32;
}

[data-testid="stSidebar"] * {
    color: #eef5f2 !important;
}

.block-container {
    max-width: 1150px;
    padding-top: 2rem;
}

.hero {
    background: linear-gradient(120deg, #e3efea, #f5f8f6);
    border: 1px solid #dce8e2;
    border-radius: 24px;
    padding: 42px;
    margin-bottom: 24px;
}

.hero h1 {
    font-size: 3.4rem;
}

.hero p {
    color: #52616b;
    font-size: 1.05rem;
    line-height: 1.7;
}

.card {
    background: white;
    border: 1px solid #e4eae7;
    border-radius: 18px;
    padding: 23px;
    margin-bottom: 18px;
}

.card p {
    color: #667482;
    line-height: 1.7;
}

.eyebrow {
    color: #287c78;
    letter-spacing: 3px;
    font-size: 12px;
    font-weight: 700;
}

.tag {
    display: inline-block;
    background: #e4f0eb;
    color: #21665f;
    padding: 6px 12px;
    border-radius: 30px;
    margin: 4px;
    font-size: 12px;
}

.stButton button,
.stFormSubmitButton button {
    background: #287c78;
    color: white;
    border: none;
    border-radius: 30px;
    font-weight: 700;
}

.stButton button:hover {
    background: #1e625f;
    color: white;
}

a {
    color: #287c78 !important;
}
</style>
""", unsafe_allow_html=True)


# =====================================
# GITHUB DATABASE FUNCTIONS
# =====================================

def load_data(filename, default):

    if not GITHUB_TOKEN:
        return default

    response = requests.get(
        f"{API_URL}/{filename}",
        headers=HEADERS,
        params={"ref": GITHUB_BRANCH},
        timeout=20
    )

    if response.status_code == 404:
        return default

    response.raise_for_status()

    file_data = response.json()

    decoded = base64.b64decode(
        file_data["content"]
    ).decode("utf-8")

    return json.loads(decoded)


def save_data(filename, data):

    if not GITHUB_TOKEN:
        st.error("GitHub token is not configured.")
        return False

    file_url = f"{API_URL}/{filename}"

    existing = requests.get(
        file_url,
        headers=HEADERS,
        params={"ref": GITHUB_BRANCH},
        timeout=20
    )

    sha = None

    if existing.status_code == 200:
        sha = existing.json().get("sha")
    elif existing.status_code != 404:
        existing.raise_for_status()

    encoded = base64.b64encode(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False
        ).encode("utf-8")
    ).decode("utf-8")

    payload = {
        "message": f"Update portfolio: {filename}",
        "content": encoded,
        "branch": GITHUB_BRANCH
    }

    if sha:
        payload["sha"] = sha

    response = requests.put(
        file_url,
        headers=HEADERS,
        json=payload,
        timeout=20
    )

    response.raise_for_status()

    return True


def persist(filename, data):

    try:
        if save_data(filename, data):
            st.success("Changes saved successfully to GitHub!")
            st.rerun()

    except requests.RequestException as error:
        st.error(f"GitHub error: {error}")

    except Exception as error:
        st.error(f"Could not save changes: {error}")


# =====================================
# DEFAULT DATA
# =====================================

DEFAULT_PROJECTS = [
    {
        "title": "M-Pesa Transaction Analysis",
        "category": "Data Analytics",
        "status": "In Development",
        "description": "Analysis of synthetic mobile money transactions.",
        "tools": ["Python", "SQL", "Power BI"],
        "github": "",
        "demo": ""
    }
]

DEFAULT_SKILLS = [
    {"name": "Python", "category": "Programming"},
    {"name": "SQL", "category": "Data"},
    {"name": "Power BI", "category": "Business Intelligence"},
    {"name": "Pandas", "category": "Data"},
    {"name": "Statistics", "category": "Analytics"}
]

DEFAULT_CERTIFICATIONS = [
    {
        "name": "ALX Data Analytics",
        "provider": "ALX",
        "status": "Completed",
        "details": "Professional learning in data analytics."
    },
    {
        "name": "Power BI / PL-300 Preparation",
        "provider": "Udemy",
        "status": "In Progress",
        "details": "Power BI coursework and certification preparation."
    },
    {
        "name": "Practical SQL for Data Analysis",
        "provider": "Udemy",
        "status": "Coursework",
        "details": "SQL coursework."
    }
]

projects = load_data("projects.json", DEFAULT_PROJECTS)
skills = load_data("skills.json", DEFAULT_SKILLS)
certifications = load_data(
    "certifications.json",
    DEFAULT_CERTIFICATIONS
)

# =====================================
# SIDEBAR NAVIGATION
# =====================================

with st.sidebar:

    st.markdown("# ✦ Nyakio")
    st.markdown("DATA SCIENCE & AI")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Home",
            "Projects",
            "Skills",
            "Education",
            "About Me",
            "Contact",
            "Admin Dashboard"
        ]
    )

    st.divider()

    st.markdown(f"[GitHub Profile]({GITHUB})")
    st.caption("Kenya 🇰🇪")


# =====================================
# HOME PAGE
# =====================================

if page == "Home":

    st.markdown("""
    <div class="hero">
        <p class="eyebrow">DATA SCIENCE · ANALYTICS · AI</p>

        <h1>Turning Data Into<br>
        Meaningful Decisions.</h1>

        <p>
        Hello, I'm <b>Nyakio Kariuki</b>.
        I have an academic background in Mathematics
        and Computer Science and an interest in using
        data, statistics and technology to solve
        real-world problems.
        </p>

        <span class="tag">Python</span>
        <span class="tag">SQL</span>
        <span class="tag">Power BI</span>
        <span class="tag">Data Analytics</span>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    col1.metric("Projects", len(projects))
    col2.metric("Skills", len(skills))
    col3.metric("Credentials", len(certifications))

    st.markdown("## Featured Projects")

    if projects:

        columns = st.columns(2)

        for i, project in enumerate(projects[:4]):

            with columns[i % 2]:

                st.markdown(f"""
                <div class="card">
                    <p class="eyebrow">
                    {project.get('category', 'PROJECT')}
                    </p>

                    <h3>{project['title']}</h3>

                    <p>{project.get('description', '')}</p>

                    <p><b>{project.get('status', '')}</b></p>

                    {"".join(
                        f"<span class='tag'>{tool}</span>"
                        for tool in project.get("tools", [])
                    )}
                </div>
                """, unsafe_allow_html=True)

    else:
        st.info("Projects will appear here.")


# =====================================
# PROJECTS PAGE
# =====================================

elif page == "Projects":

    st.markdown("## Projects & Case Studies")

    for project in projects:

        st.markdown(f"""
        <div class="card">

            <p class="eyebrow">
            {project.get('category', 'PROJECT')}
            </p>

            <h3>{project['title']}</h3>

            <p>{project.get('description', '')}</p>

            <b>{project.get('status', '')}</b>

            <br><br>

            {"".join(
                f"<span class='tag'>{tool}</span>"
                for tool in project.get("tools", [])
            )}

        </div>
        """, unsafe_allow_html=True)

        if project.get("github"):
            st.markdown(
                f"[View GitHub Repository]({project['github']})"
            )

        if project.get("demo"):
            st.markdown(
                f"[View Live Demo]({project['demo']})"
            )


# =====================================
# SKILLS PAGE
# =====================================

elif page == "Skills":

    st.markdown("## Skills & Technologies")

    categories = {}

    for skill in skills:

        category = skill.get("category", "Other")

        categories.setdefault(category, []).append(
            skill["name"]
        )

    for category, names in categories.items():

        st.markdown(f"### {category}")

        st.markdown(
            " ".join(
                f"<span class='tag'>{name}</span>"
                for name in names
            ),
            unsafe_allow_html=True
        )


# =====================================
# EDUCATION PAGE
# =====================================

elif page == "Education":

    st.markdown("## Education & Credentials")

    st.markdown("""
    <div class="card">
        <p class="eyebrow">ACADEMIC EDUCATION</p>
        <h3>Bachelor of Mathematics and Computer Science</h3>
        <p>Kenya Methodist University</p>
    </div>
    """, unsafe_allow_html=True)

    for cert in certifications:

        st.markdown(f"""
        <div class="card">
            <p class="eyebrow">{cert.get('provider', '')}</p>
            <h3>{cert['name']}</h3>
            <p>{cert.get('details', '')}</p>
            <b>{cert.get('status', '')}</b>
        </div>
        """, unsafe_allow_html=True)


# =====================================
# ABOUT PAGE
# =====================================

elif page == "About Me":

    st.markdown("## About Me")

    st.markdown("""
    <div class="card">
        <h3>My Story</h3>

        <p>
        I am a Mathematics and Computer Science graduate
        interested in the intersection of data, technology
        and analytical problem-solving.
        </p>

        <p>
        My goal is to develop expertise in data analytics,
        business intelligence, machine learning and
        artificial intelligence.
        </p>
    </div>
    """, unsafe_allow_html=True)


# =====================================
# CONTACT PAGE
# =====================================

elif page == "Contact":

    st.markdown("## Let's Connect")

    st.markdown(f"""
    <div class="card">
        <h3>Contact Information</h3>

        <p>Email: {EMAIL}</p>

        <p>
        GitHub:
        <a href="{GITHUB}">{GITHUB}</a>
        </p>

        <p>Location: Kenya</p>
    </div>
    """, unsafe_allow_html=True)


# =====================================
# ADMIN DASHBOARD
# =====================================

elif page == "Admin Dashboard":

    st.markdown("## Private Admin Dashboard")

    if not ADMIN_PASSWORD:
        st.error("Admin password is not configured in Streamlit Secrets.")
        st.stop()

    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if not st.session_state.authenticated:

        with st.form("login"):

            password = st.text_input(
                "Enter admin password",
                type="password"
            )

            login = st.form_submit_button("Login")

            if login:

                if password == ADMIN_PASSWORD:

                    st.session_state.authenticated = True
                    st.rerun()

                else:
                    st.error("Incorrect password.")

        st.stop()

    st.success("Welcome, Nyakio!")

    if st.button("Logout"):

        st.session_state.authenticated = False
        st.rerun()

    tab1, tab2, tab3 = st.tabs(
        ["Projects", "Skills", "Certifications"]
    )

    # ---------------------------------
    # PROJECT MANAGEMENT
    # ---------------------------------

    with tab1:

        st.markdown("### Add a New Project")

        with st.form("add_project"):

            title = st.text_input("Project title")

            category = st.text_input(
                "Project category",
                value="Data Analytics"
            )

            status = st.selectbox(
                "Project status",
                ["In Development", "Completed", "Coming Soon"]
            )

            description = st.text_area(
                "Project description"
            )

            tools = st.text_input(
                "Tools (comma separated)"
            )

            github = st.text_input("GitHub URL")
            demo = st.text_input("Live demo URL")

            submitted = st.form_submit_button("Add Project")

            if submitted:

                if not title.strip():
                    st.error("Project title is required.")

                else:

                    new_project = {
                        "title": title.strip(),
                        "category": category,
                        "status": status,
                        "description": description,
                        "tools": [
                            x.strip()
                            for x in tools.split(",")
                            if x.strip()
                        ],
                        "github": github.strip(),
                        "demo": demo.strip()
                    }

                    projects.append(new_project)

                    persist("projects.json", projects)

        st.divider()

        st.markdown("### Edit or Delete Projects")

        if projects:

            project_names = [
                p["title"] for p in projects
            ]

            selected = st.selectbox(
                "Select project",
                project_names
            )

            project = next(
                p for p in projects
                if p["title"] == selected
            )

            with st.form("edit_project"):

                new_title = st.text_input(
                    "Title",
                    value=project["title"]
                )

                new_category = st.text_input(
                    "Category",
                    value=project.get("category", "")
                )

                new_status = st.selectbox(
                    "Status",
                    ["In Development", "Completed", "Coming Soon"],
                    index=[
                        "In Development",
                        "Completed",
                        "Coming Soon"
                    ].index(
                        project.get("status", "In Development")
                    )
                )

                new_description = st.text_area(
                    "Description",
                    value=project.get("description", "")
                )

                new_tools = st.text_input(
                    "Tools",
                    value=", ".join(project.get("tools", []))
                )

                new_github = st.text_input(
                    "GitHub URL",
                    value=project.get("github", "")
                )

                new_demo = st.text_input(
                    "Live demo URL",
                    value=project.get("demo", "")
                )

                update = st.form_submit_button("Update Project")

                if update:

                    project["title"] = new_title
                    project["category"] = new_category
                    project["status"] = new_status
                    project["description"] = new_description

                    project["tools"] = [
                        x.strip()
                        for x in new_tools.split(",")
                        if x.strip()
                    ]

                    project["github"] = new_github
                    project["demo"] = new_demo

                    persist("projects.json", projects)

            if st.button("Delete Selected Project"):

                remaining = [
                    p for p in projects
                    if p["title"] != selected
                ]

                persist("projects.json", remaining)

    # ---------------------------------
    # SKILL MANAGEMENT
    # ---------------------------------

    with tab2:

        st.markdown("### Add a New Skill")

        with st.form("add_skill"):

            skill_name = st.text_input("Skill name")
            skill_category = st.text_input(
                "Skill category",
                value="Technical"
            )

            add = st.form_submit_button("Add Skill")

            if add:

                if skill_name.strip():

                    skills.append({
                        "name": skill_name.strip(),
                        "category": skill_category.strip()
                    })

                    persist("skills.json", skills)

                else:
                    st.error("Enter a skill name.")

        st.divider()

        st.markdown("### Remove a Skill")

        if skills:

            selected_skill = st.selectbox(
                "Select skill",
                [s["name"] for s in skills]
            )

            if st.button("Remove Skill"):

                remaining = [
                    s for s in skills
                    if s["name"] != selected_skill
                ]

                persist("skills.json", remaining)

    # ---------------------------------
    # CERTIFICATION MANAGEMENT
    # ---------------------------------

    with tab3:

        st.markdown("### Add a Credential")

        with st.form("add_certification"):

            cert_name = st.text_input("Certification name")
            provider = st.text_input("Provider")

            cert_status = st.selectbox(
                "Status",
                ["Completed", "In Progress", "Coursework"]
            )

            details = st.text_area("Description")

            add_cert = st.form_submit_button(
                "Add Certification"
            )

            if add_cert:

                if cert_name.strip():

                    certifications.append({
                        "name": cert_name.strip(),
                        "provider": provider.strip(),
                        "status": cert_status,
                        "details": details
                    })

                    persist(
                        "certifications.json",
                        certifications
                    )

                else:
                    st.error("Enter a credential name.")

        st.divider()

        st.markdown("### Remove a Credential")

        if certifications:

            selected_cert = st.selectbox(
                "Select credential",
                [c["name"] for c in certifications]
            )

            if st.button("Remove Credential"):

                remaining = [
                    c for c in certifications
                    if c["name"] != selected_cert
                ]

                persist(
                    "certifications.json",
                    remaining
                )


# =====================================
# FOOTER
# =====================================

st.divider()

st.markdown(
    "<center>© 2026 Nyakio Kariuki | Data Science & AI</center>",
    unsafe_allow_html=True
)
