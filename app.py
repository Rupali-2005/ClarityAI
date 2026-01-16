# app.py — ClarityAI MVP v1 (Frozen)
import requests
import streamlit as st
import pandas as pd
import plotly.express as px
from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential
from azure.ai.translation.text import TextTranslationClient
from azure.ai.translation.text import TextTranslationClient

# ------------------ Azure Clients ------------------

# Azure Language
AZURE_LANGUAGE_KEY = st.secrets.get("AZURE_LANGUAGE_KEY", "")
AZURE_LANGUAGE_ENDPOINT = st.secrets.get("AZURE_LANGUAGE_ENDPOINT", "")
# ------------------ Azure Translator Client (SECOND AI SERVICE) ------------------
AZURE_TRANSLATOR_KEY = st.secrets.get("AZURE_TRANSLATOR_KEY", "")
AZURE_TRANSLATOR_ENDPOINT = st.secrets.get("AZURE_TRANSLATOR_ENDPOINT", "")
AZURE_TRANSLATOR_REGION = st.secrets.get("AZURE_TRANSLATOR_REGION", "")

def authenticate_translator():
    if not AZURE_TRANSLATOR_KEY or not AZURE_TRANSLATOR_ENDPOINT:
        return None
    return TextTranslationClient(
        endpoint=AZURE_TRANSLATOR_ENDPOINT,
        credential=AzureKeyCredential(AZURE_TRANSLATOR_KEY),
        region=AZURE_TRANSLATOR_REGION
    )

translator = authenticate_translator()
def authenticate_language_client():
    if not AZURE_LANGUAGE_KEY or not AZURE_LANGUAGE_ENDPOINT:
        return None
    return TextAnalyticsClient(
        endpoint=AZURE_LANGUAGE_ENDPOINT,
        credential=AzureKeyCredential(AZURE_LANGUAGE_KEY)
    )

language_client = authenticate_language_client()

# Azure Translator
AZURE_TRANSLATOR_KEY = st.secrets.get("AZURE_TRANSLATOR_KEY", "")
AZURE_TRANSLATOR_ENDPOINT = st.secrets.get("AZURE_TRANSLATOR_ENDPOINT", "")
AZURE_TRANSLATOR_REGION = st.secrets.get("AZURE_TRANSLATOR_REGION", "")

def authenticate_translator_client():
    if not AZURE_TRANSLATOR_KEY or not AZURE_TRANSLATOR_ENDPOINT:
        return None
    return TextTranslationClient(
        endpoint=AZURE_TRANSLATOR_ENDPOINT,
        credential=AzureKeyCredential(AZURE_TRANSLATOR_KEY),
        region=AZURE_TRANSLATOR_REGION
    )

translator_client = authenticate_translator_client()

# ------------------ Translation Helper ------------------

def t(text: str) -> str:
    """Translate visible text based on selected language."""
    target_lang = st.session_state.get("language", "en")
    if target_lang == "en" or not translator_client:
        return text
    try:
        result = translator_client.translate(
            content=[text],
            to=[target_lang]
        )
        return result[0].translations[0].text
    except:
        return text

# ------------------ Page Config ------------------
st.set_page_config(
    page_title="ClarityAI",
    page_icon="🌙",
    layout="wide"
)

# ------------------ Styling ------------------
st.markdown("""
<style>
[data-testid="stAppViewContainer"] {
    background: linear-gradient(160deg, #FAF3E0, #F7EAD9);
    color: #3E2723;
}
.stButton>button {
    background-color: #8D6E63;
    color: #FAF3E0;
    font-weight: bold;
}
input, textarea, select {
    background-color: #FFF8E1 !important;
    color: #3E2723;
}
.ai-float {
    position: fixed;
    bottom: 20px;
    right: 20px;
    z-index: 100;
}
.ai-icon {
    width: 60px;
    height: 60px;
    border-radius: 50%;
    background: #8D6E63;
    color: #FAF3E0;
    text-align: center;
    line-height: 60px;
    font-size: 28px;
    margin-bottom: 8px;
}
.ai-moon { background: #B0BEC5; }
</style>
""", unsafe_allow_html=True)

# ------------------ Session State ------------------
defaults = {
    "page": "landing",
    "profile": {},
    "skills": {},
    "ai_mode": None,
    "chat": [],
    "language": "en"
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ------------------ Top Right Controls ------------------
colA, colB, colC, colD = st.columns([0.55, 0.15, 0.15, 0.15])

with colB:
    st.session_state.language = st.selectbox(
        "🌐 Language",
        ["en", "hi"],
        format_func=lambda x: "English" if x == "en" else "हिंदी"
    )

with colC:
    if st.button("⚙️ Settings"):
        st.session_state.page = "settings"

with colD:
    if st.button("♿ Accessibility"):
        st.session_state.page = "accessibility"

# ------------------ Floating AI Icons ------------------
st.markdown("""
<div class="ai-float">
  <div class="ai-icon">🌞</div>
  <div class="ai-icon ai-moon">🌙</div>
</div>
""", unsafe_allow_html=True)

# ------------------ Pages ------------------

def landing():
    st.title(t("ClarityAI"))
    st.subheader(t("Your personal AI mentor for navigating uncertainty in college and early career"))
    st.write(t(
        "ClarityAI helps students think clearly, plan intentionally, and feel supported "
        "during moments of confusion, transition, and growth."
    ))
    if st.button(t("Start My Clarity Journey")):
        st.session_state.page = "profile"

def profile():
    st.header(t("Profile Setup"))

    degree = st.selectbox(t("Degree Program"), [
        "B.Tech / B.E.", "B.Sc", "BCA", "BA", "B.Com", "Diploma", "Other"
    ])

    branch = st.selectbox(t("Branch / Major"), [
        "Computer Science", "AI / Data Science", "IT",
        "Electronics", "Mechanical / Civil",
        "Business / Management", "Undecided"
    ])

    interests = st.multiselect(t("Your Interests"), [
        "Software Development", "AI / ML", "Data Analytics",
        "Business / Entrepreneurship", "Design / UX",
        "Research", "Public Speaking", "Finance"
    ])

    skills = st.multiselect(t("Your Current Skills"), [
        "Python", "C / C++", "Java", "JavaScript", "SQL",
        "Machine Learning Basics", "Cloud Basics",
        "Git / GitHub", "Communication", "Problem Solving"
    ])

    for s in skills:
        st.session_state.skills[s] = st.selectbox(
            t(f"{s} proficiency"),
            ["Beginner", "Basic", "Intermediate", "Advanced", "Proficient"],
            key=f"lvl_{s}"
        )

    concern = st.text_area(
        t("What is your biggest concern right now?"),
        placeholder=t("Example: I'm unsure which path to focus on.")
    )

    st.session_state.profile = {
        "degree": degree,
        "branch": branch,
        "interests": interests,
        "concern": concern
    }

    # -------- Azure Language AI --------
    if language_client:
        try:
            st.markdown(f"### {t('AI Insight (Microsoft Azure)')}")
            if concern:
                sentiment = language_client.analyze_sentiment([concern])[0]
                phrases = language_client.extract_key_phrases([concern])[0].key_phrases

                st.write(t(f"Sentiment: {sentiment.sentiment.capitalize()}"))
                st.write(t(f"Key Themes: {', '.join(phrases)}"))
            else:
                st.info(t("No concern provided — AI support remains available."))
        except:
            st.warning(t("Azure AI connected but temporarily unavailable."))

    if st.button(t("Generate My Dashboard")):
        st.session_state.page = "dashboard"

    # -------- Azure AI Translator (SECOND MICROSOFT AI SERVICE) --------
    if translator and concern:
        try:
            translation = translator.translate(
                content=[concern],
                to=["hi"]
            )
            translated_text = translation[0].translations[0].text
            st.markdown("### Multilingual Insight (Azure AI Translator)")
            st.write(f"**Hindi Translation:** {translated_text}")
            st.caption("Powered by Microsoft Azure AI Translator.")
        except Exception:
            st.warning("Azure Translator connected but unavailable.")

def dashboard():
    st.sidebar.header(t("Dashboard Panels"))
    panel = st.sidebar.radio("", [
        t("Future Path Simulation"),
        t("Step-by-Step Roadmap"),
        t("Skill Growth Map"),
        t("Personalized Message")
    ])

    st.header(panel)
    st.info(t("This section is powered by Microsoft AI services and will evolve in future versions."))

    st.markdown("---")
    st.markdown(f"### {t('Dual-Mode AI Mentor')}")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("🌞 " + t("Reasoning Mentor")):
            st.session_state.ai_mode = "Reasoning"
    with c2:
        if st.button("🌙 " + t("Support Mentor")):
            st.session_state.ai_mode = "Support"

    if st.session_state.ai_mode:
        msg = st.text_input(t("Ask the mentor:"))
        if msg:
            st.session_state.chat.append(f"You: {msg}")
            st.session_state.chat.append(
                t(f"AI ({st.session_state.ai_mode}): This is a guided MVP response.")
            )
        st.text_area(t("Conversation"), "\n".join(st.session_state.chat), height=150)

def settings():
    st.header(t("Settings"))
    st.write(t("Profile management and preferences (MVP)."))
    if st.button(t("← Back")):
        st.session_state.page = "landing"

def accessibility():
    st.header(t("Accessibility"))
    st.write(t("High contrast, larger text, and reduced motion are only conceptual and will be implemented in later phases."))
    if st.button(t("← Back")):
        st.session_state.page = "landing"

# ------------------ Router ------------------
if st.session_state.page == "landing":
    landing()
elif st.session_state.page == "profile":
    profile()
elif st.session_state.page == "dashboard":
    dashboard()
elif st.session_state.page == "settings":
    settings()
elif st.session_state.page == "accessibility":
    accessibility()