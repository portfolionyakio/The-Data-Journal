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
