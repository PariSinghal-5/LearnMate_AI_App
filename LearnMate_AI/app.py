
import os
import re
import html
import json
import base64
import uuid
import sqlite3
import mimetypes
import time
import html
from pathlib import Path
from datetime import datetime
from urllib.parse import quote_plus
from olostep import Olostep


from learnmate_core import (
    parse_json_response, safe_quiz_from_ai, offline_quiz_for, offline_explanation_for, score_quiz, call_with_fallback
)

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

# =========================================================
# LEARNMATE AI
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = BASE_DIR / "uploads"
DB_PATH = DATA_DIR / "learnmate.db"

MAX_FILE_BYTES = 25 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    "png", "jpg", "jpeg", "pdf", "pptx",
    "mp4", "mov", "webm"
}

DATA_DIR.mkdir(exist_ok=True)
UPLOAD_DIR.mkdir(exist_ok=True)

load_dotenv(BASE_DIR / ".env")

st.set_page_config(
    page_title="LearnMate AI",
    page_icon="🎓",
    layout="wide"
)


# =========================================================
# LEARNMATE VISUAL THEME (UI ONLY — AI LOGIC UNCHANGED)
# =========================================================
st.markdown("""
<style>
:root { --lm-ink:#25324b; --lm-muted:#68758e; --lm-purple:#7357d8; --lm-blue:#4b8fe8; --lm-lav:#f0edff; }
.stApp { background: linear-gradient(135deg,#f7f9ff 0%,#f2f0ff 48%,#eef7ff 100%); color:var(--lm-ink); }
[data-testid="stHeader"] { background:rgba(255,255,255,.72); }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#f0edff 0%,#eaf3ff 100%); border-right:1px solid #e1e5f5; }
[data-testid="stSidebar"] * { color:#303b58; }
.block-container { padding-top:2rem; padding-bottom:3rem; max-width:1280px; }
h1,h2,h3 { color:#283653 !important; letter-spacing:-.025em; }
.stCaption, [data-testid="stCaptionContainer"] { color:#68758e !important; }
[data-testid="stMetric"] { background:#fff; border:1px solid #e6e9f5; border-radius:18px; padding:16px 18px; box-shadow:0 6px 20px rgba(64,76,120,.06); }
[data-testid="stMetricLabel"] { color:#68758e !important; }
[data-testid="stMetricValue"] { color:#463b91 !important; }
.stButton > button { border-radius:12px; border:0; background:linear-gradient(100deg,#7357d8,#4b8fe8); color:white; font-weight:650; padding:.62rem 1.1rem; box-shadow:0 5px 14px rgba(93,105,211,.18); }
.stButton > button:hover { border:0; color:white; filter:brightness(1.05); }
[data-baseweb="select"] > div, [data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea { border-radius:11px; border:1px solid #dce2f2 !important; background:#fff !important; }
/* Global readable text for all lower sections and learning-space tabs */
.stApp, .stApp p, .stApp li, .stApp label,
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stMarkdownContainer"] p,
.stApp [data-testid="stMarkdownContainer"] li,
.stApp [data-testid="stText"] {
    color:#25324b !important;
    opacity:1 !important;
}
.stApp [data-testid="stTabs"] button,
.stApp [data-testid="stTabs"] button p,
.stApp [data-testid="stTabs"] button div,
.stApp [data-testid="stTabs"] [role="tab"] {
    color:#34415f !important;
    opacity:1 !important;
    font-weight:650 !important;
}
.stApp [data-testid="stTabs"] [aria-selected="true"],
.stApp [data-testid="stTabs"] [aria-selected="true"] p {
    color:#6249bd !important;
}
.stApp [data-testid="stWidgetLabel"] p,
.stApp [data-testid="stWidgetLabel"] label,
.stApp [data-testid="stWidgetLabel"] div,
.stApp [data-testid="stWidgetLabel"] span {
    color:#25324b !important;
    -webkit-text-fill-color:#25324b !important;
    opacity:1 !important;
}
.stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stCaptionContainer"] p {
    color:#68758e !important;
    opacity:1 !important;
}
/* Keep form labels readable on the light theme */
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label, .stSelectbox label,
.stTextInput label, .stTextArea label, .stNumberInput label,
.stRadio label, .stCheckbox label {
    color:#25324b !important; opacity:1 !important;
}
/* Light select fields with dark readable text */
[data-baseweb="select"] > div, [data-baseweb="select"] [role="combobox"] {
    background:#ffffff !important; color:#25324b !important;
}
[data-baseweb="select"] *, [data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea { color:#25324b !important; }
[data-baseweb="popover"] [role="listbox"],
[data-baseweb="popover"] [role="option"] {
    background:#ffffff !important; color:#25324b !important;
}
[data-baseweb="popover"] [role="option"]:hover { background:#eeeaff !important; }
[data-testid="stTabs"] button { color:#596783; font-weight:600; }
[data-testid="stTabs"] button[aria-selected="true"] { color:#684fc7; border-bottom-color:#7357d8; }
/* High-contrast status and feedback messages (sidebar + main page) */
[data-testid="stAlert"] {
    border-radius:13px !important;
    opacity:1 !important;
    background:#eaf7f0 !important;
    border:1px solid #b9e4ca !important;
}
[data-testid="stAlert"] *,
[data-testid="stAlert"] p,
[data-testid="stAlert"] div,
[data-testid="stAlert"] span {
    color:#145b38 !important;
    -webkit-text-fill-color:#145b38 !important;
    opacity:1 !important;
    font-weight:600 !important;
}
[data-testid="stAlert"] svg { fill:#16834b !important; color:#16834b !important; }
/* Streamlit success boxes, including "Learning session updated!" */
[data-testid="stAlert"]:has(svg[ data-testid="stSuccessIcon"]),
[data-testid="stAlert"]:has([data-testid="stSuccessIcon"]) {
    background:#e8f7ee !important;
    border-color:#b7e3c8 !important;
}
/* Dark, high-contrast status pills for the two key connection/session messages */
.lm-status-success {
    background:#176b45 !important;
    color:#ffffff !important;
    border:1px solid #105638 !important;
    border-radius:12px !important;
    padding:10px 14px !important;
    font-weight:700 !important;
    opacity:1 !important;
    margin:6px 0 10px 0 !important;
}
.lm-status-success * {
    color:#ffffff !important;
    -webkit-text-fill-color:#ffffff !important;
    opacity:1 !important;
}
/* AI Tutor chat input: ensure typed questions and placeholder are readable */
[data-testid="stChatInput"] {
    background:#ffffff !important;
    border:1px solid #cfd8ea !important;
    border-radius:14px !important;
}
[data-testid="stChatInput"] > div,
[data-testid="stChatInput"] [data-baseweb="textarea"],
[data-testid="stChatInput"] textarea {
    background:#ffffff !important;
}
[data-testid="stChatInput"] textarea {
    color:#25324b !important;
    -webkit-text-fill-color:#25324b !important;
    caret-color:#7357d8 !important;
    opacity:1 !important;
}
[data-testid="stChatInput"] textarea::placeholder {
    color:#68758e !important;
    -webkit-text-fill-color:#68758e !important;
    opacity:1 !important;
}
[data-testid="stChatInput"] button {
    background:#7357d8 !important;
    border-radius:10px !important;
}
[data-testid="stChatInput"] button svg {
    color:#ffffff !important;
    fill:#ffffff !important;
}
/* Voice recording and editable transcript controls */
[data-testid="stAudioInput"], [data-testid="stAudioInput"] > div {
    background:#ffffff !important;
    border:1px solid #dce2f2 !important;
    border-radius:12px !important;
    color:#25324b !important;
}
[data-testid="stAudioInput"] button { color:#25324b !important; }
/* My Learning Notes + My Files visual polish */
.lm-notes-banner {background:linear-gradient(110deg,#eef0ff,#e9f7ff);border:1px solid #dce4fb;border-radius:18px;padding:17px 20px;margin:8px 0 14px;}
.lm-notes-banner h3 {color:#5142a2 !important;margin:0 0 5px 0;}
.lm-notes-banner p {color:#53627d !important;margin:0;}
.lm-file-result {background:linear-gradient(135deg,#f0edff,#eef8ff);border:1px solid #dfe4f7;border-radius:16px;padding:16px 18px;margin:10px 0;}
.lm-file-result h3 {color:#5142a2 !important;}
[data-testid="stTextArea"] textarea {min-height:420px !important;line-height:1.65 !important;font-size:15px !important;}
hr { border-color:#e2e7f3; }
.lm-hero { padding:28px 30px; border-radius:24px; background:linear-gradient(115deg,#7357d8 0%,#6486e8 55%,#63b6d7 100%); color:white; box-shadow:0 14px 34px rgba(91,102,196,.20); margin:8px 0 22px; }
.lm-hero h1 { color:white !important; margin:0 0 7px 0; font-size:2.15rem; }
.lm-hero p { color:#f3f4ff; margin:0; font-size:1.02rem; }
.lm-kicker { color:#e4e6ff; text-transform:uppercase; letter-spacing:.13em; font-size:.72rem; font-weight:750; margin-bottom:9px; }
.lm-panel { background:rgba(255,255,255,.88); border:1px solid #e5e9f5; border-radius:18px; padding:18px 20px; box-shadow:0 7px 22px rgba(64,76,120,.05); min-height:112px; }
.lm-panel h3 { font-size:1.02rem; margin:0 0 7px 0; color:#453b8e !important; }
.lm-panel p { color:#68758e; margin:0; font-size:.91rem; }
.lm-dot { display:inline-block; width:9px; height:9px; border-radius:50%; background:#39b98a; margin-right:7px; }
</style>
""", unsafe_allow_html=True)

# =========================================================
# DATABASE
# =========================================================

def db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    with db_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT NOT NULL,
                topic TEXT NOT NULL,
                language TEXT NOT NULL,
                content TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                UNIQUE(subject, topic, language)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS uploads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT NOT NULL,
                topic TEXT NOT NULL,
                original_name TEXT NOT NULL,
                stored_name TEXT NOT NULL,
                extension TEXT NOT NULL,
                size_bytes INTEGER NOT NULL,
                uploaded_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS quiz_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT NOT NULL,
                topic TEXT NOT NULL,
                level TEXT NOT NULL,
                language TEXT NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                percentage INTEGER NOT NULL,
                source TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


def load_notes(subject, topic, language):
    with db_connection() as conn:
        row = conn.execute(
            """SELECT content FROM notes
               WHERE subject=? AND topic=? AND language=?""",
            (subject, topic, language)
        ).fetchone()

    return row["content"] if row else ""


def save_notes(subject, topic, language, content):
    now = datetime.now().isoformat(timespec="seconds")

    with db_connection() as conn:
        conn.execute("""
            INSERT INTO notes
            (subject, topic, language, content, updated_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(subject, topic, language)
            DO UPDATE SET
                content=excluded.content,
                updated_at=excluded.updated_at
        """, (subject, topic, language, content, now))


def delete_notes(subject, topic, language):
    with db_connection() as conn:
        conn.execute(
            """DELETE FROM notes
               WHERE subject=? AND topic=? AND language=?""",
            (subject, topic, language)
        )
def clear_all_saved_notes():
    with db_connection() as conn:
        conn.execute("DELETE FROM notes")

def render_colored_notes(content):
    """Render saved AI notes with colourful section headings and callouts."""
    palette = ["#5B4BC4", "#087E8B", "#C05A24", "#287A50", "#A13D78"]
    heading_index = 0
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line:
            st.write("")
            continue

        is_markdown_heading = line.startswith("#")
        is_numbered_heading = bool(re.match(r"^\d+[.)]\s+", line)) and len(line) < 100
        is_named_heading = bool(re.match(
            r"^(Introduction|Learning objectives|Important concepts|Detailed explanations|Important definitions|Examples|Common mistakes|Quick revision summary|Practice questions|Conclusion|Summary|Key takeaways)\b",
            line, re.IGNORECASE
        ))

        if is_markdown_heading or is_numbered_heading or is_named_heading:
            clean_heading = re.sub(r"^#{1,6}\s*", "", line)
            color = palette[heading_index % len(palette)]
            heading_index += 1
            safe_heading = html.escape(clean_heading)
            st.markdown(
                f'<div style="margin:16px 0 8px;padding:10px 14px;border-left:5px solid {color};background:{color}14;border-radius:9px;color:{color};font-size:1.08rem;font-weight:750;">{safe_heading}</div>',
                unsafe_allow_html=True
            )
        elif re.match(r"^([-*]\s+|\d+[.)]\s+)", line):
            st.markdown(line)
        elif re.match(r"^(Important|Remember|Note|Definition|Example|Tip|Key point)\s*:", line, re.IGNORECASE):
            label, rest = line.split(":", 1)
            st.markdown(
                f'<div style="margin:7px 0;padding:9px 12px;background:#FFF4D8;border-radius:8px;color:#805A00;"><b>✨ {html.escape(label)}:</b> {html.escape(rest)}</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(line)


def save_upload(subject, topic, uploaded_file):
    original_name = Path(uploaded_file.name).name
    extension = Path(original_name).suffix.lower().lstrip(".")

    if extension not in ALLOWED_EXTENSIONS:
        return False, f"{original_name}: unsupported file type."

    raw = uploaded_file.getvalue()

    if not raw:
        return False, f"{original_name}: file is empty."

    if len(raw) > MAX_FILE_BYTES:
        return False, f"{original_name}: maximum size is 25 MB."

    stored_name = f"{uuid.uuid4().hex}.{extension}"
    target = UPLOAD_DIR / stored_name
    target.write_bytes(raw)

    now = datetime.now().isoformat(timespec="seconds")

    try:
        with db_connection() as conn:
            conn.execute("""
                INSERT INTO uploads
                (subject, topic, original_name, stored_name,
                 extension, size_bytes, uploaded_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                subject, topic, original_name, stored_name,
                extension, len(raw), now
            ))
    except Exception:
        target.unlink(missing_ok=True)
        raise

    return True, original_name


def list_uploads(subject, topic):
    with db_connection() as conn:
        return conn.execute("""
            SELECT * FROM uploads
            WHERE subject=? AND topic=?
            ORDER BY uploaded_at DESC, id DESC
        """, (subject, topic)).fetchall()


def delete_upload(upload_id, stored_name):
    safe_name = Path(stored_name).name
    path = UPLOAD_DIR / safe_name

    if path.parent == UPLOAD_DIR:
        path.unlink(missing_ok=True)

    with db_connection() as conn:
        conn.execute(
            "DELETE FROM uploads WHERE id=?",
            (upload_id,)
        )


def save_quiz_attempt(subject, topic, level, language, score, total, source):
    percentage = round((score / total) * 100) if total else 0
    with db_connection() as conn:
        conn.execute("""
            INSERT INTO quiz_attempts
            (subject, topic, level, language, score, total, percentage, source, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (subject, topic, level, language, score, total, percentage, source,
              datetime.now().isoformat(timespec="seconds")))
def clear_all_quiz_attempts():
    with db_connection() as conn:
        conn.execute("DELETE FROM quiz_attempts")

def load_quiz_history(limit=20):
    with db_connection() as conn:
        return conn.execute("""
            SELECT subject, topic, score, total, percentage, source, created_at
            FROM quiz_attempts ORDER BY id DESC LIMIT ?
        """, (limit,)).fetchall()


init_database()

# =========================================================
# AI CONNECTION: GEMINI PRIMARY + GROQ BACKUP
# =========================================================

def get_secret(name):
    """Read a secret from environment variables or Streamlit secrets."""
    value = os.getenv(name, "").strip()

    if not value:
        try:
            value = str(st.secrets.get(name, "")).strip()
        except Exception:
            value = ""

    return value


def get_api_key():
    """Read the primary Gemini API key."""
    return get_secret("GEMINI_API_KEY")


def get_groq_api_key():
    """Read the backup Groq API key."""
    return get_secret("GROQ_API_KEY")


def ai_is_ready():
    """AI is available when at least one provider key is configured."""
    return bool(get_api_key() or get_groq_api_key())


def _generate_with_gemini(prompt, image_bytes=None, image_mime="image/png", max_output_tokens=1800):
    """Generate with Gemini; retry only temporary server-capacity failures."""
    from google import genai
    from google.genai import types

    key = get_api_key()
    if not key:
        raise RuntimeError("Gemini key is not configured.")
    model = get_secret("GEMINI_MODEL") or "gemini-3.8-flash"
    client = genai.Client(api_key=key)
    instructions = (
        "You are LearnMate, an educational AI tutor. Explain clearly and accurately. "
        "Use the learner's selected language. Do not invent facts or request private data."
    )
    full_prompt = f"{instructions}\n\n{prompt}"
    contents = full_prompt
    if image_bytes is not None:
        contents = [full_prompt, types.Part.from_bytes(data=image_bytes, mime_type=image_mime)]

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=model, contents=contents,
                config=types.GenerateContentConfig(max_output_tokens=max_output_tokens)
            )
            answer = (getattr(response, "text", None) or "").strip()
            if not answer:
                raise RuntimeError("Gemini returned an empty response.")
            return answer
        except Exception as exc:
            message = str(exc).lower()
            temporary = any(x in message for x in (
                "503", "unavailable", "overloaded", "high demand", "500",
                "502", "504", "internal server error", "temporarily"
            ))
            if temporary and attempt < 2:
                time.sleep(1 * (2 ** attempt))
                continue
            # Show a short provider diagnostic, never the API key.
            detail = str(exc).replace(key, "[REDACTED_API_KEY]") if key else str(exc)
            raise RuntimeError(
                f"Gemini {type(exc).__name__}: {detail[:350]}"
            ) from exc
    raise RuntimeError("Gemini remained temporarily unavailable after retries.")


def _generate_with_groq(prompt, image_bytes=None, image_mime="image/png", max_output_tokens=1800):
    """Generate with Groq as backup; keep output budgets task-specific."""
    from groq import Groq

    key = get_groq_api_key()
    if not key:
        raise RuntimeError("Groq key is not configured.")
    model = get_secret("GROQ_MODEL") or "qwen/qwen3.8-27b"
    client = Groq(api_key=key, timeout=45.0, max_retries=1)
    instructions = (
        "You are LearnMate, an educational AI tutor. Explain clearly and accurately. "
        "Use the learner's requested language. Do not invent facts or request private data."
    )
    full_prompt = f"{instructions}\n\n{prompt}"
    if image_bytes is not None:
        encoded_image = base64.b64encode(image_bytes).decode("utf-8")
        image_data_url = f"data:{image_mime};base64,{encoded_image}"
        user_content = [
            {"type": "text", "text": full_prompt},
            {"type": "image_url", "image_url": {"url": image_data_url}}
        ]
    else:
        user_content = full_prompt
    # Groq's current on-demand tier enforces a 1,000 output-tokens/minute
    # budget for this model. Keep each request below that ceiling so the
    # provider does not reject otherwise valid prompts with OTPM 429 errors.
    groq_output_budget = min(int(max_output_tokens), 700)
    completion = client.chat.completions.create(
        model=model, messages=[{"role": "user", "content": user_content}],
        max_completion_tokens=groq_output_budget
    )
    answer = (completion.choices[0].message.content or "").strip()
    if not answer:
        raise RuntimeError("Groq returned an empty response.")
    return answer


def ask_ai(prompt, image_bytes=None, image_mime="image/png", max_output_tokens=1800, response_validator=None):
    """Try Gemini first on every request, then Groq; never expose API keys."""
    gemini_key, groq_key = get_api_key(), get_groq_api_key()
    try:
        def generate_and_validate(generator):
            response = generator(prompt, image_bytes, image_mime, max_output_tokens)
            if response_validator is not None:
                response_validator(response)
            return response

        answer, provider = call_with_fallback(
            lambda: generate_and_validate(_generate_with_gemini),
            lambda: generate_and_validate(_generate_with_groq),
            gemini_available=bool(gemini_key),
            groq_available=bool(groq_key)
        )
    except RuntimeError as exc:
        if not gemini_key and not groq_key:
            raise RuntimeError(
                "No AI provider key is configured. Add GEMINI_API_KEY and/or GROQ_API_KEY to your local .env file."
            ) from exc
        raise RuntimeError(
            "Gemini and Groq could not complete this request. Check that the keys are valid, "
            "the selected model is available, and your provider quota has not been reached. "
            f"({exc})"
        ) from exc
    st.session_state["last_ai_provider"] = provider
    return answer



# =========================================================
# FILE HELPERS
# =========================================================

def extract_text_from_file(path, extension):
    if extension == "pdf":
        try:
            from pypdf import PdfReader

            reader = PdfReader(str(path))
            pages = [
                page.extract_text() or ""
                for page in reader.pages[:20]
            ]

            return "\n\n".join(pages)[:18000]

        except Exception as exc:
            return f"PDF extraction failed: {exc}"

    if extension == "pptx":
        try:
            from pptx import Presentation

            presentation = Presentation(str(path))
            slide_text = []

            for number, slide in enumerate(
                presentation.slides[:30], start=1
            ):
                parts = [
                    shape.text
                    for shape in slide.shapes
                    if getattr(shape, "has_text_frame", False)
                    and shape.text.strip()
                ]

                if parts:
                    slide_text.append(
                        f"Slide {number}:\n" +
                        "\n".join(parts)
                    )

            return "\n\n".join(slide_text)[:18000]

        except Exception as exc:
            return f"PPTX extraction failed: {exc}"

    return ""


def human_size(size):
    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"

    return f"{size / (1024 * 1024):.1f} MB"


# =========================================================
# TOPICS
# =========================================================

TOPICS = {
    "Python": [
        "Functions",
        "Loops",
        "Object-Oriented Programming (OOP)"
    ],
    "Java": [
        "Strings",
        "Classes and Objects",
        "Inheritance"
    ],
    "C++": [
        "Arrays",
        "Loops",
        "Functions"
    ],
    "Mathematics": [
        "Algebra",
        "Geometry",
        "Probability"
    ],
    "Computer Science": [
        "Computer Basics",
        "Data Structures",
        "Operating Systems"
    ],
    "Other": [
        "Custom Topic"
    ]
}
# =========================================================
# QUIZ GENERATION AND VALIDATION
# =========================================================



# =========================================================
# SESSION STATE
# =========================================================

defaults = {
    "started": False,
    "student": "",
    "subject": "Python",
    "topic": "Functions",
    "level": "Beginner",
    "language": "English",
    "notes_editor": "",
    "study_plan": "",
    "video_search_terms": [],
    "generated_flashcards": [],
    "quiz_questions": None,
    "quiz_result": None,
    "quiz_source": "AI",
    "quiz_result_saved": False,
    "ai_file_result": {},
    "ai_file_chat": {},
    "tutor_messages": [],
    "tutor_voice_transcript": "",
    "tutor_voice_enabled": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# HEADER
# =========================================================

st.markdown("""
<div class="lm-hero">
  <div class="lm-kicker">YOUR PERSONAL AI STUDY SPACE</div>
  <h1>🎓 LearnMate AI</h1>
  <p>Learn smarter, stay organised, and make every study session count.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("AI Connection")

    if get_api_key() and get_groq_api_key():
        st.markdown('<div class="lm-status-success">Gemini + Groq keys configured</div>', unsafe_allow_html=True)
    elif get_api_key():
        st.success("Gemini key configured (no Groq backup key)")
    elif get_groq_api_key():
        st.success("Groq backup key configured")
    else:
        st.warning("No AI provider connected")

    st.caption(
        "Gemini is tried first. Groq automatically takes over if Gemini "
        "is unavailable. Selected topics also have clearly labelled fixed offline notes and practice questions."
    )
    if st.session_state.get("last_ai_provider"):
        st.caption(f"Last response generated by: {st.session_state['last_ai_provider']}")

    st.divider()

    st.caption("Privacy reminder")
    st.write(
        "Do not upload passwords, private IDs or sensitive "
        "personal information."
    )


# =========================================================
# STUDENT DASHBOARD
# =========================================================
st.header("📊 Your Dashboard")
with db_connection() as _conn:
    _saved_notes = _conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
    _quiz_count = _conn.execute("SELECT COUNT(*) FROM quiz_attempts").fetchone()[0]
    _file_count = _conn.execute("SELECT COUNT(*) FROM uploads").fetchone()[0]
    _avg_score = _conn.execute("SELECT AVG(percentage) FROM quiz_attempts").fetchone()[0]

_dash1, _dash2, _dash3, _dash4 = st.columns(4)
_dash1.metric("📘 Saved notes", _saved_notes)
_dash2.metric("🧠 Quiz attempts", _quiz_count)
_dash3.metric("📂 Study files", _file_count)
_dash4.metric("⭐ Average quiz score", f"{round(_avg_score)}%" if _avg_score is not None else "—")

_dash_left, _dash_right = st.columns([1.35, 1])
with _dash_left:
    st.markdown("""
    <div class="lm-panel">
      <h3>✨ Your learning journey</h3>
      <p>Choose a subject and topic below to start a focused study session. Your saved notes, uploaded materials and quiz history stay available in this app.</p>
    </div>
    """, unsafe_allow_html=True)
with _dash_right:
    _status = "AI providers configured" if ai_is_ready() else "Offline learning mode"
    st.markdown(f"""
    <div class="lm-panel">
      <h3>🤖 Learning assistant</h3>
      <p><span class="lm-dot"></span>{_status}<br/>Gemini is tried first, with Groq as backup when configured.</p>
    </div>
    """, unsafe_allow_html=True)
st.divider()
st.subheader("🧹 Demo Dashboard Reset")

if st.button("Reset Saved Notes & Quiz Attempts", type="secondary"):
    clear_all_saved_notes()
    clear_all_quiz_attempts()

    st.success("Saved notes and quiz attempts have been cleared!")
    st.rerun()


# =========================================================
# LEARNING SETUP
# =========================================================

st.header("📚 Start Your Learning Journey")

col1, col2 = st.columns(2)

with col1:
    name = st.text_input(
        "Student Name (Optional)",
        value=st.session_state.student
    )

    
subject_options = list(TOPICS.keys())
saved_subject = st.session_state.subject

subject_index = (
    subject_options.index(saved_subject)
    if saved_subject in subject_options
    else subject_options.index("Other")
)

subject_choice = st.selectbox(
    "Choose Subject",
    subject_options,
    index=subject_index
)

if subject_choice == "Other":
    subject = st.text_input(
        "Enter Your Subject",
        value=(
            saved_subject
            if saved_subject not in subject_options
            else ""
        ),
        placeholder="e.g. Physics, Biology, History..."
    )
else:
    subject = subject_choice

with col2:
    level = st.selectbox(
        "Learning Level",
        ["Beginner", "Intermediate", "Advanced"],
        index=[
            "Beginner", "Intermediate", "Advanced"
        ].index(st.session_state.level)
    )

    language = st.selectbox(
        "Preferred Language",
        ["English", "Hindi"],
        index=["English", "Hindi"].index(
            st.session_state.language
        )
    )


topic_options = TOPICS.get(subject, []) + ["Other / custom topic"]

all_topics = {
    topic
    for subject_name, topic_list in TOPICS.items()
    if subject_name != "Other"
    for topic in topic_list
}

if st.session_state.topic in topic_options:
    topic_index = topic_options.index(st.session_state.topic)
elif st.session_state.topic not in all_topics:
    topic_index = len(topic_options) - 1
else:
    topic_index = 0

topic_choice = st.selectbox(
    "Choose Topic",
    topic_options,
    index=topic_index
)

custom_topic = ""

if topic_choice == "Other / custom topic":
    custom_topic = st.text_input(
        "Enter your topic",
        value=(
            st.session_state.topic
            if st.session_state.topic not in all_topics
            else ""
        )
    )


if st.button("🚀 Start / Update Learning", type="primary"):
    final_topic = (
        custom_topic.strip()
        if topic_choice == "Other / custom topic"
        else topic_choice
    )

    if not final_topic:
        st.warning("Please enter a topic.")
    else:
        changed = (
            final_topic != st.session_state.topic
            or subject != st.session_state.subject
            or language != st.session_state.language
        )

        st.session_state.started = True
        st.session_state.student = name.strip()
        st.session_state.subject = subject
        st.session_state.topic = final_topic
        st.session_state.level = level
        st.session_state.language = language

        if changed:
            st.session_state.notes_editor = load_notes(
                subject, final_topic, language
            )

            st.session_state.quiz_questions = None
            st.session_state.quiz_result = None
            st.session_state.quiz_result_saved = False
            st.session_state.generated_flashcards = []
            st.session_state.study_plan = ""
            st.session_state.video_search_terms = []
            st.session_state.ai_file_result = {}
            st.session_state.tutor_messages = []

        st.markdown('<div class="lm-status-success">Learning session updated!</div>', unsafe_allow_html=True)


# =========================================================
# LEARNING SESSION
# =========================================================

if st.session_state.started:

    subject_now = st.session_state.subject
    topic_now = st.session_state.topic
    level_now = st.session_state.level
    language_now = st.session_state.language

    st.divider()
    st.header("📖 Your Learning Session")

    if st.session_state.student:
        st.write(f"Welcome, **{st.session_state.student}**!")
    else:
        st.write("Welcome to your learning session!")

    info1, info2, info3 = st.columns(3)

    info1.metric("Subject", subject_now)
    info2.metric("Topic", topic_now)
    info3.metric("Level", level_now)

    tab_learn, tab_tutor, tab_space, tab_quiz, tab_files = st.tabs([
        "📘 Learn",
        "👩‍🏫 AI Tutor",
        "📝 My Learning Space",
        "🧠 Quiz Practice",
        "📂 My Files"
    ])

    # =====================================================
    # LEARN TAB
    # =====================================================

    with tab_learn:

        st.subheader("📅 AI Study Plan")

        if st.button(
            "✨ Generate Study Plan",
            key="generate_plan"
        ):
            if not ai_is_ready():
                st.error("Connect AI first.")
            else:
                prompt = f"""
Create a practical study plan.

Subject: {subject_now}
Topic: {topic_now}
Level: {level_now}
Language: {language_now}

Include:
1. Learning objectives
2. Ordered study steps
3. Estimated study time
4. Practice activities
5. Self-assessment
"""

                try:
                    with st.spinner("Creating study plan..."):
                        st.session_state.study_plan = ask_ai(prompt)

                    st.success("Study plan generated!")

                except Exception as exc:
                    st.error(f"Study plan failed: {exc}")

        if st.session_state.study_plan:
            st.markdown(st.session_state.study_plan)

        st.divider()

        # -------------------------------------------------
        # AI NOTES GENERATOR
        # -------------------------------------------------

        st.subheader("🤖 AI Topic Notes")

        if st.button(
            "✨ Generate AI Notes",
            key="generate_topic_notes"
        ):
            if not ai_is_ready():
                offline_notes = offline_explanation_for(subject_now, topic_now, language_now)
                if offline_notes:
                    st.session_state.notes_editor = offline_notes
                    save_notes(subject_now, topic_now, language_now, offline_notes)
                    st.warning("Live AI is not connected. Showing fixed OFFLINE reference notes, not AI-generated notes.")
                else:
                    st.error("AI is not connected and no offline reference notes are available for this topic.")
            else:
                prompt = f"""
Create detailed and accurate educational study notes.

Subject: {subject_now}
Topic: {topic_now}
Learning level: {level_now}
Language: {language_now}

Use the following structure:

1. Introduction
2. Learning objectives
3. Important concepts
4. Detailed explanations
5. Important definitions
6. Examples with step-by-step explanations
7. Common mistakes
8. Quick revision summary
9. Five practice questions

Use clear headings and student-friendly language.
Explain difficult concepts simply.
Do not invent facts.
"""

                try:
                    with st.spinner(
                        "AI is generating your study notes..."
                    ):
                        generated = ask_ai(prompt)

                    st.session_state.notes_editor = generated

                    save_notes(
                        subject_now,
                        topic_now,
                        language_now,
                        generated
                    )

                    st.success(
                        "AI notes generated and automatically saved!"
                    )

                except Exception as exc:
                    offline_notes = offline_explanation_for(subject_now, topic_now, language_now)
                    if offline_notes:
                        st.session_state.notes_editor = offline_notes
                        save_notes(subject_now, topic_now, language_now, offline_notes)
                        st.warning("Live AI failed. Showing fixed OFFLINE reference notes, not AI-generated notes.")
                    else:
                        st.error(f"Notes generation failed: {exc}")

        st.divider()

        # -------------------------------------------------
        # VIDEO SUGGESTIONS
        # -------------------------------------------------

        st.subheader("▶️ Learning Video Suggestions")

        if st.button(
            "Suggest Video Searches",
            key="suggest_video_searches"
        ):
            if ai_is_ready():
                prompt = f"""
Suggest 3 useful YouTube search phrases.

Subject: {subject_now}
Topic: {topic_now}
Level: {level_now}
Language: {language_now}

Return one search phrase per line.
"""

                try:
                    with st.spinner("Preparing suggestions..."):
                        raw = ask_ai(prompt)

                    terms = [
                        re.sub(r"^[\s*\-0-9.)]+", "", line).strip()
                        for line in raw.splitlines()
                    ]

                    st.session_state.video_search_terms = [
                        term for term in terms if term
                    ][:3]

                except Exception as exc:
                    st.error(f"Video suggestions failed: {exc}")
            else:
                st.error("AI connection is required.")

        for term in st.session_state.video_search_terms:
            url = (
                "https://www.youtube.com/results?search_query="
                + quote_plus(term)
            )

            st.markdown(f"[▶️ {term}]({url})")

    # =====================================================
    # AI TUTOR — TEXT + OPTIONAL VOICE CHAT
    # =====================================================

    with tab_tutor:

        st.subheader("👩‍🏫 Ask Your AI Tutor")
        st.write(
            f"Ask anything about **{topic_now}** in **{subject_now}**. "
            "Type your question or use the microphone. You can also choose to hear tutor replies aloud."
        )
        st.caption(
            f"Level: {level_now} · Response language: {language_now} · "
            "Gemini primary with Groq backup"
        )

        voice_reply_enabled = st.toggle(
            "🔊 Enable spoken tutor replies",
            key="tutor_voice_enabled",
            help="When enabled, a Play voice reply button appears for the latest tutor answer."
        )

        if st.button("🧹 Clear Tutor Chat", key="clear_tutor_chat"):
            st.session_state.tutor_messages = []
            st.session_state.tutor_voice_transcript = ""
            st.rerun()

        for _message in st.session_state.tutor_messages:
            with st.chat_message(_message["role"]):
                st.markdown(_message["content"])

        # Text chat is always available.
        tutor_question = st.chat_input(
            f"Type your doubt about {topic_now}...",
            key="learnmate_tutor_input"
        )

        # Optional voice input: record, transcribe, review/edit, then send.
        st.markdown("**🎙️ Or ask by voice**")
        st.caption("Record your question. It will be transcribed so you can review or edit it before sending.")
        voice_recording = st.audio_input(
            "Record your question",
            key="learnmate_tutor_audio_input"
        )

        if voice_recording is not None and st.button("Convert voice to text", key="transcribe_tutor_audio"):
            if not get_groq_api_key():
                st.error("Voice transcription needs a GROQ_API_KEY in your local .env file. Text chat will still work.")
            else:
                try:
                    from groq import Groq
                    audio_bytes = voice_recording.getvalue()
                    transcription_client = Groq(api_key=get_groq_api_key(), timeout=60.0, max_retries=1)
                    transcription_options = {
                        "file": ("learnmate-question.wav", audio_bytes),
                        "model": "whisper-large-v3-turbo",
                        "response_format": "text"
                    }
                    language_codes = {
                        "English": "en", "Hindi": "hi", "Spanish": "es",
                        "French": "fr", "German": "de", "Japanese": "ja"
                    }
                    if language_now in language_codes:
                        transcription_options["language"] = language_codes[language_now]
                    with st.spinner("Converting your voice into text..."):
                        transcript = transcription_client.audio.transcriptions.create(**transcription_options)
                    st.session_state.tutor_voice_transcript = str(transcript).strip()
                    if not st.session_state.tutor_voice_transcript:
                        st.warning("I couldn't detect speech. Please record again or type your question.")
                    else:
                        st.rerun()
                except Exception as exc:
                    st.error(f"Voice transcription failed: {exc}")

        if st.session_state.tutor_voice_transcript:
            reviewed_transcript = st.text_area(
                "Review or edit your transcribed question before sending",
                value=st.session_state.tutor_voice_transcript,
                height=100
            )
            if st.button("Send voice question to Tutor", key="send_tutor_voice_question"):
                tutor_question = reviewed_transcript.strip()
                st.session_state.tutor_voice_transcript = ""

        if tutor_question:
            st.session_state.tutor_messages.append({
                "role": "user",
                "content": tutor_question
            })

            if not ai_is_ready():
                st.session_state.tutor_messages.append({
                    "role": "assistant",
                    "content": "AI is not connected yet. Please configure Gemini or Groq in your local .env file."
                })
            else:
                recent_messages = st.session_state.tutor_messages[-12:]
                conversation = "\n\n".join(
                    f"{item['role'].upper()}: {item['content']}"
                    for item in recent_messages
                )
                tutor_prompt = f"""
You are LearnMate, a patient, encouraging personal study tutor.

STUDENT CONTEXT:
Subject: {subject_now}
Current topic: {topic_now}
Learning level: {level_now}
Required response language: {language_now}

TEACHING RULES:
- Answer the student's latest question directly.
- Explain in simple, student-friendly language suitable for the stated level.
- Break difficult ideas into clear steps and use a small relevant example.
- For maths or coding, show the working or code and explain it.
- If the question is outside the current topic, still help briefly and connect it to the subject when useful.
- Ask one short check-for-understanding question when it would help.
- Respect the selected language. Do not invent facts.

RECENT CONVERSATION:
{conversation}

Respond to the latest STUDENT message.
"""
                try:
                    with st.spinner("Your AI tutor is thinking..."):
                        tutor_answer = ask_ai(tutor_prompt, max_output_tokens=1400)
                    st.session_state.tutor_messages.append({
                        "role": "assistant",
                        "content": tutor_answer
                    })
                except Exception as exc:
                    st.session_state.tutor_messages.append({
                        "role": "assistant",
                        "content": f"I couldn't answer just now. Please try again. Details: {exc}"
                    })
            st.rerun()

        # Spoken output is optional and initiated by the learner's click.
        if voice_reply_enabled and st.session_state.tutor_messages:
            latest_answer = next(
                (item["content"] for item in reversed(st.session_state.tutor_messages)
                 if item["role"] == "assistant"),
                ""
            )
            if latest_answer:
                if st.button("▶️ Play latest tutor reply", key="play_tutor_voice_reply"):
                    safe_text = json.dumps(latest_answer)
                    components.html(f"""
                    <div style="font-family:Arial,sans-serif;color:#25324b">
                      <button id="lmSpeak" style="padding:9px 14px;border:0;border-radius:9px;background:#7357d8;color:white;font-weight:600;cursor:pointer">🔊 Speak answer</button>
                      <button id="lmStop" style="padding:9px 14px;border:1px solid #cfd8ea;border-radius:9px;background:white;color:#25324b;cursor:pointer">Stop</button>
                      <script>
                        const answerText = {safe_text};
                        document.getElementById('lmSpeak').onclick = () => {{
                          if (!('speechSynthesis' in window)) {{ alert('Voice playback is not supported in this browser.'); return; }}
                          window.speechSynthesis.cancel();
                          const utterance = new SpeechSynthesisUtterance(answerText);
                          window.speechSynthesis.speak(utterance);
                        }};
                        document.getElementById('lmStop').onclick = () => window.speechSynthesis.cancel();
                      </script>
                    </div>
                    """, height=58)

    # =====================================================
    # MY LEARNING SPACE
    # =====================================================

    with tab_space:

        st.markdown(f"""
        <div class="lm-notes-banner">
          <h3>📝 My Learning Notes</h3>
          <p>Organise, edit, save and review your study notes in one spacious workspace.</p>
          <p><b>{subject_now}</b> &nbsp;›&nbsp; <b>{topic_now}</b> &nbsp;›&nbsp; {language_now}</p>
        </div>
        """, unsafe_allow_html=True)

        notes_value = st.text_area(
            "✍️ Write, paste, or edit your notes",
            key="notes_editor",
            height=430,
            placeholder="Add headings, key concepts, examples and revision points here..."
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("💾 Save Notes", type="primary"):
                if notes_value.strip():
                    save_notes(
                        subject_now,
                        topic_now,
                        language_now,
                        notes_value
                    )
                    st.success("Notes saved successfully!")
                else:
                    st.warning("Write notes first.")

        with col2:
            if notes_value.strip():
                safe_topic = re.sub(
                    r"[^a-zA-Z0-9_-]+",
                    "_",
                    topic_now
                )[:40]

                st.download_button(
                    "⬇️ Download Notes",
                    data=notes_value,
                    file_name=f"{safe_topic}_notes.txt",
                    mime="text/plain"
                )

        with col3:
            if st.button("🗑️ Delete Saved Notes"):
                delete_notes(
                    subject_now,
                    topic_now,
                    language_now
                )

                st.session_state.notes_editor = ""
                st.session_state.generated_flashcards = []

                st.success("Notes deleted.")
                st.rerun()

        if notes_value.strip():
            st.markdown("### 🌈 Your saved notes — colourful reading view")
            with st.container(border=True):
                render_colored_notes(notes_value)

        st.divider()
        notes_value = st.text_area(
    "✍️ Write, paste, or edit your notes",
    key="notes_editor",
    height=430,
    placeholder="Add headings, key concepts, examples and revision points here..."
)

        # -------------------------------------------------
        # AI FLASHCARDS
        # -------------------------------------------------

        st.subheader("🗂️ AI Flashcards")

        st.write(
            "Generate question-and-answer flashcards "
            "from your saved study notes."
        )

        if st.button(
            "✨ Generate AI Flashcards",
            key="make_flashcards"
        ):
            if not notes_value.strip():
                st.warning(
                    "Please write or generate notes first."
                )

            elif not ai_is_ready():
                st.error("AI connection is required.")

            else:
                prompt = f"""
Create exactly 10 educational flashcards
using ONLY the study notes below.

Subject: {subject_now}
Topic: {topic_now}
Level: {level_now}
Language: {language_now}

Return ONLY valid JSON in this format:

{{
  "cards": [
    {{
      "front": "Question",
      "back": "Answer"
    }}
  ]
}}

Requirements:
- Questions must be clear.
- Answers must be accurate.
- Use only information supported by the notes.
- Avoid repeated questions.
- Keep answers concise.

STUDY NOTES:
{notes_value[:12000]}
"""

                try:
                    with st.spinner(
                        "AI is creating your flashcards..."
                    ):
                        raw = ask_ai(prompt)
                        data = parse_json_response(raw)

                    cards = data.get("cards", [])
                    valid_cards = []

                    if isinstance(cards, list):
                        for card in cards[:10]:
                            if not isinstance(card, dict):
                                continue

                            front = str(
                                card.get("front", "")
                            ).strip()

                            back = str(
                                card.get("back", "")
                            ).strip()

                            if front and back:
                                valid_cards.append({
                                    "front": front,
                                    "back": back
                                })

                    if len(valid_cards) != 10:
                        raise ValueError(
                            "AI must generate 10 valid flashcards. "
                            "Please try again."
                        )

                    st.session_state.generated_flashcards = valid_cards

                    st.success("10 AI flashcards generated!")

                except Exception as exc:
                    st.error(
                        f"Flashcard generation failed: {exc}"
                    )

        if st.session_state.generated_flashcards:

            st.caption(
                f"{len(st.session_state.generated_flashcards)} "
                "AI-generated flashcards"
            )

            for index, card in enumerate(
                st.session_state.generated_flashcards,
                start=1
            ):
                with st.expander(
                    f"Flashcard {index}: {card['front']}"
                ):
                    st.write("**Answer:**")
                    st.write(card["back"])

    # =====================================================
    # AI QUIZ TAB - NO SAMPLE QUIZZES
    # =====================================================

    with tab_quiz:

        st.subheader("🧠 Quiz Practice")

        st.write(
            f"Subject: **{subject_now}** | "
            f"Topic: **{topic_now}** | "
            f"Level: **{level_now}**"
        )

        st.caption(
            "Live quizzes are generated by Gemini or Groq. If both are unavailable, "
            "a small, clearly labelled offline practice set may be offered for supported topics."
        )

        if st.button("✨ Generate Quiz", key="generate_ai_quiz"):
            st.session_state.quiz_questions = None
            st.session_state.quiz_result = None
            st.session_state.quiz_source = "AI"
            st.session_state.quiz_result_saved = False
            for answer_index in range(10):
                st.session_state.pop(f"ai_answer_{answer_index}", None)
            try:
                if not ai_is_ready():
                    raise RuntimeError("No AI API key is configured.")

                prompt = f"""Create exactly 5 multiple-choice questions for a student.
Subject: {subject_now}
Topic: {topic_now}
Level: {level_now}
Language: {language_now}
Return ONLY compact, valid JSON in this structure:
{{"questions":[{{"question":"short question","options":["A","B","C","D"],"answer":"exact option text","why":"one short sentence"}}]}}
Rules: exactly 10 distinct topic-relevant questions; four short, unique options each; exactly one correct answer matching an option exactly; concise questions and one-sentence explanations; no markdown fences or extra text. Keep the entire JSON response concise enough to fit within the output-token budget.
"""
                with st.spinner("AI is generating your 5-question quiz..."):
                    raw = ask_ai(
                        prompt, max_output_tokens=850,
                        response_validator=lambda response: safe_quiz_from_ai(response, expected_count=5)
                    )
                    questions = safe_quiz_from_ai(raw, expected_count=5)
                st.session_state.quiz_questions = questions
                st.session_state.quiz_source = "AI"
                st.success(f"Your 5-question AI quiz is ready via {st.session_state.get('last_ai_provider', 'AI')}!")
            except Exception as ai_error:
                offline = offline_quiz_for(subject_now, topic_now, language_now)
                if offline:
                    st.session_state.quiz_questions = offline
                    st.session_state.quiz_source = "Offline practice bank"
                    st.warning(
                        "Live AI could not generate this quiz. You are seeing fixed, pre-written "
                        "OFFLINE PRACTICE questions, not live AI-generated content. "
                        f"Reason: {ai_error}"
                    )
                else:
                    st.session_state.quiz_questions = None
                    st.error(
                        "Quiz generation failed and no offline question set is available for this exact topic. "
                        "Please check API keys/quotas or choose a supported offline topic. "
                        f"Details: {ai_error}"
                    )

        quiz_questions = st.session_state.quiz_questions

        if quiz_questions:

            with st.form("ai_quiz_form"):

                answers = []

                for index, item in enumerate(quiz_questions):

                    selected = st.radio(
                        f"Q{index + 1}. {item['question']}",
                        item["options"],
                        key=f"ai_answer_{index}"
                    )

                    answers.append(selected)

                submitted = st.form_submit_button(
                    "Submit Quiz"
                )

                if submitted:
                    score_summary = score_quiz(quiz_questions, answers)
                    score = score_summary["score"]

                    st.session_state.quiz_result = {
                        "score": score,
                        "total": len(quiz_questions),
                        "answers": answers,
                        "questions": quiz_questions
                    }
                    if not st.session_state.get("quiz_result_saved", False):
                        save_quiz_attempt(
                            subject_now, topic_now, level_now, language_now,
                            score, len(quiz_questions), st.session_state.get("quiz_source", "AI")
                        )
                        st.session_state.quiz_result_saved = True

            result = st.session_state.quiz_result

            if result:

                st.divider()
                st.subheader("📊 Your Quiz Result")
                st.caption(f"Question source: {st.session_state.get('quiz_source', 'AI')}")

                st.metric(
                    "Your Score",
                    f"{result['score']}/{result['total']}"
                )

                percentage = (
                    result["score"] / result["total"] * 100
                )

                st.progress(int(percentage))

                if result["score"] == result["total"]:
                    st.success("Excellent! All answers are correct.")
                elif result["score"] > 0:
                    st.info("Good attempt! Review the explanations.")
                else:
                    st.warning("Keep practising and try again.")

                for index, item in enumerate(
                    result["questions"]
                ):
                    chosen = result["answers"][index]

                    correct = chosen == item["answer"]

                    label = (
                        "Correct"
                        if correct
                        else "Review your answer"
                    )

                    with st.expander(
                        f"Q{index + 1}: {label}"
                    ):
                        st.write(f"Your answer: {chosen}")
                        st.write(
                            f"Correct answer: {item['answer']}"
                        )
                        st.write(
                            f"Explanation: {item['why']}"
                        )

        else:
            st.info("Click Generate Quiz to start a practice session.")

        with st.expander("📈 Saved quiz progress", expanded=False):
            history = load_quiz_history()
            if history:
                for index, row in enumerate(history, start=1):
                    with st.expander(f"Quiz Attempt {index}"):
                        for key, value in dict(row).items():
                           st.write(f"**{key}:** {value}")   
            else:
                st.caption("No quiz attempts saved yet. Your results will appear here after submission.")

    # =====================================================
    # MY FILES TAB
    # =====================================================

    with tab_files:

        st.subheader("📂 Upload Study Materials")

        st.write(
            "Supported: JPG, PNG, PDF, PPTX, MP4, MOV and WEBM. "
            "Maximum size: 25 MB per file."
        )

        selected_files = st.file_uploader(
            "Choose files from your device",
            type=sorted(ALLOWED_EXTENSIONS),
            accept_multiple_files=True,
            key="study_file_uploader"
        )

        if selected_files and st.button(
            "Save Uploaded Files",
            key="save_uploads",
            type="primary"
        ):
            successes = []
            failures = []

            for uploaded_file in selected_files:
                try:
                    ok, message = save_upload(
                        subject_now,
                        topic_now,
                        uploaded_file
                    )

                    if ok:
                        successes.append(message)
                    else:
                        failures.append(message)

                except Exception as exc:
                    failures.append(
                        f"{uploaded_file.name}: {exc}"
                    )

            if successes:
                st.success(
                    "Saved: " + ", ".join(successes)
                )

            for failure in failures:
                st.error(failure)

        st.divider()
        st.subheader("📚 My Saved Files")

        saved_files = list_uploads(
            subject_now,
            topic_now
        )

        if not saved_files:
            st.info("No files saved for this topic yet.")

        for record in saved_files:

            file_path = (
                UPLOAD_DIR /
                Path(record["stored_name"]).name
            )

            with st.expander(
                f"{record['original_name']} · "
                f"{human_size(record['size_bytes'])}"
            ):

                if not file_path.exists():
                    st.error(
                        "This file is missing from the uploads folder."
                    )

                else:
                    raw_file = file_path.read_bytes()
                    ext = record["extension"]

                    if ext in {"jpg", "jpeg", "png"}:
                        st.image(
                            raw_file,
                            caption=record["original_name"],
                            use_container_width=True
                        )

                    elif ext in {"mp4", "mov", "webm"}:
                        st.video(raw_file)

                        st.caption(
                            "Video playback is supported. "
                            "Automatic video analysis is not included."
                        )

                    elif ext == "pdf":
                        st.info("PDF saved.")

                        preview = extract_text_from_file(
                            file_path, ext
                        )

                        if preview.strip():
                            with st.expander(
                                "Preview extracted PDF text"
                            ):
                                st.markdown(
    f"""
    <div style="
        background-color: #ffffff;
        color: #222222;
        padding: 18px;
        border-radius: 10px;
        border: 1px solid #cccccc;
        white-space: pre-wrap;
        overflow-wrap: break-word;
        max-height: 450px;
        overflow-y: auto;
        font-size: 14px;
        line-height: 1.7;
    ">{html.escape(preview[:5000])}</div>
    """,
    unsafe_allow_html=True
)
                        else:
                            st.caption(
                                "No selectable PDF text found. "
                                "Scanned PDFs may need OCR."
                            )

                    elif ext == "pptx":
                        st.info("PowerPoint saved.")

                        preview = extract_text_from_file(
                            file_path, ext
                        )

                        if preview.strip():
                            with st.expander(
                                "Preview slide text"
                            ):
                                st.text(preview[:5000])
                        else:
                            st.caption(
                                "No slide text could be extracted."
                            )

                    mime_type = (
                        mimetypes.guess_type(
                            record["original_name"]
                        )[0]
                        or "application/octet-stream"
                    )

                    st.download_button(
                        "⬇️ Download File",
                        data=raw_file,
                        file_name=record["original_name"],
                        mime=mime_type,
                        key=f"download_{record['id']}"
                    )

                    # -------------------------------------
                    # AI FILE ANALYSIS
                    # -------------------------------------

                    if ext in {
                        "jpg", "jpeg", "png", "pdf", "pptx"
                    }:

                        if st.button(
                            "🤖 Analyze this file with AI",
                            key=f"analyze_{record['id']}"
                        ):

                            if not ai_is_ready():
                                st.error(
                                    "AI is not connected."
                                )

                            else:
                                try:
                                    with st.spinner(
                                        "AI is reading your study material..."
                                    ):

                                        if ext in {
                                            "jpg", "jpeg", "png"
                                        }:
                                            mime = (
                                                mimetypes.guess_type(
                                                    file_path.name
                                                )[0]
                                                or "image/png"
                                            )

                                            analysis = ask_ai(
                                                f"""
You are an expert, friendly study-material tutor. Analyze this educational image.

Subject: {subject_now}
Topic: {topic_now}
Student level: {level_now}
Reply language: {language_now}

Return a structured study guide with these sections:
1. QUICK SUMMARY (simple overview)
2. IMPORTANT TOPICS (bulleted key points)
3. EASY EXPLANATION (explain each visible concept step by step)
4. KEY TERMS / FORMULAS (where relevant)
5. EXAMPLES (simple examples based on the image)
6. PRACTICE QUESTIONS (3 questions, then a separate answer key)
7. UNCLEAR CONTENT (mention anything unreadable; never guess missing text)
""",
                                                image_bytes=raw_file,
                                                image_mime=mime
                                            )

                                        else:
                                            extracted = (
                                                extract_text_from_file(
                                                    file_path, ext
                                                )
                                            )

                                            if not extracted.strip():
                                                raise RuntimeError(
                                                    "No readable text "
                                                    "was extracted."
                                                )
                                            st.write("Extracted text length:", len(extracted))
                                            st.write("Contains while:", "while" in extracted.lower())
                                            st.write("Contains range:", "range" in extracted.lower())

                                            with st.expander("Check actual extracted content"):
                                               st.markdown(
    f"""
    <div style="
        background-color: white;
        color: black;
        padding: 18px;
        border-radius: 8px;
        white-space: pre-wrap;
        overflow-wrap: break-word;
        font-size: 14px;
        line-height: 1.7;
    ">
    {html.escape(extracted)}
    </div>
    """,
    unsafe_allow_html=True
)                        
                                            analysis = ask_ai(
                                                f"""
You are an expert, friendly study-material tutor. Analyze the uploaded {ext.upper()} file.

Subject: {subject_now}
Topic: {topic_now}
Student level: {level_now}
Reply language: {language_now}

Create a useful study guide using ONLY the supplied file content. Use clear headings:
1. QUICK SUMMARY
2. IMPORTANT TOPICS (bullets)
3. EASY EXPLANATION (beginner-friendly, step by step)
4. KEY TERMS / DEFINITIONS / FORMULAS
5. EXAMPLES (where relevant)
6. PRACTICE QUESTIONS (5 questions)
7. ANSWER KEY (short, accurate answers)
8. REVISION CHECKLIST
STRICT FILE READING RULES:
- Read the entire FILE CONTENT from beginning to end.
- Do not focus only on the Functions section.
- Include information from ALL sections of the uploaded file.
- The file content is the only source for file-based answers.
- Never say a topic is missing if it appears anywhere in FILE CONTENT.
- Accurately reproduce definitions and examples from the file.
- Do not ignore the beginning or ending sections.
- If something is genuinely absent, clearly say it is not covered.

FILE CONTENT:
{extracted}
"""
                                            )

                                    st.session_state.ai_file_result[
                                        str(record["id"])
                                    ] = analysis

                                    st.success(
                                        "File analysis completed!"
                                    )

                                except Exception as exc:
                                    st.error(
                                        f"File analysis failed: {exc}"
                                    )

                    result_for_file = (
                        st.session_state.ai_file_result.get(
                            str(record["id"])
                        )
                    )

                    if result_for_file:
                        st.markdown("""<div class="lm-file-result"><h3>🤖 AI Study Material Analysis</h3><p>Your file has been converted into a revision-friendly study guide.</p></div>""", unsafe_allow_html=True)
                        st.markdown(result_for_file)

                        st.divider()
                        st.markdown("**💬 Ask AI about this file**")
                        st.caption("Ask follow-up questions. The tutor will use this file's analysis as context.")
                        file_chat_key = str(record["id"])
                        chat_history = st.session_state.ai_file_chat.setdefault(file_chat_key, [])
                        for chat_item in chat_history:
                            with st.chat_message(chat_item["role"]):
                                st.markdown(chat_item["content"])

                        q_col, send_col = st.columns([5, 1])
                        with q_col:
                            file_question = st.text_input(
                                "Ask a question about this uploaded file",
                                key=f"file_question_{record['id']}",
                                placeholder="e.g. Explain the second topic with an example...",
                                label_visibility="collapsed"
                            )
                        with send_col:
                            send_file_question = st.button("Send", key=f"send_file_question_{record['id']}", use_container_width=True)

                        if send_file_question:
                            if not file_question.strip():
                                st.warning("Please type a question first.")
                            elif not ai_is_ready():
                                st.error("AI is not connected.")
                            else:
                                chat_history.append({"role": "user", "content": file_question.strip()})
                                recent_chat = chat_history[-8:]
                                transcript = "\n".join(
                                    f"{item['role'].upper()}: {item['content']}" for item in recent_chat
                                )
                                followup_prompt = f"""You are LearnMate AI Tutor. Answer the student's question using the uploaded file analysis below as the main source. If the file does not contain the answer, clearly say so and distinguish general explanation from file content. Explain simply and step by step.
Subject: {subject_now}
Topic: {topic_now}
Level: {level_now}
Language: {language_now}

FILE ANALYSIS:
{result_for_file[:10000]}

RECENT CONVERSATION:
{transcript}

Give a helpful, clear answer and a small example when useful."""
                                try:
                                    with st.spinner("Your file tutor is preparing an answer..."):
                                        followup_answer = ask_ai(followup_prompt, max_output_tokens=1200)
                                    chat_history.append({"role": "assistant", "content": followup_answer})
                                    st.rerun()
                                except Exception as exc:
                                    chat_history.pop()
                                    st.error(f"Could not answer this file question: {exc}")

                if st.button(
                    "🗑️ Delete File",
                    key=f"delete_{record['id']}"
                ):
                    delete_upload(
                        record["id"],
                        record["stored_name"]
                    )

                    st.session_state.ai_file_result.pop(
                        str(record["id"]), None
                    )
                    st.session_state.ai_file_chat.pop(
                        str(record["id"]), None
                    )

                    st.success("File deleted.")
                    st.rerun()

else:
    st.info(
        "Choose a subject and topic, then click "
        "Start / Update Learning."
    )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "LearnMate AI · Local learning prototype · "
    "Notes, uploaded files and quiz history are stored in this app instance local data folder."
)
# =========================
# OLOSTEP WEB RESOURCE SEARCH
# =========================

st.divider()
st.subheader("🌐 Web Resource Search")
st.write("Find useful learning resources from across the web.")

olostep_key = os.getenv("OLOSTEP_API_KEY", "").strip()

if not olostep_key:
    try:
        olostep_key = st.secrets.get("OLOSTEP_API_KEY", "").strip()
    except Exception:
        pass

default_query = (
    f"{st.session_state.get('subject', 'General')} "
    f"{st.session_state.get('topic', 'learning')} "
    "tutorial study resources"
)

web_query = st.text_input(
    "What do you want to search?",
    value=default_query,
    key="olostep_search_query"
)



if st.button("🔎 Search Learning Resources", key="olostep_search_button"):
    if not olostep_key:
        st.warning("Please add OLOSTEP_API_KEY to your .env file.")
    elif not web_query.strip():
        st.warning("Please enter a search topic.")
    else:
        try:
            with st.spinner("Searching the web..."):
                import requests

                response = requests.post(
                    "https://api.olostep.com/v1/searches",
                    headers={
                        "Authorization": f"Bearer {olostep_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "query": web_query.strip(),
                        "limit": 5
                    },
                    timeout=45
                )

                response.raise_for_status()
                data = response.json()
                links = data.get("result", {}).get("links", [])

            if not links:
                st.info("No learning resources found. Try another topic.")
            else:
                st.success(f"Found {len(links)} learning resources.")

                for link in links[:5]:
                    if isinstance(link, dict):
                        title = link.get("title", "Learning Resource")
                        url = link.get("url", "")
                        description = link.get("description", "")
                    else:
                        title = getattr(link, "title", "Learning Resource")
                        url = getattr(link, "url", "")
                        description = getattr(link, "description", "")

                    if url:
                        st.markdown(f"**[{title}]({url})**")
                        if description:
                            st.write(description)
                        st.divider()

        except Exception as e:
            st.error(f"Olostep search failed: {type(e).__name__}: {e}")
