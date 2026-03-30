"""
Sleep Routine & Morning Alertness Survey
Fundamentals of Programming - 4BUIS008C
Streamlit Web Version
"""

import streamlit as st
import datetime
import json
import csv
import os
import re

# ─────────────────────────────────────────────
# VARIABLE TYPES (covers all 10 required types)
# ─────────────────────────────────────────────
SURVEY_TITLE: str = "Sleep Routine & Morning Alertness Survey"
MAX_SCORE: int = 45
PASSING_THRESHOLD: float = 0.5        # float
QUESTIONS_FILE: str = "questions.json"
DEBUG_MODE: bool = False               # bool

OPTIONS: tuple = ("Never", "Rarely", "Often", "Very often")   # tuple
SCORE_RANGE: range = range(0, MAX_SCORE + 1)                   # range

PSYCHOLOGICAL_STATES: dict = {        # dict
    (0, 7):  ("Excellent Sleep Routine", "🌟", "Your sleep habits are outstanding. Keep it up!", "#2e7d32"),
    (8, 15): ("Good Sleep Routine", "✅", "Mostly healthy habits with minor room for improvement.", "#388e3c"),
    (16, 22): ("Moderate Consistency", "⚖️", "Some inconsistencies; small adjustments recommended.", "#f57c00"),
    (23, 30): ("Poor Sleep Habits", "⚠️", "Noticeable disruptions; consider a bedtime routine.", "#e65100"),
    (31, 37): ("Significant Sleep Issues", "🔴", "Sleep quality is suffering; seek guidance.", "#c62828"),
    (38, 45): ("Severe Sleep Disruption", "🚨", "Serious impact on health; professional help advised.", "#b71c1c"),
}

ALLOWED_SAVE_FORMATS: set = {"txt", "csv", "json"}             # set
FROZEN_FORMATS: frozenset = frozenset({"txt", "csv", "json"})  # frozenset

HARDCODED_QUESTIONS: list = [          # list
    {"q": "Do you go to bed at the same time every night?",      "reverse": True},
    {"q": "Do you wake up at the same time every morning?",      "reverse": True},
    {"q": "Do you feel sleepy during the day?",                  "reverse": False},
    {"q": "Do you use your phone or screen before sleep?",       "reverse": False},
    {"q": "Do you fall asleep within 20 minutes of lying down?", "reverse": True},
    {"q": "Do you wake up during the night?",                    "reverse": False},
    {"q": "Do you feel refreshed when you wake up?",             "reverse": True},
    {"q": "Do you hit the snooze button multiple times?",        "reverse": False},
    {"q": "Do you feel alert within 30 minutes after waking?",   "reverse": True},
    {"q": "Do you struggle to get out of bed?",                  "reverse": False},
    {"q": "Do you drink caffeine in the 6 hours before bed?",    "reverse": False},
    {"q": "Do you have a consistent bedtime routine?",           "reverse": True},
    {"q": "Do you feel mentally foggy in the morning?",          "reverse": False},
    {"q": "Do you wake up naturally before your alarm?",         "reverse": True},
    {"q": "Do you feel tired even after 7-8 hours of sleep?",    "reverse": False},
]


# ─────────────────────────────────────────────
# FUNCTIONS
# ─────────────────────────────────────────────

def validate_name(name: str) -> bool:
    """Validates name — only letters, hyphens, apostrophes, spaces allowed."""
    if not name or not name.strip():
        return False
    allowed_pattern = re.compile(r"^[a-zA-Z\s'\-]+$")
    for char in name:       # for loop as required
        if char.isdigit():
            return False
    return bool(allowed_pattern.match(name))


def validate_date_of_birth(dob: str) -> bool:
    """Validates date of birth in DD-MM-YYYY format."""
    try:
        datetime.datetime.strptime(dob, "%d-%m-%Y")
        return True
    except ValueError:
        return False


def validate_student_id(sid: str) -> bool:
    """Validates student ID — only digits allowed."""
    if not sid or not sid.strip():
        return False
    for char in sid:        # for loop as required
        if not char.isdigit():
            return False
    return True


def get_psychological_state(score: int) -> tuple:
    """Returns psychological state info based on the total score."""
    for (low, high), info in PSYCHOLOGICAL_STATES.items():
        if low <= score <= high:
            return info
    return ("Unknown", "❓", "Could not determine state.", "#555")


def load_questions_from_file(filepath: str) -> list:
    """Loads survey questions from a JSON file."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    except (FileNotFoundError, json.JSONDecodeError):
        return HARDCODED_QUESTIONS


def calculate_score(answers: list, questions: list) -> int:
    """Calculates the total score from answers."""
    total: int = 0
    for i, answer in enumerate(answers):
        pts = OPTIONS.index(answer)
        if questions[i].get("reverse", False):
            pts = 3 - pts
        total += pts
    return total


def generate_result_file(record: dict, fmt: str) -> bytes:
    """Generates file content as bytes for download."""
    fmt = fmt.lower()

    if fmt == "json":
        content = json.dumps([record], indent=4, ensure_ascii=False)
        return content.encode("utf-8")

    elif fmt == "csv":
        import io
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=record.keys())
        writer.writeheader()
        writer.writerow(record)
        return output.getvalue().encode("utf-8")

    elif fmt == "txt":
        lines = ["=" * 50 + "\n"]
        for key, value in record.items():
            lines.append(f"{key}: {value}\n")
        lines.append("=" * 50 + "\n")
        return "".join(lines).encode("utf-8")

    return b""


# ─────────────────────────────────────────────
# STREAMLIT UI
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Sleep Survey",
    page_icon="🌙",
    layout="centered"
)

# Custom CSS
st.markdown("""
<style>
    .main-title {
        text-align: center;
        font-size: 2rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        text-align: center;
        color: #888;
        margin-bottom: 2rem;
    }
    .result-box {
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        margin: 1rem 0;
    }
    .score-big {
        font-size: 3rem;
        font-weight: 700;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">🌙 Sleep Routine Survey</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Fundamentals of Programming — 4BUIS008C</div>', unsafe_allow_html=True)

# ── TABS ──
tab1, tab2 = st.tabs(["📋 New Survey", "📊 Previous Results"])

# ══════════════════════════════════════════════
# TAB 1 — NEW SURVEY
# ══════════════════════════════════════════════
with tab1:

    # Question source
    st.subheader("⚙️ Question Source")
    q_source = st.radio(
        "Load questions from:",
        ["Built-in questions", f"External file ({QUESTIONS_FILE})"],
        horizontal=True
    )
    if q_source.startswith("External"):
        questions = load_questions_from_file(QUESTIONS_FILE)
        st.success(f"Loaded {len(questions)} questions from `{QUESTIONS_FILE}`")
    else:
        questions = HARDCODED_QUESTIONS

    st.divider()

    # Personal info
    st.subheader("👤 Personal Information")

    name = st.text_input("Full Name", placeholder="e.g. John Smith, O'Connor, Smith-Jones")
    dob  = st.text_input("Date of Birth", placeholder="DD-MM-YYYY  e.g. 15-03-2003")
    sid  = st.text_input("Student ID", placeholder="Digits only  e.g. 123456")

    # Live validation feedback
    name_ok = validate_name(name) if name else None
    dob_ok  = validate_date_of_birth(dob) if dob else None
    sid_ok  = validate_student_id(sid) if sid else None

    if name and not name_ok:
        st.error("⚠️ Name may only contain letters, spaces, hyphens (-) and apostrophes (').")
    if dob and not dob_ok:
        st.error("⚠️ Invalid date. Use DD-MM-YYYY format (e.g. 15-03-2003).")
    if sid and not sid_ok:
        st.error("⚠️ Student ID must contain digits only.")

    st.divider()

    # Questions
    st.subheader("📋 Survey Questions")
    st.caption("Answer all 15 questions below.")

    answers = []
    all_answered = True

    for i, q in enumerate(questions):
        choice = st.radio(
            f"**Q{i+1}.** {q['q']}",
            list(OPTIONS),
            key=f"q_{i}",
            horizontal=True,
            index=None
        )
        if choice is None:
            all_answered = False
        answers.append(choice)

    st.divider()

    # Submit
    if st.button("Submit Survey ✨", type="primary", use_container_width=True):

        # Validation checks
        errors = []
        if not name or not name_ok:
            errors.append("Please enter a valid full name.")
        if not dob or not dob_ok:
            errors.append("Please enter a valid date of birth (DD-MM-YYYY).")
        if not sid or not sid_ok:
            errors.append("Please enter a valid student ID (digits only).")
        if not all_answered:
            errors.append("Please answer all questions before submitting.")

        if errors:
            for e in errors:
                st.error(f"⚠️ {e}")
        else:
            # Calculate score
            score = calculate_score(answers, questions)
            state_name, emoji, description, color = get_psychological_state(score)
            pct = round((score / MAX_SCORE) * 100)

            # Show result
            st.success("Survey completed! ✅")
            st.markdown(f"""
            <div class="result-box" style="background:{color}22; border: 2px solid {color};">
                <div style="font-size:3rem;">{emoji}</div>
                <div class="score-big" style="color:{color};">{score} / {MAX_SCORE}</div>
                <div style="font-size:1.3rem; font-weight:600; margin:0.5rem 0;">{state_name}</div>
                <div style="color:#555;">{description}</div>
            </div>
            """, unsafe_allow_html=True)

            st.progress(pct / 100, text=f"Score: {pct}% of maximum")

            # Save / Download
            st.divider()
            st.subheader("💾 Save Results")

            record = {
                "name": name,
                "dob": dob,
                "student_id": sid,
                "score": score,
                "max_score": MAX_SCORE,
                "state": f"{emoji} {state_name} — {description}",
                "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }

            col1, col2, col3 = st.columns(3)

            with col1:
                st.download_button(
                    "⬇️ Download JSON",
                    data=generate_result_file(record, "json"),
                    file_name="results.json",
                    mime="application/json",
                    use_container_width=True
                )
            with col2:
                st.download_button(
                    "⬇️ Download CSV",
                    data=generate_result_file(record, "csv"),
                    file_name="results.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            with col3:
                st.download_button(
                    "⬇️ Download TXT",
                    data=generate_result_file(record, "txt"),
                    file_name="results.txt",
                    mime="text/plain",
                    use_container_width=True
                )

# ══════════════════════════════════════════════
# TAB 2 — PREVIOUS RESULTS
# ══════════════════════════════════════════════
with tab2:
    st.subheader("📊 Load Previous Results")

    fmt_choice = st.selectbox("File format", ["JSON", "CSV", "TXT"])
    uploaded = st.file_uploader(
        f"Upload your results file (.{fmt_choice.lower()})",
        type=[fmt_choice.lower()]
    )

    if uploaded:
        fmt = fmt_choice.lower()
        try:
            if fmt == "json":
                records = json.load(uploaded)
                if not isinstance(records, list):
                    records = [records]
                st.success(f"Found {len(records)} result(s).")
                for i, r in enumerate(records, 1):
                    with st.expander(f"Result #{i} — {r.get('name','?')} | Score: {r.get('score','?')}"):
                        for k, v in r.items():
                            st.write(f"**{k}:** {v}")

            elif fmt == "csv":
                import io
                content = uploaded.read().decode("utf-8")
                reader = csv.DictReader(io.StringIO(content))
                records = list(reader)
                st.success(f"Found {len(records)} result(s).")
                for i, r in enumerate(records, 1):
                    with st.expander(f"Result #{i} — {r.get('name','?')} | Score: {r.get('score','?')}"):
                        for k, v in r.items():
                            st.write(f"**{k}:** {v}")

            elif fmt == "txt":
                content = uploaded.read().decode("utf-8")
                st.text(content)

        except Exception as e:
            st.error(f"Could not read file: {e}")
    else:
        st.info("Upload a previously saved results file to view it here.")
