
import copy
import html
import json

import pandas as pd
import requests
import streamlit as st

import importlib
import core.llm_service
importlib.reload(core.llm_service)
from core.llm_service import ask_assistant, get_api_key, DEFAULT_GEMINI_MODEL


# ============================================================
# CAMPUSCONNECT — VIBRANT AURORA
# Main Streamlit application
# ============================================================

st.set_page_config(
    page_title="CampusConnect | AI Team Formation",
    page_icon="🌈",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# DESIGN SYSTEM
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;450;500;550;600;650;700&family=Manrope:wght@400;500;550;600;650;700&display=swap');

:root {
    --violet: #5B5FEF;
    --violet-dark: #4549D8;
    --purple: #A77BF3;
    --teal: #13BFA6;
    --coral: #FF718B;
    --yellow: #FFB547;
    --sky: #4299F5;
    --background: #F7F8FF;
    --surface: #FFFFFF;
    --text: #1E2238;
    --muted: #333854;
    --placeholder: #4E5578;
    --border: #DDE0F0;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    font-weight: 400;
}

.stApp {
    background: var(--background);
    color: var(--text);
    font-weight: 400;
}

.block-container {
    max-width: 1500px;
    padding-top: 1.7rem;
    padding-bottom: 3rem;
}

/* Typography & Universal High Contrast */

.stApp,
.stApp p,
.stApp span,
.stApp div,
.stApp li,
.stApp label,
.stApp .stMarkdown,
.stApp .stMarkdown p,
.stApp .stMarkdown li,
.stApp .stMarkdown span,
.stApp .stText {
    color: var(--text) !important;
    font-weight: 400;
}

.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4,
.stApp h5,
.stApp h6 {
    font-family: 'Manrope', sans-serif !important;
    color: var(--text) !important;
    letter-spacing: -0.4px;
}

.stApp h1 {
    font-weight: 650 !important;
}

.stApp h2,
.stApp h3 {
    font-weight: 600 !important;
}

.stApp h4,
.stApp h5,
.stApp h6 {
    font-weight: 550 !important;
}

/* Streamlit Built-in Metrics (Fix white-on-white text in dark mode) */

[data-testid="stMetric"],
[data-testid="stMetric"] * {
    color: var(--text) !important;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p,
[data-testid="stMetricLabel"] span,
[data-testid="stMetricLabel"] * {
    color: var(--muted) !important;
    font-weight: 600 !important;
    font-size: 13px !important;
}

[data-testid="stMetricValue"],
[data-testid="stMetricValue"] div,
[data-testid="stMetricValue"] * {
    color: var(--text) !important;
    font-size: 26px !important;
    font-weight: 700 !important;
    font-family: 'Manrope', sans-serif !important;
}

/* Form labels */

.stApp [data-testid="stWidgetLabel"],
.stApp [data-testid="stWidgetLabel"] p,
.stApp [data-testid="stWidgetLabel"] label,
.stApp .stTextInput label,
.stApp .stTextArea label,
.stApp .stNumberInput label,
.stApp .stSelectbox label,
.stApp .stMultiSelect label,
.stApp .stDateInput label,
.stApp .stTimeInput label,
.stApp .stFileUploader label,
.stApp .stRadio label,
.stApp .stCheckbox label,
.stApp .stSlider label {
    color: var(--text) !important;
    font-weight: 500 !important;
    opacity: 1 !important;
}

/* ============================================================
   INPUT FIELDS — READABILITY FIX
   White background + dark typed text + grey placeholders
   ============================================================ */

.stApp [data-testid="stTextInput"] [data-baseweb="input"] > div,
.stApp [data-testid="stTextArea"] [data-baseweb="textarea"] > div,
.stApp [data-testid="stNumberInput"] [data-baseweb="input"] > div,
.stApp [data-baseweb="input"] > div,
.stApp [data-baseweb="textarea"] > div {
    background-color: #FFFFFF !important;
    border: 1px solid #D9DBEA !important;
    border-radius: 10px !important;
}

/* Actual entered text */

.stApp [data-testid="stTextInput"] input,
.stApp [data-testid="stTextArea"] textarea,
.stApp [data-testid="stNumberInput"] input,
.stApp [data-baseweb="input"] input,
.stApp [data-baseweb="textarea"] textarea {
    background-color: #FFFFFF !important;
    color: var(--text) !important;
    -webkit-text-fill-color: var(--text) !important;
    caret-color: #5B5FEF !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 400 !important;
    opacity: 1 !important;
}

/* Placeholder text */

.stApp input::placeholder,
.stApp textarea::placeholder,
.stApp [data-baseweb="input"] input::placeholder,
.stApp [data-baseweb="textarea"] textarea::placeholder {
    color: var(--placeholder) !important;
    -webkit-text-fill-color: var(--placeholder) !important;
    opacity: 1 !important;
    font-weight: 400 !important;
}

.stApp input::-webkit-input-placeholder,
.stApp textarea::-webkit-input-placeholder {
    color: var(--placeholder) !important;
    -webkit-text-fill-color: var(--placeholder) !important;
    opacity: 1 !important;
}

.stApp input::-moz-placeholder,
.stApp textarea::-moz-placeholder {
    color: var(--placeholder) !important;
    opacity: 1 !important;
}

/* Focus state */

.stApp [data-testid="stTextInput"] [data-baseweb="input"]:focus-within > div,
.stApp [data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within > div,
.stApp [data-testid="stNumberInput"] [data-baseweb="input"]:focus-within > div,
.stApp [data-baseweb="input"]:focus-within > div,
.stApp [data-baseweb="textarea"]:focus-within > div {
    border-color: #5B5FEF !important;
    box-shadow: 0 0 0 1px #5B5FEF !important;
}

/* Select and multiselect controls */

.stApp [data-baseweb="select"] [role="combobox"],
.stApp [data-baseweb="select"] [role="combobox"] *,
.stApp [data-baseweb="select"] input {
    color: var(--text) !important;
    -webkit-text-fill-color: var(--text) !important;
    font-weight: 400 !important;
}

.stApp [data-baseweb="select"] [data-testid="stMarkdownContainer"],
.stApp [data-baseweb="select"] [data-testid="stMarkdownContainer"] * {
    color: var(--text) !important;
}

.stApp [data-baseweb="popover"] [role="listbox"],
.stApp [role="listbox"] {
    background: #FFFFFF !important;
}

.stApp [role="listbox"] [role="option"] {
    color: var(--text) !important;
    background: #FFFFFF !important;
    font-weight: 400 !important;
}

.stApp [role="listbox"] [role="option"]:hover {
    background: #F0EFFF !important;
    color: var(--violet-dark) !important;
}

/* Secondary text */

.stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stCaptionContainer"] p,
.stApp .stCaption {
    color: var(--muted) !important;
    font-weight: 400 !important;
}

.stApp strong,
.stApp b {
    font-weight: 600;
}

/* Tables */

.stApp [data-testid="stDataFrame"],
.stApp [data-testid="stDataEditor"] {
    color: var(--text) !important;
    font-weight: 400 !important;
}

/* Expanders */

[data-testid="stExpander"] {
    border: 1px solid var(--border) !important;
    border-radius: 14px !important;
    background: #FFFFFF !important;
}

.stApp [data-testid="stExpander"] summary,
.stApp [data-testid="stExpander"] summary p,
.stApp [data-testid="stExpander"] summary span,
.stApp [data-testid="stExpander"] summary svg {
    color: var(--text) !important;
    fill: var(--text) !important;
    font-weight: 600 !important;
    font-size: 15px !important;
}

[data-testid="stExpander"] [data-testid="stExpanderDetails"],
[data-testid="stExpander"] [data-testid="stExpanderDetails"] * {
    color: var(--text) !important;
}

/* Chat Messages (Page 8 AI Assistant) */
[data-testid="stChatMessage"] {
    background: #FFFFFF !important;
    border: 1px solid #DDE0F0 !important;
    border-radius: 15px !important;
    padding: 14px 18px !important;
    margin-bottom: 12px !important;
}

[data-testid="stChatMessage"] [data-testid="stChatMessageContent"],
[data-testid="stChatMessage"] [data-testid="stChatMessageContent"] p,
[data-testid="stChatMessage"] [data-testid="stChatMessageContent"] li,
[data-testid="stChatMessage"] [data-testid="stChatMessageContent"] span,
[data-testid="stChatMessage"] [data-testid="stChatMessageContent"] strong {
    color: var(--text) !important;
    line-height: 1.6 !important;
}

[data-testid="stChatMessage"] code {
    background: #EEF2FF !important;
    color: #4338CA !important;
    padding: 3px 6px !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
}

/* Alerts and Callouts */
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] p,
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] span {
    color: var(--text) !important;
    font-weight: 500 !important;
}

/* Avoid excessive boldness */

.stApp [style*="font-weight:800"],
.stApp [style*="font-weight: 800"],
.stApp [style*="font-weight:700"],
.stApp [style*="font-weight: 700"] {
    font-weight: 600 !important;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid var(--border);
}

section[data-testid="stSidebar"] > div {
    padding-top: 1.5rem;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label {
    border-radius: 12px;
    padding: 8px 10px;
    background: transparent !important;
    transition: background 0.2s ease, color 0.2s ease;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label p,
section[data-testid="stSidebar"] [data-testid="stRadio"] label span {
    color: var(--text) !important;
    font-weight: 450 !important;
    opacity: 1 !important;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #F0EFFF !important;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover p,
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover span {
    color: var(--violet) !important;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background: #EAE9FF !important;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p,
section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) span {
    color: var(--violet-dark) !important;
    font-weight: 600 !important;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label {
    color: var(--text);
}

/* Buttons */

.stButton > button {
    border: none;
    border-radius: 11px;
    min-height: 42px;
    font-weight: 500 !important;
    font-family: 'DM Sans', sans-serif !important;
    background: linear-gradient(115deg, #5B5FEF, #8171F5);
    color: white !important;
    box-shadow: 0 5px 15px rgba(91,95,239,0.18);
    transition: all 0.25s ease;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 9px 22px rgba(91,95,239,0.25);
    color: white !important;
}

.stButton > button:active {
    transform: scale(0.98);
}

/* Input shape and focus */

.stTextInput input,
.stTextArea textarea,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"] {
    border-radius: 10px;
}

/* File uploader */

[data-testid="stFileUploader"] {
    background: #F0EFFF;
    border: 1px dashed #AAA5FA;
    border-radius: 15px;
    padding: 12px;
}

/* Data editor */

[data-testid="stDataFrame"],
[data-testid="stDataEditor"] {
    border-radius: 12px;
    overflow: hidden;
}

/* Animations */

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(15px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes softFloat {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-5px); }
}

@keyframes gradientMove {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.65; }
}

.fade-up {
    animation: fadeUp 0.55s ease both;
}

/* Brand */

.brand {
    display: flex;
    align-items: center;
    gap: 11px;
    padding: 5px 0 20px 0;
}

.brand-icon {
    width: 43px;
    height: 43px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-size: 23px;
    background: linear-gradient(135deg, #5B5FEF, #A77BF3, #FF718B);
    background-size: 200% 200%;
    animation: gradientMove 6s ease infinite;
    box-shadow: 0 5px 14px rgba(91,95,239,0.25);
}

.brand-name {
    font-size: 19px;
    font-weight: 600;
    color: var(--text);
    line-height: 1.2;
}

.brand-subtitle {
    color: var(--placeholder);
    font-size: 11px;
    margin-top: 3px;
    font-weight: 400;
}

/* Hero */

.hero {
    position: relative;
    overflow: hidden;
    border-radius: 23px;
    padding: 31px;
    color: white;
    background: linear-gradient(115deg, #5B5FEF 0%, #8171F5 48%, #A77BF3 100%);
    background-size: 200% 200%;
    animation: gradientMove 12s ease infinite;
    box-shadow: 0 12px 30px rgba(91,95,239,0.16);
}

.hero h1 {
    color: white !important;
    font-size: clamp(28px, 4vw, 43px);
    line-height: 1.15;
    margin-bottom: 10px;
    font-weight: 650 !important;
}

.hero p {
    color: rgba(255,255,255,0.88) !important;
    font-size: 15px;
    max-width: 570px;
    font-weight: 400;
}

.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,0.19);
    border: 1px solid rgba(255,255,255,0.24);
    border-radius: 30px;
    padding: 6px 12px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1px;
    margin-bottom: 17px;
}

/* KPI cards */

.kpi-card {
    background: white;
    border: 1px solid var(--border);
    border-radius: 17px;
    padding: 19px;
    min-height: 132px;
    transition: all 0.25s ease;
    animation: fadeUp 0.5s ease both;
}

.kpi-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 12px 26px rgba(46,49,100,0.08);
}

.kpi-icon {
    width: 39px;
    height: 39px;
    display: flex;
    justify-content: center;
    align-items: center;
    border-radius: 12px;
    font-size: 19px;
    margin-bottom: 12px;
}

.kpi-value {
    font-family: 'Manrope', sans-serif;
    font-size: 27px;
    font-weight: 650;
    color: var(--text);
}

.kpi-label {
    color: var(--placeholder);
    font-size: 12px;
    font-weight: 500;
    margin-top: 3px;
}

/* Generic panels */

.panel {
    background: white;
    border: 1px solid var(--border);
    border-radius: 17px;
    padding: 21px;
    margin-bottom: 14px;
    transition: box-shadow 0.2s ease;
}

.panel:hover {
    box-shadow: 0 8px 22px rgba(46,49,100,0.045);
}

/* Team cards */

.team-card {
    background: white;
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 19px;
    margin-bottom: 13px;
    transition: all 0.25s ease;
    animation: fadeUp 0.5s ease both;
}

.team-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 24px rgba(46,49,100,0.07);
}

.team-heading {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 12px;
}

.team-title {
    font-size: 17px;
    font-weight: 600;
    color: var(--text);
}

.score-pill {
    border-radius: 30px;
    background: #E5F8F3;
    color: #139B81;
    font-size: 12px;
    font-weight: 600;
    padding: 7px 12px;
}

/* Agent cards */

.agent-card {
    padding: 17px;
    border-radius: 15px;
    min-height: 130px;
    transition: all 0.25s ease;
}

.agent-card:hover {
    transform: translateY(-4px);
}

.agent-icon {
    font-size: 24px;
    margin-bottom: 9px;
}

.agent-title {
    font-size: 14px;
    font-weight: 600;
}

.agent-description {
    font-size: 11px;
    margin-top: 5px;
    opacity: 0.78;
    font-weight: 400;
}

/* Section labels */

.section-label {
    font-size: 11px;
    color: var(--muted);
    font-weight: 600;
    letter-spacing: 1.1px;
    margin-bottom: 8px;
}

.muted {
    color: var(--muted);
}

.status-dot {
    display: inline-block;
    height: 8px;
    width: 8px;
    border-radius: 50%;
    background: var(--teal);
    margin-right: 6px;
    animation: pulse 2s infinite;
}

/* Progress */

.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #5B5FEF, #13BFA6);
}

/* Expanders */

[data-testid="stExpander"] {
    border: 1px solid var(--border);
    border-radius: 12px;
    background: white;
}

/* Footer */

.footer {
    text-align: center;
    color: var(--muted);
    font-size: 11px;
    padding: 24px 0 8px 0;
    font-weight: 400;
}

/* Responsive */

@media (max-width: 768px) {
    .hero { padding: 23px; }
    .block-container { padding-top: 1rem; }
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# SESSION STATE
# ============================================================

DEFAULTS = {
    "students": [],
    "project": {},
    "result": None,
    "saved_project_id": None,
    "max_team_size": 5,
    "max_iterations": 100,
    "lambda_value": 0.5,
    "reviewed_teams": None,
    "original_review_teams": None,
    "review_evaluation": None,
    "lecturer_review_id": None,
    "lecturer_review_status": None,
    "review_notes": "",
    "api_url": "http://127.0.0.1:8000",
    "api_connected": False,
    "csv_export_data": None,
    "gemini_messages": [],
    "gemini_api_key": "",
    "student_dataframe": None,
    "uploaded_csv_signature": None,
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = copy.deepcopy(value)


# ============================================================
# GENERAL HELPERS
# ============================================================

def safe_text(value, default=""):
    if value is None:
        return default

    try:
        if pd.isna(value):
            return default
    except (TypeError, ValueError):
        pass

    return str(value).strip()


def safe_int(value, default=0):
    """Convert a value to an integer without failing on NaN or pd.NA."""
    try:
        if value is None or pd.isna(value):
            return default
        return int(float(value))
    except (TypeError, ValueError, OverflowError):
        return default


def parse_list(value):
    """Convert CSV text or an existing list into a Python list."""

    if isinstance(value, list):
        return value

    if isinstance(value, tuple):
        return list(value)

    if value is None:
        return []

    try:
        if pd.isna(value):
            return []
    except (TypeError, ValueError):
        pass

    text = str(value).strip()

    if not text:
        return []

    try:
        parsed = json.loads(text)
        if isinstance(parsed, list):
            return parsed
    except (json.JSONDecodeError, TypeError):
        pass

    return [
        item.strip()
        for item in text.replace(";", ",").split(",")
        if item.strip()
    ]


def parse_dict(value):
    if isinstance(value, dict):
        return value

    if value is None:
        return {}

    try:
        if pd.isna(value):
            return {}
    except (TypeError, ValueError):
        pass

    try:
        result = json.loads(str(value))
        return result if isinstance(result, dict) else {}
    except (json.JSONDecodeError, TypeError):
        return {}


def api_request(method, endpoint, payload=None, timeout=90):
    """Send a request to the existing FastAPI backend."""

    base_url = st.session_state.api_url.rstrip("/")
    url = base_url + endpoint

    try:
        response = requests.request(
            method=method,
            url=url,
            json=payload,
            timeout=timeout
        )

        try:
            data = response.json()
        except ValueError:
            data = {"detail": response.text}

        if not response.ok:
            detail = data.get("detail", data)
            raise RuntimeError(str(detail))

        return data

    except requests.exceptions.ConnectionError as error:
        raise RuntimeError(
            "Cannot connect to the CampusConnect API. "
            "Please check that FastAPI is running on port 8000."
        ) from error

    except requests.exceptions.Timeout as error:
        raise RuntimeError(
            "The API request timed out. Please try again."
        ) from error


def get_teams(result):
    """Extract generated teams from the CampusConnect API response."""

    if not isinstance(result, dict):
        return []

    team_keys = (
        "teams",
        "formed_teams",
        "team_allocations",
        "team_results"
    )

    # First check the current response level.
    for key in team_keys:
        teams = result.get(key)

        if isinstance(teams, list) and teams:
            return teams

    # Then check nested API and agent response structures.
    nested_keys = (
        "team_formation_agent",
        "result",
        "data",
        "output"
    )

    for key in nested_keys:
        nested = result.get(key)

        if isinstance(nested, dict):
            teams = get_teams(nested)

            if teams:
                return teams

    return []


def reset_lecturer_review_state():
    st.session_state.reviewed_teams = None
    st.session_state.original_review_teams = None
    st.session_state.review_evaluation = None
    st.session_state.lecturer_review_id = None
    st.session_state.lecturer_review_status = None
    st.session_state.review_notes = ""


def make_project(
    title,
    description,
    essential_skills,
    preferred_skills,
    topics,
    required_hours,
    non_technical_skills
):
    return {
        "project_title": title.strip(),
        "title": title.strip(),
        "description": description.strip(),
        "essential_skills": parse_list(essential_skills),
        "preferred_skills": parse_list(preferred_skills),
        "project_topics": parse_list(topics),
        "required_weekly_hours": int(required_hours),
        "required_non_technical_skills": parse_list(
            non_technical_skills
        )
    }


def convert_student_dataframe(dataframe):
    """Convert edited CSV rows into API student dictionaries."""

    students = []

    weekdays = [
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"
    ]

    for _, row in dataframe.iterrows():
        student_id = safe_text(row.get("student_id"))
        name = safe_text(row.get("name"))

        if not student_id or not name:
            continue

        raw_availability = parse_dict(row.get("availability"))

        # Normalise weekday keys.
        availability = {}

        for day in weekdays:
            value = None

            for key, item in raw_availability.items():
                if str(key).strip().lower() == day.lower():
                    value = item
                    break

            if value is None:
                for column in dataframe.columns:
                    if str(column).strip().lower() == day.lower():
                        value = row.get(column)
                        break

            # Preserve supplied values so Agent 1 can validate them.
            if value is not None:
                availability[day] = value

        weekly_hours = safe_int(row.get("weekly_hours"), 0)

        student = {
            "student_id": student_id,
            "name": name,
            "technical_skills": parse_list(
                row.get("technical_skills")
            ),
            "non_technical_skills": parse_list(
                row.get("non_technical_skills")
            ),
            "interests": parse_list(row.get("interests")),
            "experience_level": safe_text(
                row.get("experience_level"), "Beginner"
            ),
            "preferred_role": safe_text(
                row.get("preferred_role")
            ),
            "preferred_topics": parse_list(
                row.get("preferred_topics")
            ),
            "availability": availability,
            "weekly_hours": weekly_hours
        }

        students.append(student)

    return students


def get_evaluation(result):
    """Find evaluation information in common API response structures."""

    if not isinstance(result, dict):
        return {}

    direct_keys = (
        "evaluation",
        "evaluation_results",
        "team_evaluation"
    )

    for key in direct_keys:
        value = result.get(key)

        if isinstance(value, dict) and value:
            return value

    # The explanation agent may contain the evaluation information.
    explanation = result.get("explanation_evaluation_agent")

    if isinstance(explanation, dict):
        return explanation

    # Check nested result structures.
    for key in ("result", "data", "output"):
        nested = result.get(key)

        if isinstance(nested, dict):
            evaluation = get_evaluation(nested)

            if evaluation:
                return evaluation

    return {}


def team_identifier(team, index=0):
    if isinstance(team, dict):
        return str(
            team.get("team_id")
            or team.get("id")
            or f"Team {index + 1}"
        )

    return f"Team {index + 1}"


def team_students(team):
    if not isinstance(team, dict):
        return []

    students = team.get("students")

    if isinstance(students, list) and students:
        return students

    student_ids = team.get("student_ids")

    if isinstance(student_ids, list):
        return student_ids

    return []


def student_identifier(student):
    if isinstance(student, dict):
        return str(
            student.get("student_id")
            or student.get("id")
            or ""
        )

    return str(student)


def metric_name(name):
    return str(name).replace("_", " ").title()


def get_team_score(team):
    if not isinstance(team, dict):
        return 0.0

    try:
        return float(team.get("overall_score", 0))
    except (ValueError, TypeError, AttributeError):
        return 0.0


def get_team_metrics(team):
    if not isinstance(team, dict):
        return {}

    metrics = team.get("metrics", {})

    return metrics if isinstance(metrics, dict) else {}


def get_project_title():
    return st.session_state.project.get(
        "project_title",
        st.session_state.project.get("title", "Untitled project")
    )


def render_brand():
    st.markdown("""
    <div class="brand">
        <div class="brand-icon">✦</div>
        <div>
            <div class="brand-name">CampusConnect</div>
            <div class="brand-subtitle">Intelligent team formation</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_header(title, subtitle, icon="✦"):
    st.markdown(f"""
    <div class="fade-up" style="margin-bottom:24px;">
        <div style="font-size:12px;color:#474E6F;
                    font-weight:600;letter-spacing:1.2px;">
            CAMPUSCONNECT WORKSPACE
        </div>
        <div style="display:flex;align-items:center;gap:12px;
                    margin-top:6px;">
            <div style="font-size:28px;">
                {html.escape(str(icon))}
            </div>
            <div>
                <h1 style="font-size:29px;margin:0;">
                    {html.escape(str(title))}
                </h1>
            </div>
        </div>
        <div style="color:#333854;font-size:14px;margin-top:6px;">
            {html.escape(str(subtitle))}
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_kpi(label, value, icon, background, icon_color):
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-icon"
             style="background:{background};color:{icon_color};">
            {icon}
        </div>
        <div class="kpi-value">{html.escape(str(value))}</div>
        <div class="kpi-label">{html.escape(str(label))}</div>
    </div>
    """, unsafe_allow_html=True)


def render_section_title(title, subtitle=None):
    st.markdown(
        f"<h3 style='font-size:18px;margin-bottom:3px;'>"
        f"{html.escape(str(title))}</h3>",
        unsafe_allow_html=True
    )

    if subtitle:
        st.caption(subtitle)


def render_empty_state(title, description, icon="✨"):
    st.markdown(f"""
    <div style="background:white;border:1px dashed #D9DAEC;
                border-radius:18px;padding:42px 20px;
                text-align:center;margin:15px 0;">
        <div style="font-size:37px;margin-bottom:12px;">{icon}</div>
        <div style="font-size:18px;font-weight:600;color:#252746;">
            {html.escape(str(title))}
        </div>
        <div style="font-size:13px;color:#333854;margin-top:7px;">
            {html.escape(str(description))}
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_team_card(team, index=0):
    if not isinstance(team, dict):
        st.warning(f"Team {index + 1} has an unexpected data format.")
        return

    team_id = team_identifier(team, index)
    students = team_students(team)
    score = get_team_score(team)
    metrics = get_team_metrics(team)

    names = []

    for student in students:
        if isinstance(student, dict):
            names.append(
                student.get("name")
                or student_identifier(student)
            )
        else:
            names.append(str(student))

    score_text = f"{score:.2f}%"

    names_html = "".join(
        f"<span style='display:inline-block;background:#EEF2FF;border:1px solid #C7D2FE;font-weight:600;"
        f"color:#312E81;border-radius:8px;padding:6px 9px;"
        f"font-size:11px;margin:3px;'>"
        f"{html.escape(str(name))}</span>"
        for name in names
    )

    st.markdown(f"""
    <div class="team-card">
        <div class="team-heading">
            <div class="team-title">
                👥 {html.escape(str(team_id))}
            </div>
            <div class="score-pill">{score_text}</div>
        </div>
        <div style="color:#333854;font-size:12px;margin-bottom:9px;">
            {len(students)} student(s)
        </div>
        <div>{names_html}</div>
    </div>
    """, unsafe_allow_html=True)

    if metrics:
        with st.expander(f"View {team_id} metrics"):
            for name, value in metrics.items():
                try:
                    number = float(value)
                    st.write(f"**{metric_name(name)}:** {number:.2f}")
                except (ValueError, TypeError):
                    st.write(f"**{metric_name(name)}:** {value}")


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

PAGES = [
    "Overview",
    "Student Management",
    "Project Configuration",
    "Team Formation",
    "Team Evaluation",
    "Lecturer Review",
    "Exports",
    "AI Assistant"
]

# Apply navigation requested by Overview buttons before
# creating the radio widget.

if "_navigate_to" in st.session_state:
    requested_page = st.session_state.pop("_navigate_to")

    if requested_page in PAGES:
        st.session_state["page_navigation"] = requested_page

if "page_navigation" not in st.session_state:
    st.session_state["page_navigation"] = "Overview"


with st.sidebar:
    render_brand()

    st.markdown(
        "<div class='section-label'>MAIN WORKSPACE</div>",
        unsafe_allow_html=True
    )

    page = st.radio(
        "Navigation",
        PAGES,
        key="page_navigation",
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.markdown(
        "<div class='section-label'>BACKEND CONNECTION</div>",
        unsafe_allow_html=True
    )

    st.session_state.api_url = st.text_input(
        "FastAPI address",
        value=st.session_state.api_url,
        key="api_url_input"
    )

    if st.button("Check API connection", use_container_width=True):
        try:
            api_request("GET", "/health", timeout=8)
            st.session_state.api_connected = True
            st.success("Backend connected")
        except Exception as error:
            st.session_state.api_connected = False
            st.error(str(error))

    if st.session_state.api_connected:
        st.markdown(
            "<span class='status-dot'></span>"
            "<span style='font-size:12px;color:#13A58B;"
            "font-weight:600;'>Backend connected</span>",
            unsafe_allow_html=True
        )
    else:
        st.caption("Backend connection not yet checked.")

    st.markdown("---")

    st.markdown("""
    <div style="background:#F1F0FF;border-radius:13px;
                padding:13px;margin-top:10px;">
        <div style="font-size:12px;font-weight:600;color:#1E1B4B;border:1px solid #C7D2FE;">
            ✨ CAMPUSCONNECT AI
        </div>
        <div style="font-size:11px;color:#333854;margin-top:5px;">
            Intelligent, explainable student team formation.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        "<div class='footer'>CampusConnect · MSc AI Project</div>",
        unsafe_allow_html=True
    )


# ============================================================
# PAGE 1 — OVERVIEW
# ============================================================

if page == "Overview":

    st.markdown("""
    <div class="hero fade-up">
        <div class="hero-tag">✦ YOUR AI-POWERED WORKSPACE</div>
        <h1>Build teams that<br>make great things happen.</h1>
        <p>
            Bring student skills, interests and experience together.
            Create balanced project teams with intelligent and
            explainable AI.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    teams = get_teams(st.session_state.result)

    students_count = len(st.session_state.students)
    teams_count = len(teams)

    scores = [
        get_team_score(team)
        for team in teams
        if get_team_score(team) > 0
    ]

    average_score = sum(scores) / len(scores) if scores else 0

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        render_kpi(
            "Student profiles", students_count, "👥",
            "#EAE9FF", "#5B5FEF"
        )

    with col2:
        render_kpi(
            "Project teams", teams_count, "🤝",
            "#DDF8F1", "#13A58F"
        )

    with col3:
        render_kpi(
            "Average team score",
            f"{average_score:.2f}%" if scores else "—",
            "📊", "#FFE8ED", "#E65D83"
        )

    with col4:
        render_kpi(
            "Project status",
            "Ready" if st.session_state.project else "Not set",
            "🚀", "#FFF2D9", "#DA982B"
        )

    st.write("")

    left, right = st.columns([1.45, 1])

    with left:
        render_section_title(
            "Your workspace",
            "Continue where you left off."
        )

        st.markdown("""
        <div class="panel">
            <div style="display:flex;gap:13px;align-items:center;">
                <div style="background:#EAE9FF;padding:13px;
                            border-radius:13px;font-size:23px;">
                    📚
                </div>
                <div>
                    <div style="font-weight:600;font-size:15px;">
                        Student profiles
                    </div>
                    <div style="font-size:12px;color:#333854;">
                        Import and manage student information
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Manage students →", use_container_width=True):
            st.session_state["_navigate_to"] = "Student Management"
            st.rerun()

        st.markdown("""
        <div class="panel">
            <div style="display:flex;gap:13px;align-items:center;">
                <div style="background:#DDF8F1;padding:13px;
                            border-radius:13px;font-size:23px;">
                    🎯
                </div>
                <div>
                    <div style="font-weight:600;font-size:15px;">
                        Project requirements
                    </div>
                    <div style="font-size:12px;color:#333854;">
                        Configure skills and project preferences
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Configure project →", use_container_width=True):
            st.session_state["_navigate_to"] = "Project Configuration"
            st.rerun()

        st.markdown("""
        <div class="panel">
            <div style="display:flex;gap:13px;align-items:center;">
                <div style="background:#FFE8ED;padding:13px;
                            border-radius:13px;font-size:23px;">
                    ✨
                </div>
                <div>
                    <div style="font-weight:600;font-size:15px;">
                        Intelligent team formation
                    </div>
                    <div style="font-size:12px;color:#333854;">
                        Generate and optimise balanced teams
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Create teams →", use_container_width=True):
            st.session_state["_navigate_to"] = "Team Formation"
            st.rerun()

    with right:
        render_section_title(
            "Meet your AI agents",
            "Each agent has a dedicated responsibility."
        )

        agents = [
            (
                "🧠", "Profile & Data Analysis",
                "Understand student skills and profiles.",
                "#EAE9FF", "#5554B7"
            ),
            (
                "🧩", "Team Formation",
                "Create balanced project teams.",
                "#DDF8F1", "#087B6D"
            ),
            (
                "💬", "Explanation & Evaluation",
                "Explain and evaluate team recommendations.",
                "#FFE8ED", "#C3446A"
            )
        ]

        for icon, title, description, bg, color in agents:
            st.markdown(f"""
            <div class="agent-card" style="background:{bg};
                         color:{color};margin-bottom:10px;">
                <div class="agent-icon">{icon}</div>
                <div class="agent-title">{title}</div>
                <div class="agent-description">{description}</div>
            </div>
            """, unsafe_allow_html=True)

    if teams:
        st.write("")
        render_section_title("Recently generated teams")

        for index, team in enumerate(teams[:3]):
            render_team_card(team, index)


# ============================================================
# PAGE 2 — STUDENT MANAGEMENT
# ============================================================

elif page == "Student Management":

    render_header(
        "Student Management",
        "Import, organise and validate student profiles.",
        "👥"
    )

    upload_col, info_col = st.columns([1.35, 1])

    with upload_col:
        st.markdown("""
        <div class="panel">
            <div style="font-weight:600;font-size:16px;">
                Upload student dataset
            </div>
            <div style="color:#333854;font-size:12px;margin-top:5px;">
                Import your student records using a CSV file.
            </div>
        </div>
        """, unsafe_allow_html=True)

        uploaded_file = st.file_uploader(
            "Choose a student CSV file",
            type=["csv"],
            key="student_csv_uploader"
        )

        if uploaded_file is not None:
            file_signature = (
                uploaded_file.name,
                uploaded_file.size
            )

            if file_signature != st.session_state.uploaded_csv_signature:
                try:
                    uploaded_file.seek(0)
                    dataframe = pd.read_csv(uploaded_file)

                    st.session_state.student_dataframe = dataframe
                    st.session_state.uploaded_csv_signature = file_signature

                    st.session_state.result = None
                    reset_lecturer_review_state()

                    st.success(
                        f"Loaded {len(dataframe)} student records."
                    )

                except Exception as error:
                    st.error(f"Unable to read CSV: {error}")

    with info_col:
        st.markdown("""
        <div class="panel">
            <div style="font-weight:600;font-size:16px;">
                Student information
            </div>
            <ul style="color:#333854;font-size:12px;
                       line-height:2;margin-top:10px;">
                <li>Student ID and name</li>
                <li>Technical and non-technical skills</li>
                <li>Interests and experience</li>
                <li>Preferred roles and topics</li>
                <li>Weekly availability</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    if st.session_state.student_dataframe is None:
        if st.session_state.students:
            dataframe = pd.DataFrame(st.session_state.students)
        else:
            dataframe = pd.DataFrame(columns=[
                "student_id",
                "name",
                "technical_skills",
                "non_technical_skills",
                "interests",
                "experience_level",
                "preferred_role",
                "preferred_topics",
                "availability",
                "weekly_hours"
            ])
    else:
        dataframe = st.session_state.student_dataframe.copy()

    st.write("")

    render_section_title(
        "Student records",
        "You can edit the table before saving student profiles."
    )

    edited_dataframe = st.data_editor(
        dataframe,
        use_container_width=True,
        num_rows="dynamic",
        hide_index=True,
        key="student_editor",
        column_config={
            "student_id": st.column_config.TextColumn(
                "Student ID", required=True
            ),
            "name": st.column_config.TextColumn(
                "Full name", required=True
            ),
            "experience_level": st.column_config.SelectboxColumn(
                "Experience",
                options=["Beginner", "Intermediate", "Advanced"]
            ),
            "weekly_hours": st.column_config.NumberColumn(
                "Weekly hours",
                min_value=0,
                max_value=168
            )
        }
    )

    st.session_state.student_dataframe = edited_dataframe.copy()

    if st.button("Save student profiles", type="primary"):
        try:
            students = convert_student_dataframe(edited_dataframe)

            if not students:
                st.error("Please add at least one valid student.")
            else:
                st.session_state.students = students
                st.session_state.student_dataframe = edited_dataframe.copy()
                st.session_state.result = None
                st.session_state.saved_project_id = None
                st.session_state.csv_export_data = None
                reset_lecturer_review_state()

                st.success(
                    f"Successfully saved {len(students)} student profiles."
                )

        except Exception as error:
            st.error(str(error))

    if st.session_state.students:
        st.info(
            f"{len(st.session_state.students)} student profiles "
            "are currently available in this session."
        )

        if st.button("Clear student profiles"):
            st.session_state.students = []
            st.session_state.student_dataframe = None
            st.session_state.uploaded_csv_signature = None
            st.session_state.result = None
            st.session_state.saved_project_id = None
            st.session_state.csv_export_data = None
            reset_lecturer_review_state()
            st.rerun()


# ============================================================
# PAGE 3 — PROJECT CONFIGURATION
# ============================================================

elif page == "Project Configuration":

    render_header(
        "Project Configuration",
        "Define the project requirements used by the AI agents.",
        "🎯"
    )

    current_project = st.session_state.project

    with st.form("project_configuration_form"):

        st.markdown("### Project information")

        project_title = st.text_input(
            "Project title",
            value=current_project.get(
                "project_title",
                current_project.get("title", "")
            ),
            placeholder="e.g. AI-Based Healthcare Assistant"
        )

        description = st.text_area(
            "Project description",
            value=current_project.get("description", ""),
            placeholder="Describe the project and its objectives...",
            height=120
        )

        st.markdown("### Skills and requirements")

        col1, col2 = st.columns(2)

        with col1:
            essential_skills = st.text_area(
                "Essential technical skills",
                value=", ".join(
                    parse_list(
                        current_project.get("essential_skills", [])
                    )
                ),
                placeholder="Python, Machine Learning, SQL"
            )

            preferred_skills = st.text_area(
                "Preferred technical skills",
                value=", ".join(
                    parse_list(
                        current_project.get("preferred_skills", [])
                    )
                ),
                placeholder="TensorFlow, Flask, Cloud"
            )

            topics = st.text_area(
                "Project topics",
                value=", ".join(
                    parse_list(
                        current_project.get("project_topics", [])
                    )
                ),
                placeholder="Healthcare, AI, Data Science"
            )

        with col2:
            non_technical = st.text_area(
                "Required non-technical skills",
                value=", ".join(
                    parse_list(
                        current_project.get(
                            "required_non_technical_skills", []
                        )
                    )
                ),
                placeholder="Communication, Leadership, Teamwork"
            )

            required_hours = st.number_input(
                "Required weekly hours",
                min_value=0,
                max_value=168,
                value=int(
                    current_project.get(
                        "required_weekly_hours", 5
                    ) or 5
                )
            )

            max_team_size = st.number_input(
                "Maximum students per team",
                min_value=2,
                max_value=20,
                value=int(st.session_state.max_team_size)
            )

        st.markdown("### Optimisation settings")

        col3, col4 = st.columns(2)

        with col3:
            max_iterations = st.number_input(
                "Maximum optimisation iterations",
                min_value=1,
                max_value=1000,
                value=int(st.session_state.max_iterations)
            )

        with col4:
            lambda_value = st.number_input(
                "Balance penalty (lambda)",
                min_value=0.0,
                max_value=10.0,
                value=float(st.session_state.lambda_value),
                step=0.1
            )

        submitted = st.form_submit_button(
            "Save project configuration",
            use_container_width=True
        )

        if submitted:

            if not project_title.strip():
                st.error("Please enter a project title.")

            elif not description.strip():
                st.error("Please enter a project description.")

            else:
                st.session_state.project = make_project(
                    project_title,
                    description,
                    essential_skills,
                    preferred_skills,
                    topics,
                    required_hours,
                    non_technical
                )

                st.session_state.max_team_size = int(max_team_size)
                st.session_state.max_iterations = int(max_iterations)
                st.session_state.lambda_value = float(lambda_value)

                st.session_state.result = None
                st.session_state.saved_project_id = None
                st.session_state.csv_export_data = None
                reset_lecturer_review_state()

                st.success("Project configuration saved successfully.")


# ============================================================
# PAGE 4 — TEAM FORMATION
# ============================================================

elif page == "Team Formation":

    render_header(
        "AI Team Formation",
        "Generate balanced student teams using the CampusConnect agents.",
        "✨"
    )

    students = st.session_state.students
    project = st.session_state.project

    ready_col1, ready_col2 = st.columns(2)

    with ready_col1:
        st.markdown(f"""
        <div class="panel">
            <div style="color:#333854;font-size:11px;
                        font-weight:600;">STUDENT PROFILES</div>
            <div style="font-size:27px;font-weight:600;
                        color:#5B5FEF;margin-top:5px;">
                {len(students)}
            </div>
            <div style="color:#333854;font-size:12px;">
                Students available for formation
            </div>
        </div>
        """, unsafe_allow_html=True)

    with ready_col2:
        project_name = get_project_title() if project else "Not configured"

        st.markdown(f"""
        <div class="panel">
            <div style="color:#333854;font-size:11px;
                        font-weight:600;">ACTIVE PROJECT</div>
            <div style="font-size:18px;font-weight:600;
                        color:#252746;margin-top:8px;">
                {html.escape(str(project_name))}
            </div>
            <div style="color:#333854;font-size:12px;">
                Project requirements
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="panel">
        <div style="font-weight:600;font-size:17px;">
            Formation pipeline
        </div>
        <div style="display:grid;
                    grid-template-columns:repeat(3,1fr);
                    gap:12px;margin-top:17px;">
            <div style="background:#EAE9FF;padding:15px;
                        border-radius:13px;color:#1E1B4B;border:1px solid #C7D2FE;">
                <div style="font-size:23px;">🧠</div>
                <b>01 · Analyse</b>
                <div style="font-size:11px;margin-top:5px;">
                    Student profile analysis
                </div>
            </div>
            <div style="background:#DDF8F1;padding:15px;
                        border-radius:13px;color:#064E3B;border:1px solid #A7F3D0;">
                <div style="font-size:23px;">🧩</div>
                <b>02 · Formation</b>
                <div style="font-size:11px;margin-top:5px;">
                    Greedy team formation
                </div>
            </div>
            <div style="background:#FFE8ED;padding:15px;
                        border-radius:13px;color:#831843;border:1px solid #FECDD3;">
                <div style="font-size:23px;">📊</div>
                <b>03 · Optimisation</b>
                <div style="font-size:11px;margin-top:5px;">
                    Best-improvement search
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    if st.button(
        "✨ Generate balanced teams",
        type="primary",
        use_container_width=True
    ):

        if not students:
            st.error("Please add student profiles first.")

        elif not project:
            st.error("Please configure the project first.")

        else:

            # Clear previous results so old teams cannot appear
            # as the result of a new formation attempt.
            st.session_state.result = None
            st.session_state.original_review_teams = []
            st.session_state.saved_project_id = None
            st.session_state.csv_export_data = None
            reset_lecturer_review_state()

            # Correctly build the payload inside the button's
            # valid-students-and-project branch.
            payload = {
                "students": students,
                "project": project,
                "max_team_size": st.session_state.max_team_size,
                "max_iterations": st.session_state.max_iterations,
                "lambda_value": st.session_state.lambda_value
            }

            try:
                with st.spinner(
                    "CampusConnect AI agents are forming and "
                    "optimising teams..."
                ):
                    result = api_request(
                        "POST",
                        "/api/v1/campusconnect/run",
                        payload,
                        timeout=180
                    )

                st.session_state.result = result

                generated_teams = get_teams(result)

                st.session_state.saved_project_id = (
                    result.get("project_id")
                    if isinstance(result, dict)
                    else None
                )

                if generated_teams:

                    st.session_state.original_review_teams = (
                        copy.deepcopy(generated_teams)
                    )

                    st.success(
                        f"Team formation completed successfully! "
                        f"{len(generated_teams)} teams generated."
                    )
                    st.balloons()

                else:
                    st.warning(
                        "The API responded, but no teams were found. "
                        "Please inspect the API response."
                    )

                    with st.expander("Inspect API response"):
                        st.json(result)

            except Exception as error:
                st.session_state.result = None
                st.session_state.original_review_teams = []
                st.session_state.saved_project_id = None

                st.error(f"Team formation failed: {error}")

    if st.session_state.result:

        generated_teams = get_teams(st.session_state.result)

        st.write("")

        render_section_title(
            "Formation results",
            f"{len(generated_teams)} teams generated."
        )

        if generated_teams:
            for index, team in enumerate(generated_teams):
                render_team_card(team, index)

        with st.expander("View complete API response"):
            st.json(st.session_state.result)


# ============================================================
# PAGE 5 — TEAM EVALUATION
# ============================================================

elif page == "Team Evaluation":

    render_header(
        "Team Evaluation",
        "Explore team performance, skill coverage and evaluation metrics.",
        "📊"
    )

    if not st.session_state.result:
        render_empty_state(
            "No evaluation available yet",
            "Generate teams first to see their evaluation results.",
            "📈"
        )

    else:
        teams = get_teams(st.session_state.result)
        evaluation = get_evaluation(st.session_state.result)

        if not teams:
            st.warning("No team information was returned by the API.")

        else:
            scores = [
                get_team_score(team)
                for team in teams
            ]

            average_score = sum(scores) / len(scores) if scores else 0

            c1, c2, c3 = st.columns(3)

            with c1:
                render_kpi(
                    "Teams evaluated", len(teams), "👥",
                    "#EAE9FF", "#5B5FEF"
                )

            with c2:
                render_kpi(
                    "Average score", f"{average_score:.2f}%",
                    "📊", "#DDF8F1", "#13A58F"
                )

            with c3:
                render_kpi(
                    "Highest score",
                    f"{max(scores):.2f}%" if scores else "—",
                    "🏆", "#FFF2D9", "#DA982B"
                )

            st.write("")
            header_col, toggle_col = st.columns([3, 1])
            with header_col:
                render_section_title("Team performance")
            with toggle_col:
                expand_all = st.checkbox("Expand all team details", value=True)

            explanation_agent_data = (
                st.session_state.result.get("explanation_evaluation_agent", {})
                if isinstance(st.session_state.result, dict)
                else {}
            )
            reports_by_team = {
                report.get("team_id"): report
                for report in explanation_agent_data.get("team_reports", [])
                if isinstance(report, dict) and report.get("team_id")
            }

            for index, team in enumerate(teams):

                if not isinstance(team, dict):
                    continue

                team_id = team_identifier(team, index)
                score = get_team_score(team)
                metrics = get_team_metrics(team)
                report = reports_by_team.get(team_id, {})

                with st.expander(
                    f"{team_id} · Overall score: {score:.2f}%",
                    expanded=expand_all
                ):

                    st.progress(max(0.0, min(score / 100, 1.0)))

                    st.markdown("**Evaluation metrics**")

                    if metrics:
                        metric_cols = st.columns(2)

                        for metric_index, (name, value) in enumerate(
                            metrics.items()
                        ):
                            with metric_cols[metric_index % 2]:
                                try:
                                    st.metric(
                                        metric_name(name),
                                        f"{float(value):.2f}%"
                                    )
                                except (ValueError, TypeError):
                                    st.write(
                                        f"**{metric_name(name)}:** {value}"
                                    )

                    st.markdown("**Team members**")

                    for student in team_students(team):
                        if isinstance(student, dict):
                            name = student.get("name", "Unknown")
                            student_id = student_identifier(student)
                            st.write(f"• {name} ({student_id})")
                        else:
                            st.write(f"• {student}")

                    # Detailed Evaluation from Explanation Agent
                    explanations = report.get("explanations") or team.get("explanations")
                    if explanations:
                        st.markdown("**AI Explanation & Analysis**")
                        if isinstance(explanations, list):
                            for exp in explanations:
                                st.write(f"• {exp}")
                        else:
                            st.write(str(explanations))

                    strengths = report.get("strengths") or team.get("strengths")
                    if strengths:
                        st.markdown("**Key Strengths**")
                        if isinstance(strengths, list):
                            for s in strengths:
                                desc = s.get("description") if isinstance(s, dict) else str(s)
                                st.write(f"✅ {desc}")
                        else:
                            st.write(str(strengths))

                    weaknesses = report.get("weaknesses") or team.get("weaknesses")
                    if weaknesses:
                        st.markdown("**Areas for Improvement**")
                        if isinstance(weaknesses, list):
                            for w in weaknesses:
                                desc = w.get("description") if isinstance(w, dict) else str(w)
                                st.write(f"⚠️ {desc}")
                        else:
                            st.write(str(weaknesses))

                    missing_skills = (
                        report.get("missing_skill_analysis", {}).get("missing_essential_skills")
                        if isinstance(report.get("missing_skill_analysis"), dict)
                        else team.get("missing_essential_skills")
                    )
                    if missing_skills:
                        st.markdown("**Missing Essential Skills**")
                        if isinstance(missing_skills, list):
                            for skill in missing_skills:
                                st.write(f"❌ {skill}")
                        else:
                            st.write(str(missing_skills))

                    recommendations = report.get("recommendations") or team.get("recommendations")
                    if recommendations:
                        st.markdown("**Actionable Recommendations**")
                        if isinstance(recommendations, list):
                            for rec in recommendations:
                                rec_text = rec.get("recommendation") if isinstance(rec, dict) else str(rec)
                                st.write(f"💡 {rec_text}")
                        else:
                            st.write(str(recommendations))

                    warnings = team.get("warnings")
                    if warnings:
                        st.markdown("**Warnings**")
                        if isinstance(warnings, list):
                            for warn in warnings:
                                st.warning(str(warn))
                        else:
                            st.warning(str(warnings))

            if evaluation:
                st.write("")
                with st.expander("Complete evaluation response"):
                    st.json(evaluation)


# ============================================================
# PAGE 6 — LECTURER REVIEW
# ============================================================

elif page == "Lecturer Review":

    render_header(
        "Lecturer Review",
        "Review, modify and approve AI-generated team allocations.",
        "📝"
    )

    original_teams = (
        st.session_state.original_review_teams
        or get_teams(st.session_state.result)
    )

    if not original_teams:
        render_empty_state(
            "No teams to review",
            "Generate teams first. Your original AI allocations "
            "will be available here.",
            "👥"
        )

    else:

        if st.session_state.reviewed_teams is None:
            st.session_state.reviewed_teams = copy.deepcopy(
                original_teams
            )

        current_teams = st.session_state.reviewed_teams

        status = st.session_state.lecturer_review_status or "Not submitted"

        status_colour = {
            "approved": "#DDF8F1",
            "rejected": "#FFE8ED",
            "draft": "#FFF2D9"
        }.get(status, "#EAE9FF")

        st.markdown(f"""
        <div style="background:{status_colour};
                    border-radius:13px;padding:15px 18px;
                    margin-bottom:18px;">
            <div style="font-weight:600;font-size:14px;">
                Review status: {html.escape(str(status).title())}
            </div>
            <div style="font-size:12px;color:#333854;margin-top:4px;">
                Original AI allocations are preserved separately.
            </div>
        </div>
        """, unsafe_allow_html=True)

        original_col, revised_col = st.columns(2)

        with original_col:
            render_section_title("Original AI allocations")

            for index, team in enumerate(original_teams):
                render_team_card(team, index)

        with revised_col:
            render_section_title("Current reviewed allocations")

            for index, team in enumerate(current_teams):
                render_team_card(team, index)

        st.markdown("---")

        st.info("💡 **Need Decision Support?** You can ask the **AI Assistant** (Page 8) to recommend optimal student swaps and explain the impact of proposed changes on role diversity and skill coverage.")

        render_section_title(
            "Move a student",
            "Select the student and destination team."
        )

        all_students = []

        for team_index, team in enumerate(current_teams):
            for student in team_students(team):
                all_students.append({
                    "student_id": student_identifier(student),
                    "name": (
                        student.get("name", student_identifier(student))
                        if isinstance(student, dict)
                        else str(student)
                    ),
                    "team_id": team_identifier(team, team_index)
                })

        team_ids = [
            team_identifier(team, index)
            for index, team in enumerate(current_teams)
        ]

        if all_students and len(team_ids) >= 2:

            with st.form("move_student_form"):

                student_options = {
                    f"{item['name']} ({item['student_id']}) — "
                    f"{item['team_id']}": item
                    for item in all_students
                }

                selected_student_label = st.selectbox(
                    "Student",
                    list(student_options.keys())
                )

                selected_student = student_options[
                    selected_student_label
                ]

                source_team = selected_student["team_id"]

                destination_options = [
                    team_id
                    for team_id in team_ids
                    if team_id != source_team
                ]

                if destination_options:
                    destination_team = st.selectbox(
                        "Move to team",
                        destination_options
                    )

                    move_submitted = st.form_submit_button(
                        "Move student",
                        use_container_width=True
                    )
                else:
                    destination_team = None
                    move_submitted = False
                    st.info("No alternative destination team is available.")

            if move_submitted and destination_team:

                if not st.session_state.project:
                    st.error("Project configuration is missing.")

                else:
                    payload = {
                        "teams": current_teams,
                        "project": st.session_state.project,
                        "student_id": selected_student["student_id"],
                        "source_team_id": source_team,
                        "destination_team_id": destination_team,
                        "max_team_size": st.session_state.max_team_size
                    }

                    try:
                        response = api_request(
                            "POST",
                            "/api/v1/lecturer-review/move-student",
                            payload
                        )

                        updated_teams = response.get(
                            "teams",
                            response.get("updated_teams")
                        )

                        if not updated_teams:
                            raise RuntimeError(
                                "The API did not return updated teams."
                            )

                        st.session_state.reviewed_teams = updated_teams

                        st.session_state.review_evaluation = (
                            response.get("evaluation")
                        )

                        st.session_state.lecturer_review_id = None
                        st.session_state.lecturer_review_status = None

                        st.success(
                            "Student moved and team evaluation recalculated."
                        )

                        st.rerun()

                    except Exception as error:
                        st.error(f"Unable to move student: {error}")

        elif not all_students:
            st.warning("No student records found in the teams.")

        else:
            st.info(
                "At least two teams are required to move a student "
                "between teams."
            )

        st.markdown("---")

        render_section_title("Lecturer review notes")

        st.session_state.review_notes = st.text_area(
            "Add review notes",
            value=st.session_state.review_notes,
            placeholder="Explain any changes made to the AI allocations...",
            height=90,
            key="lecturer_review_notes_input"
        )

        if st.button(
            "Save lecturer review",
            use_container_width=True
        ):

            project_id = st.session_state.saved_project_id

            review_evaluation = (
                st.session_state.review_evaluation
                or get_evaluation(st.session_state.result)
            )

            # Ensure review_evaluation has team_results if teams are available
            if (not review_evaluation or not review_evaluation.get("team_results")) and st.session_state.reviewed_teams:
                review_evaluation = {
                    "team_results": [
                        {
                            "team_id": t.get("team_id"),
                            "team_size": len(t.get("students", [])) if isinstance(t.get("students"), list) else 0,
                            "metrics": t.get("metrics", {}),
                            "overall_score": t.get("overall_score", 0.0)
                        }
                        for t in st.session_state.reviewed_teams
                        if isinstance(t, dict) and t.get("team_id")
                    ]
                }

            if not project_id:
                st.error(
                    "A saved project ID is required. "
                    "Please save your project results first from Exports."
                )

            elif not review_evaluation:
                st.error(
                    "No evaluation data is available. "
                    "Please check the team-formation API response."
                )

            else:
                payload = {
                    "project_id": project_id,
                    "original_teams": original_teams,
                    "reviewed_teams": st.session_state.reviewed_teams,
                    "evaluation": review_evaluation,
                    "review_notes": st.session_state.review_notes
                }

                try:
                    response = api_request(
                        "POST",
                        "/api/v1/lecturer-review/save",
                        payload
                    )

                    st.session_state.lecturer_review_id = (
                        response.get("review_id")
                    )

                    st.session_state.lecturer_review_status = (
                        response.get("status", "draft")
                    )

                    st.success(
                        f"Review saved. ID: "
                        f"{st.session_state.lecturer_review_id}"
                    )

                except Exception as error:
                    st.error(f"Unable to save review: {error}")

        review_id = st.session_state.lecturer_review_id

        if review_id:

            st.write("")
            render_section_title("Final decision")

            approve_col, reject_col = st.columns(2)

            with approve_col:
                if st.button(
                    "✓ Approve allocations",
                    use_container_width=True
                ):

                    try:
                        api_request(
                            "PATCH",
                            f"/api/v1/lecturer-review/{review_id}/status",
                            {"status": "approved"}
                        )

                        st.session_state.lecturer_review_status = "approved"
                        st.success(
                            "Lecturer allocations approved successfully."
                        )

                    except Exception as error:
                        st.error(str(error))

            with reject_col:
                if st.button(
                    "✕ Reject review",
                    use_container_width=True
                ):

                    try:
                        api_request(
                            "PATCH",
                            f"/api/v1/lecturer-review/{review_id}/status",
                            {"status": "rejected"}
                        )

                        st.session_state.lecturer_review_status = "rejected"
                        st.warning("Lecturer review rejected.")

                    except Exception as error:
                        st.error(str(error))


# ============================================================
# PAGE 7 — EXPORTS
# ============================================================

elif page == "Exports":

    render_header(
        "Exports & Reports",
        "Save project results and download your team allocations.",
        "📥"
    )

    result = st.session_state.result

    if not result:

        render_empty_state(
            "No project results available",
            "Generate teams before exporting results.",
            "📂"
        )

    else:

        teams = get_teams(result)

        st.markdown("""
        <div class="panel">
            <div style="font-size:17px;font-weight:600;">
                Project results
            </div>
            <div style="font-size:12px;color:#333854;margin-top:5px;">
                Save your original AI team formation results to the
                CampusConnect database.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Save results to database",
            type="primary",
            use_container_width=True
        ):

            # The backend expects both the project and the complete
            # Coordinator response, not just the extracted team list.
            payload = {
                "project": st.session_state.project,
                "result": result
            }

            try:
                response = api_request(
                    "POST",
                    "/api/v1/results/save",
                    payload
                )

                project_id = response.get("project_id")

                if project_id:
                    st.session_state.saved_project_id = project_id

                st.success("Project results saved successfully.")
                st.json(response)

            except Exception as error:
                st.error(f"Unable to save results: {error}")

        project_id = st.session_state.saved_project_id

        st.markdown("---")
        render_section_title("Download project CSV")

        if project_id:

            if st.button(
                "Prepare CSV download",
                use_container_width=True
            ):

                try:
                    response = requests.get(
                        st.session_state.api_url.rstrip("/")
                        + f"/api/v1/exports/projects/{project_id}/csv",
                        timeout=30
                    )

                    if response.ok:
                        st.session_state.csv_export_data = response.content
                        st.success("CSV file prepared.")
                    else:
                        st.error(response.text)

                except requests.RequestException as error:
                    st.error(str(error))

            if st.session_state.csv_export_data:
                st.download_button(
                    "⬇ Download team allocations",
                    data=st.session_state.csv_export_data,
                    file_name=f"campusconnect_project_{project_id}.csv",
                    mime="text/csv",
                    use_container_width=True
                )

        else:
            st.info(
                "Save your project results first to obtain a project ID."
            )

        st.markdown("---")
        render_section_title("Team summary")

        for index, team in enumerate(teams):
            render_team_card(team, index)


# ============================================================
# PAGE 8 — AI ASSISTANT
# ============================================================

elif page == "AI Assistant":

    render_header(
        "CampusConnect AI Assistant",
        "Ask questions about team formation, evaluation metrics, and student reallocation.",
        "✨"
    )

    st.markdown("""
    <div style="background:linear-gradient(120deg,#5B5FEF,#A77BF3);
                border-radius:20px;padding:25px;color:white;
                margin-bottom:20px;">
        <div style="font-size:12px;font-weight:600;
                    letter-spacing:1px;opacity:0.85;">
            YOUR INTELLIGENT PROJECT COMPANION
        </div>
        <div style="font-size:25px;font-weight:600;
                    margin-top:10px;">
            Ask. Understand. Improve.
        </div>
        <div style="font-size:13px;margin-top:8px;opacity:0.88;">
            AI-powered decision support for lecturers: explore team dynamics,
            diagnose score differences, and receive intelligent student reassignment advice.
        </div>
    </div>
    """, unsafe_allow_html=True)

    current_key = st.session_state.gemini_api_key or get_api_key()

    with st.expander("🔑 LLM Connection Settings", expanded=(not bool(current_key))):
        key_input = st.text_input(
            "Gemini API Key (or OpenAI key starting with sk-)",
            value=st.session_state.gemini_api_key,
            type="password",
            help="Get a free key from Google AI Studio at https://aistudio.google.com/"
        )
        if key_input != st.session_state.gemini_api_key:
            st.session_state.gemini_api_key = key_input
            current_key = key_input

        st.session_state.gemini_model_choice = st.selectbox(
            "Model Version",
            options=["gemini-2.5-flash", "gemini-flash-latest", "gemini-2.5-flash-lite", "gemini-2.5-pro", "gemini-3-flash-preview"],
            index=0,
            help="gemini-2.5-flash is the stable production model verified on your account."
        )

        if current_key:
            st.success(f"🟢 API key configured for {st.session_state.gemini_model_choice}! The AI Assistant is ready.")
        else:
            st.info("ℹ️ Enter your Gemini API key above to activate live AI reasoning. Get a free key at https://aistudio.google.com/.")

    # Suggested prompt chips
    st.markdown("**Suggested questions:**")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("📊 Why do some teams score 91.19% while others score 93.33%?", use_container_width=True):
            st.session_state.gemini_selected_prompt = "Why do some teams score 91.19% while others score 93.33%? Explain the specific metrics causing the difference."
        if st.button("👥 Recommend student swaps to balance leadership and roles", use_container_width=True):
            st.session_state.gemini_selected_prompt = "Recommend which students could be swapped between teams to improve role diversity and balance leadership."
    with c2:
        if st.button("⚠️ Identify teams with missing skills or potential risks", use_container_width=True):
            st.session_state.gemini_selected_prompt = "Analyze all formed teams and identify any teams missing essential skills, having availability risks, or lacking experience."
        if st.button("📝 Summarize overall team formation quality for the lecturer report", use_container_width=True):
            st.session_state.gemini_selected_prompt = "Provide an executive summary of the overall team formation quality suitable for a lecturer's final report."

    # Pop clicked prompt if any
    clicked_prompt = st.session_state.pop("gemini_selected_prompt", None)

    st.write("")

    # Display chat history
    for message in st.session_state.gemini_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    question = st.chat_input("Ask about your teams, scores or project...") or clicked_prompt

    if question:

        st.session_state.gemini_messages.append({
            "role": "user",
            "content": question
        })
        with st.chat_message("user"):
            st.markdown(question)

        current_key = st.session_state.gemini_api_key or get_api_key()

        if not current_key:
            error_msg = (
                "⚠️ **API Key Required**: Please enter your Gemini API key in the 'LLM Connection Settings' box above "
                "to activate the AI Assistant. You can generate a free key in 10 seconds at https://aistudio.google.com/."
            )
            st.session_state.gemini_messages.append({
                "role": "assistant",
                "content": error_msg
            })
            with st.chat_message("assistant"):
                st.markdown(error_msg)
        else:
            with st.chat_message("assistant"):
                with st.spinner("CampusConnect Assistant is reasoning over your teams..."):
                    try:
                        teams = get_teams(st.session_state.result)
                        chosen_model = st.session_state.get("gemini_model_choice", DEFAULT_GEMINI_MODEL)
                        response_text = ask_assistant(
                            messages=st.session_state.gemini_messages,
                            project=st.session_state.project,
                            result=st.session_state.result,
                            teams=teams,
                            api_key=current_key,
                            model=chosen_model
                        )
                        st.markdown(response_text)
                        st.session_state.gemini_messages.append({
                            "role": "assistant",
                            "content": response_text
                        })
                    except Exception as err:
                        err_text = f"❌ **Error calling LLM:** {err}"
                        st.error(err_text)
                        st.session_state.gemini_messages.append({
                            "role": "assistant",
                            "content": err_text
                        })

    if st.session_state.gemini_messages:
        st.write("")
        if st.button("🗑️ Clear conversation history"):
            st.session_state.gemini_messages = []
            st.rerun()


# ============================================================
# GLOBAL FOOTER
# ============================================================

st.markdown("""
<div class="footer">
    <div style="font-weight:600;color:#333854;">
        CampusConnect
    </div>
    <div style="margin-top:5px;">
        Explainable Multi-Agent System for Skills-Based
        Student Project-Team Formation
    </div>
    <div style="margin-top:5px;">
        MSc Artificial Intelligence · 2026
    </div>
</div>
""", unsafe_allow_html=True)
