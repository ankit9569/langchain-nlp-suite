import html
import sqlite3
import time
from datetime import timedelta

import pandas as pd
import streamlit as st

from review import analyze_review, DB_PATH as REVIEW_DB
from news import classify_news, DB_PATH as NEWS_DB
from spam import classify_message, DB_PATH as SPAM_DB
from translator import translate_text, DB_PATH as TRANSLATOR_DB

# How long the result stays visible before it is removed from the UI
RESULT_VISIBLE_SECONDS = 5

st.set_page_config(
    page_title="LangChain AI Playground",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&family=Newsreader:opsz,wght@6..72,500;6..72,600;6..72,700&display=swap');

    :root {
        --ink: #12201e;
        --muted: #5a6f6a;
        --soft: #8aa39c;
        --panel: #ffffff;
        --panel-soft: #f4f8f6;
        --line: #d7e3de;
        --line-strong: #b9cdc6;
        --accent: #0e7c7b;
        --accent-deep: #0a5c5b;
        --accent-soft: #d8f1ef;
        --warm: #b65a1f;
        --warm-soft: #fff3e8;
        --ok: #187a4a;
        --ok-soft: #e4f6ec;
        --bad: #b42318;
        --bad-soft: #fdecea;
        --neutral: #6b5b3e;
        --neutral-soft: #f4efe4;
        --sidebar: #0d1816;
        --sidebar-elevated: #152422;
        --shadow-sm: 0 1px 2px rgba(18, 32, 30, 0.04);
        --shadow-md: 0 10px 30px rgba(18, 32, 30, 0.06);
    }

    html, body, [class*="css"] {
        font-family: "Instrument Sans", sans-serif;
        color: var(--ink);
    }

    .stApp {
        background:
            radial-gradient(ellipse 80% 50% at 8% -10%, #c5ebe7 0%, transparent 55%),
            radial-gradient(ellipse 55% 40% at 100% 0%, #f3e4d4 0%, transparent 45%),
            radial-gradient(circle at 70% 100%, #dceee9 0%, transparent 35%),
            linear-gradient(180deg, #eef5f2 0%, #f7faf8 40%, #eef3f1 100%);
    }

    #MainMenu, footer { visibility: hidden; }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"],
    button[kind="header"] {
        visibility: visible !important;
        display: flex !important;
        opacity: 1 !important;
        z-index: 999 !important;
    }

    [data-testid="stSidebarCollapsedControl"] button,
    [data-testid="collapsedControl"] button,
    button[kind="header"] {
        background: var(--sidebar) !important;
        color: #f5faf8 !important;
        border: none !important;
        border-radius: 12px !important;
        width: 2.5rem !important;
        height: 2.5rem !important;
        margin: 0.7rem 0.55rem !important;
        box-shadow: var(--shadow-md);
    }

    [data-testid="stSidebarCollapsedControl"] button:hover,
    [data-testid="collapsedControl"] button:hover,
    button[kind="header"]:hover {
        background: var(--accent) !important;
        color: #fff !important;
    }

    .block-container {
        padding-top: 1.75rem !important;
        padding-bottom: 3rem !important;
        padding-left: clamp(1.25rem, 3vw, 2.75rem) !important;
        padding-right: clamp(1.25rem, 3vw, 2.75rem) !important;
        max-width: 1200px !important;
    }

    /* ---------- Sidebar ---------- */
    section[data-testid="stSidebar"] {
        background: var(--sidebar) !important;
        border-right: none !important;
    }

    section[data-testid="stSidebar"] > div {
        background: var(--sidebar) !important;
        padding: 1.6rem 1.1rem 1.4rem !important;
    }

    section[data-testid="stSidebar"] * {
        color: #e8f0ed !important;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] {
        gap: 0.35rem !important;
        display: flex !important;
        flex-direction: column !important;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        background: transparent !important;
        border-radius: 12px !important;
        padding: 0.85rem 0.95rem !important;
        margin: 0 !important;
        border: 1px solid transparent !important;
        transition: background 0.18s ease, border-color 0.18s ease, transform 0.18s ease;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        background: rgba(255, 255, 255, 0.05) !important;
        border-color: rgba(255, 255, 255, 0.08) !important;
        transform: translateX(2px);
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
        background: linear-gradient(135deg, rgba(14, 124, 123, 0.35), rgba(255, 255, 255, 0.06)) !important;
        border-color: rgba(94, 196, 200, 0.35) !important;
    }

    section[data-testid="stSidebar"] .stRadio label p,
    section[data-testid="stSidebar"] .stRadio label span {
        font-weight: 600 !important;
        font-size: 1.02rem !important;
        letter-spacing: -0.01em;
    }

    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #9bb0aa !important;
    }

    .sidebar-logo-wrap {
        display: flex;
        align-items: center;
        gap: 0.9rem;
        margin-bottom: 0.85rem;
        animation: fade-up 0.45s ease;
    }

    .sidebar-mark {
        width: 48px;
        height: 48px;
        border-radius: 14px;
        background: linear-gradient(145deg, #1a8f8e, #0e5f5e);
        display: flex;
        align-items: center;
        justify-content: center;
        font-family: "Newsreader", Georgia, serif;
        font-size: 1.35rem;
        font-weight: 700;
        color: #f5faf8;
        box-shadow: inset 0 1px 0 rgba(255,255,255,0.18);
        flex-shrink: 0;
    }

    .sidebar-brand {
        font-family: "Newsreader", Georgia, serif;
        font-size: 1.55rem;
        font-weight: 700;
        letter-spacing: -0.03em;
        color: #f5faf8 !important;
        margin: 0;
        line-height: 1.15;
    }

    .sidebar-brand span {
        color: #6fd0d2 !important;
    }

    .sidebar-tag {
        font-size: 0.92rem;
        color: #a8bfb8 !important;
        margin: 0 0 1.6rem 0;
        line-height: 1.5;
        animation: fade-up 0.5s ease;
    }

    .sidebar-section {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.16em;
        text-transform: uppercase;
        color: #7f9a93 !important;
        margin: 0 0 0.75rem 0.15rem;
    }

    .sidebar-meta {
        margin-top: 1.6rem;
        padding: 1rem 1.05rem;
        border-radius: 14px;
        background: var(--sidebar-elevated);
        border: 1px solid rgba(255, 255, 255, 0.06);
        font-size: 0.88rem;
        color: #9bb0aa !important;
        line-height: 1.65;
    }

    .sidebar-meta strong {
        color: #d7ebe6 !important;
        font-weight: 600;
    }

    /* ---------- Hero ---------- */
    .hero {
        margin-bottom: 1.35rem;
        animation: fade-up 0.45s ease;
    }

    .hero-kicker {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: var(--accent);
        margin-bottom: 0.55rem;
    }

    .hero-brand {
        font-family: "Newsreader", Georgia, serif;
        font-size: clamp(2.1rem, 3.6vw, 2.85rem);
        font-weight: 700;
        letter-spacing: -0.035em;
        color: var(--ink);
        line-height: 1.08;
        margin: 0 0 0.55rem 0;
    }

    .hero-brand span {
        color: var(--accent);
    }

    .hero-sub {
        font-size: 1.05rem;
        color: var(--muted);
        max-width: 38rem;
        line-height: 1.55;
        margin: 0;
    }

    /* ---------- Workspace ---------- */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(255, 255, 255, 0.82) !important;
        border: 1px solid rgba(215, 227, 222, 0.95) !important;
        border-radius: 22px !important;
        padding: 1.25rem 1.35rem 1.4rem !important;
        box-shadow: var(--shadow-md);
        backdrop-filter: blur(8px);
        animation: fade-up 0.55s ease;
    }

    .tool-title {
        font-family: "Newsreader", Georgia, serif;
        font-size: 1.7rem;
        font-weight: 600;
        color: var(--ink);
        margin: 0 0 0.35rem 0;
        letter-spacing: -0.025em;
        line-height: 1.15;
    }

    .tool-desc {
        color: var(--muted);
        font-size: 0.98rem;
        margin: 0 0 1.2rem 0;
        line-height: 1.5;
    }

    .field-label {
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--soft);
        margin: 0.35rem 0 0.45rem 0.1rem;
    }

    div[data-testid="stTextArea"] textarea {
        background: var(--panel-soft) !important;
        border: 1.5px solid var(--line) !important;
        border-radius: 14px !important;
        color: var(--ink) !important;
        font-size: 1.02rem !important;
        line-height: 1.6 !important;
        min-height: 170px !important;
        box-shadow: var(--shadow-sm);
        transition: border-color 0.15s ease, box-shadow 0.15s ease, background 0.15s ease;
    }

    div[data-testid="stTextArea"] textarea:focus {
        background: #fff !important;
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 4px rgba(14, 124, 123, 0.12) !important;
    }

    div[data-testid="stSelectbox"] > div {
        background: var(--panel-soft) !important;
        border: 1.5px solid var(--line) !important;
        border-radius: 12px !important;
        box-shadow: var(--shadow-sm);
    }

    div[data-testid="stSelectbox"] > div:focus-within {
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 4px rgba(14, 124, 123, 0.12) !important;
    }

    .stButton > button {
        background: linear-gradient(180deg, #12908f 0%, var(--accent) 100%) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 650 !important;
        font-size: 0.98rem !important;
        padding: 0.8rem 1.55rem !important;
        letter-spacing: 0.01em;
        transition: transform 0.15s ease, filter 0.15s ease, box-shadow 0.15s ease;
        width: auto !important;
        min-width: 180px;
        box-shadow: 0 6px 16px rgba(14, 124, 123, 0.25);
        margin-top: 0.35rem !important;
    }

    .stButton > button:hover {
        filter: brightness(1.05);
        color: #fff !important;
        border: none !important;
        transform: translateY(-2px);
        box-shadow: 0 10px 22px rgba(14, 124, 123, 0.28);
    }

    .stButton > button:focus {
        box-shadow: 0 0 0 4px rgba(14, 124, 123, 0.18) !important;
    }

    .hint {
        margin: 0.55rem 0 0.85rem 0.1rem;
        font-size: 0.88rem;
        color: var(--muted);
        line-height: 1.45;
    }

    .warn-box {
        margin-top: 1rem;
        padding: 0.9rem 1.15rem;
        border-radius: 12px;
        background: var(--warm-soft);
        border: 1px solid #efd2b5;
        color: var(--warm);
        font-size: 0.92rem;
        font-weight: 550;
        animation: fade-up 0.3s ease;
    }

    /* ---------- Result ---------- */
    .result-card {
        margin-top: 1.25rem;
        padding: 1.2rem 1.35rem;
        border-radius: 16px;
        border: 1px solid var(--line);
        background: var(--panel);
        display: flex;
        align-items: flex-start;
        gap: 1rem;
        animation: rise 0.4s ease;
        box-shadow: var(--shadow-sm);
    }

    @keyframes rise {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes fade-up {
        from { opacity: 0; transform: translateY(6px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .result-icon {
        width: 50px;
        height: 50px;
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.35rem;
        flex-shrink: 0;
    }

    .result-body {
        min-width: 0;
        flex: 1;
    }

    .result-meta {
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: var(--soft);
        margin-bottom: 0.3rem;
    }

    .result-value {
        font-family: "Newsreader", Georgia, serif;
        font-size: 1.55rem;
        font-weight: 600;
        letter-spacing: -0.02em;
        line-height: 1.25;
        word-break: break-word;
    }

    .tone-positive { background: linear-gradient(180deg, #fff 0%, var(--ok-soft) 160%); }
    .tone-positive .result-icon { background: var(--ok-soft); }
    .tone-positive .result-value { color: var(--ok); }

    .tone-negative { background: linear-gradient(180deg, #fff 0%, var(--bad-soft) 160%); }
    .tone-negative .result-icon { background: var(--bad-soft); }
    .tone-negative .result-value { color: var(--bad); }

    .tone-neutral { background: linear-gradient(180deg, #fff 0%, var(--neutral-soft) 160%); }
    .tone-neutral .result-icon { background: var(--neutral-soft); }
    .tone-neutral .result-value { color: var(--neutral); }

    .tone-spam { background: linear-gradient(180deg, #fff 0%, var(--bad-soft) 160%); }
    .tone-spam .result-icon { background: var(--bad-soft); }
    .tone-spam .result-value { color: var(--bad); }

    .tone-ham { background: linear-gradient(180deg, #fff 0%, var(--ok-soft) 160%); }
    .tone-ham .result-icon { background: var(--ok-soft); }
    .tone-ham .result-value { color: var(--ok); }

    .tone-news { background: linear-gradient(180deg, #fff 0%, var(--accent-soft) 160%); }
    .tone-news .result-icon { background: var(--accent-soft); }
    .tone-news .result-value { color: var(--accent-deep); }

    .tone-translate {
        background: linear-gradient(180deg, #fff 0%, var(--accent-soft) 160%);
        align-items: flex-start;
    }
    .tone-translate .result-icon { background: var(--accent-soft); }
    .tone-translate .result-value {
        color: var(--ink);
        font-size: 1.12rem;
        font-family: "Instrument Sans", sans-serif;
        font-weight: 500;
        white-space: pre-wrap;
        line-height: 1.55;
    }

    /* ---------- Info panel ---------- */
    .info-panel {
        background: rgba(255, 255, 255, 0.72);
        border: 1px solid var(--line);
        border-radius: 22px;
        padding: 1.35rem 1.35rem 1.45rem;
        height: 100%;
        box-shadow: var(--shadow-md);
        backdrop-filter: blur(8px);
        animation: fade-up 0.6s ease;
    }

    .info-panel h3 {
        font-family: "Newsreader", Georgia, serif;
        font-size: 1.2rem;
        margin: 0 0 0.9rem 0;
        color: var(--ink);
        letter-spacing: -0.02em;
    }

    .info-list {
        list-style: none;
        margin: 0;
        padding: 0;
    }

    .info-list li {
        position: relative;
        padding: 0.65rem 0.2rem 0.65rem 1.55rem;
        color: var(--muted);
        font-size: 0.93rem;
        line-height: 1.5;
        border-top: 1px solid var(--line);
    }

    .info-list li:first-child {
        border-top: none;
        padding-top: 0.15rem;
    }

    .info-list li::before {
        content: "";
        position: absolute;
        left: 0.15rem;
        top: 1.05rem;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: var(--accent);
        opacity: 0.75;
    }

    .info-list li:first-child::before {
        top: 0.55rem;
    }

    .info-foot {
        margin-top: 1.1rem;
        padding-top: 0.95rem;
        border-top: 1px solid var(--line);
        font-size: 0.84rem;
        color: var(--soft);
        line-height: 1.5;
    }

    @media (max-width: 768px) {
        div[data-testid="stVerticalBlockBorderWrapper"],
        .info-panel {
            border-radius: 18px !important;
            padding: 1.05rem !important;
        }

        .tool-title {
            font-size: 1.4rem;
        }

        .hero-brand {
            font-size: 2rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def result_card(label: str, value: str, tone: str, icon: str) -> None:
    safe_label = html.escape(label)
    safe_value = html.escape(value)
    st.markdown(
        f"""
        <div class="result-card tone-{tone}">
            <div class="result-icon">{icon}</div>
            <div class="result-body">
                <div class="result-meta">{safe_label}</div>
                <div class="result-value">{safe_value}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _store_result(result_key: str, label: str, value: str, tone: str, icon: str) -> None:
    st.session_state[result_key] = {
        "label": label,
        "value": value,
        "tone": tone,
        "icon": icon,
        "expires_at": time.time() + RESULT_VISIBLE_SECONDS,
    }


def _render_result_once(result_key: str) -> bool:
    """Render result if still valid. Returns True while it should stay visible."""
    if result_key not in st.session_state:
        return False

    last = st.session_state[result_key]
    expires_at = last.get("expires_at", time.time() + RESULT_VISIBLE_SECONDS)

    if time.time() >= expires_at:
        del st.session_state[result_key]
        return False

    result_card(last["label"], last["value"], last["tone"], last["icon"])
    seconds_left = max(1, int(expires_at - time.time() + 0.999))
    st.caption(f"Clears in {seconds_left}s…")
    return True


def _auto_clear_fragment_body(result_key: str) -> None:
    still_visible = _render_result_once(result_key)
    if not still_visible and st.session_state.pop(f"_result_was_shown_{result_key}", False):
        # Full rerun so the caption/result area is fully cleared
        st.rerun()
    elif still_visible:
        st.session_state[f"_result_was_shown_{result_key}"] = True


if hasattr(st, "fragment"):
    _auto_clear_fragment = st.fragment(run_every=timedelta(seconds=1))(
        _auto_clear_fragment_body
    )
else:
    _auto_clear_fragment = None


def show_result_with_auto_clear(result_key: str) -> None:
    """
    Show the result immediately, then remove it after RESULT_VISIBLE_SECONDS.

    Important: Streamlit only paints the UI when a script/fragment run finishes.
    Sleeping and clearing in the same run hides the result before it can appear.
    """
    if result_key not in st.session_state:
        return

    if _auto_clear_fragment is not None:
        _auto_clear_fragment(result_key)
        return

    # Fallback: show now; clear on the next interaction after expiry
    _render_result_once(result_key)


def sentiment_tone(sentiment: str) -> tuple[str, str]:
    s = sentiment.strip().lower()
    if s == "positive":
        return "positive", "😊"
    if s == "negative":
        return "negative", "😞"
    return "neutral", "😐"


def spam_tone(classification: str) -> tuple[str, str]:
    c = classification.strip().lower()
    if c == "spam":
        return "spam", "🚨"
    return "ham", "✅"


NEWS_ICONS = {
    "politics": "🏛️",
    "sports": "⚽",
    "business": "💼",
    "entertainment": "🎬",
    "technology": "💻",
    "health": "🩺",
    "education": "📚",
    "crime": "🔍",
}

DEMOS = {
    "Review Sentiment": {
        "title": "Food Review Sentiment",
        "desc": "Paste a restaurant or food review and get a Positive, Negative, or Neutral label.",
        "placeholder": "e.g. The pasta was perfectly cooked and the service felt warm and attentive.",
        "hint": "Tip: longer reviews with clear opinions usually classify more reliably.",
        "button": "Analyze sentiment",
        "info_title": "How it works",
        "info_items": [
            "Uses GPT-4o-mini with structured output",
            "Labels: Positive, Negative, Neutral",
            "Results are stored in the reviews table",
        ],
        "info_foot": "Best for restaurant, food, and service feedback.",
    },
    "News Classification": {
        "title": "News Headline Classification",
        "desc": "Enter a headline and map it to a topic like Politics, Sports, Business, or Technology.",
        "placeholder": "e.g. Central bank holds rates steady amid cooling inflation data",
        "hint": "Works best with a full headline rather than a single keyword.",
        "button": "Classify headline",
        "info_title": "Categories",
        "info_items": [
            "Politics, Sports, Business",
            "Entertainment, Technology",
            "Health, Education, Crime",
        ],
        "info_foot": "Paste a complete headline for the cleanest category match.",
    },
    "Spam Detection": {
        "title": "Spam Message Detection",
        "desc": "Check whether a message looks like Spam or legitimate Ham.",
        "placeholder": "e.g. Congrats! You won a free iPhone — claim now at bit.ly/xyz",
        "hint": "Try both promotional spam and normal personal messages.",
        "button": "Detect spam",
        "info_title": "What to try",
        "info_items": [
            "Prize / phishing style messages",
            "Normal personal or work texts",
            "Saved to the spam_classifier table",
        ],
        "info_foot": "Useful for SMS, chat, and inbox-style message checks.",
    },
    "Language Translator": {
        "title": "Language Translator",
        "desc": "Translate text into another language using structured LLM output.",
        "placeholder": "e.g. Hello, how are you today? I hope you are doing well.",
        "hint": "Pick a target language, then paste any text to translate.",
        "button": "Translate text",
        "info_title": "How it works",
        "info_items": [
            "Uses GPT-4o-mini with structured output",
            "Supports many target languages",
            "Saved to the language_translator table",
        ],
        "info_foot": "Great for short notes, messages, and simple paragraphs.",
    },
}

LANGUAGES = [
    "Hindi",
    "Spanish",
    "French",
    "German",
    "Chinese",
    "Japanese",
    "Arabic",
    "Portuguese",
    "Italian",
    "Bengali",
    "Tamil",
    "Telugu",
    "Korean",
    "Russian",
]

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-logo-wrap">
            <div class="sidebar-mark">L</div>
            <p class="sidebar-brand">LangChain<br><span>Playground</span></p>
        </div>
        <p class="sidebar-tag">NLP tools powered by structured LLM outputs.</p>
        <p class="sidebar-section">Choose a project</p>
        """,
        unsafe_allow_html=True,
    )

    selected = st.radio(
        "Project",
        list(DEMOS.keys()),
        label_visibility="collapsed",
    )

    st.markdown(
        """
        <div class="sidebar-meta">
            <strong>Model</strong><br>gpt-4o-mini<br><br>
            <strong>Stack</strong><br>LangChain · Streamlit · SQLite
        </div>
        """,
        unsafe_allow_html=True,
    )

demo = DEMOS[selected]

# ---------- Main ----------
st.markdown(
    f"""
    <div class="hero">
        <div class="hero-kicker">LangChain AI Studio</div>
        <h1 class="hero-brand">LangChain <span>Playground</span></h1>
        <p class="hero-sub">{html.escape(demo["desc"])}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

input_key = f"input_{selected}"
result_key = f"result_{selected}"
clear_key = f"clear_{selected}"

if st.session_state.pop(clear_key, False):
    st.session_state[input_key] = ""

left, right = st.columns([2.15, 1], gap="large")

with left:
    with st.container(border=True):
        st.markdown(
            f"""
            <h2 class="tool-title">{html.escape(demo["title"])}</h2>
            <p class="tool-desc">{html.escape(demo["desc"])}</p>
            <p class="field-label">Your text</p>
            """,
            unsafe_allow_html=True,
        )

        user_text = st.text_area(
            "Input",
            placeholder=demo["placeholder"],
            key=input_key,
            height=180,
            label_visibility="collapsed",
        )

        target_language = None
        if selected == "Language Translator":
            st.markdown(
                '<p class="field-label">Translate to</p>',
                unsafe_allow_html=True,
            )
            target_language = st.selectbox(
                "Translate to",
                LANGUAGES,
                key=f"lang_{selected}",
                label_visibility="collapsed",
            )

        st.markdown(
            f'<p class="hint">{html.escape(demo["hint"])}</p>',
            unsafe_allow_html=True,
        )

        run = st.button(demo["button"], key=f"btn_{selected}")

        if run:
            if not user_text.strip():
                st.markdown(
                    '<div class="warn-box">Please enter some text before running.</div>',
                    unsafe_allow_html=True,
                )
            else:
                try:
                    if selected == "Review Sentiment":
                        with st.spinner("Reading the review…"):
                            value = analyze_review(user_text)
                        tone, icon = sentiment_tone(value)
                        _store_result(
                            result_key,
                            "Predicted sentiment",
                            value,
                            tone,
                            icon,
                        )
                    elif selected == "News Classification":
                        with st.spinner("Classifying the headline…"):
                            value = classify_news(user_text)
                        icon = NEWS_ICONS.get(value.strip().lower(), "📰")
                        _store_result(
                            result_key,
                            "Predicted category",
                            value,
                            "news",
                            icon,
                        )
                    elif selected == "Spam Detection":
                        with st.spinner("Scanning the message…"):
                            value = classify_message(user_text)
                        tone, icon = spam_tone(value)
                        _store_result(
                            result_key,
                            "Classification",
                            value,
                            tone,
                            icon,
                        )
                    else:
                        with st.spinner(f"Translating to {target_language}…"):
                            value = translate_text(user_text, target_language)
                        _store_result(
                            result_key,
                            f"Translated to {target_language}",
                            value,
                            "translate",
                            "🌐",
                        )
                except Exception as exc:
                    st.error(f"Failed to predict/save: {exc}")
                else:
                    st.session_state[clear_key] = True
                    st.rerun()

        show_result_with_auto_clear(result_key)

        db_exports = {
            "Review Sentiment": (REVIEW_DB, "reviews", "reviews.csv"),
            "News Classification": (NEWS_DB, "newsheadline", "newsheadline.csv"),
            "Spam Detection": (SPAM_DB, "spam_classifier", "spam_classifier.csv"),
            "Language Translator": (TRANSLATOR_DB, "language_translator", "language_translator.csv"),
        }
        db_path, table_name, csv_name = db_exports[selected]
        st.markdown('<p class="field-label">Download CSV</p>', unsafe_allow_html=True)
        if db_path.exists():
            with sqlite3.connect(str(db_path)) as conn:
                df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
            if df.empty:
                st.info("No records yet. Run a prediction first.")
            else:
                st.download_button(
                    label=f"Download {csv_name}",
                    data=df.to_csv(index=False).encode("utf-8"),
                    file_name=csv_name,
                    mime="text/csv",
                    key=f"download_csv_{selected}",
                )
        else:
            st.info("Database file not created yet. Run a prediction first.")

with right:
    items = "".join(
        f"<li>{html.escape(item)}</li>" for item in demo["info_items"]
    )
    st.markdown(
        f"""
        <div class="info-panel">
            <h3>{html.escape(demo["info_title"])}</h3>
            <ul class="info-list">{items}</ul>
            <div class="info-foot">{html.escape(demo["info_foot"])}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
