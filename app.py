import streamlit as st

st.set_page_config(
    page_title="Past Simple Multiple-Choice Drill",
    page_icon="📘",
    layout="centered",
)

QUESTIONS = [
    {
        "id": 1,
        "prompt": "Adam and India ________ to go to Ibiza on holiday last March.",
        "options": [
            "A) decide",
            "B) decides",
            "C) decided",
            "D) did decided",
        ],
        "correct": "C) decided",
        "right_feedback": "Spot on. 'Last March' points to a finished time in the past, so the regular past simple form 'decided' fits naturally.",
        "wrong_reasons": {
            "A) decide": "That's wrong because 'decide' is the base/present form, whereas 'last March' tells us the action happened at a finished time in the past.",
            "B) decides": "That's wrong because 'decides' is third-person singular present simple, which does not match a completed past event from 'last March'.",
            "D) did decided": "That's wrong because after 'did', the main verb stays in the base form ('decide'), never in the past form 'decided'.",
        },
    },
    {
        "id": 2,
        "prompt": "Her stepfather ________ their surname on Facebook, so he booked the tickets under the wrong name.",
        "options": [
            "A) check",
            "B) checked",
            "C) checking",
            "D) did checked",
        ],
        "correct": "B) checked",
        "right_feedback": "Well done. Both actions ('checked' and 'booked') happened in the past, so 'checked' is the right past simple verb.",
        "wrong_reasons": {
            "A) check": "That's wrong because 'check' is not in the past tense and does not match the past narrative ('booked the tickets').",
            "C) checking": "That's wrong because 'checking' is a present participle/-ing form and cannot stand alone as the main past verb here without an auxiliary.",
            "D) did checked": "That's wrong because 'did' is never followed by a past-tense verb like 'checked'—in positive past statements we just use 'checked'.",
        },
    },
    {
        "id": 3,
        "prompt": "Adam ________ to pay double the price for the flight, so he changed his surname instead.",
        "options": [
            "A) didn't want",
            "B) don't want",
            "C) wasn't want",
            "D) didn't wanted",
        ],
        "correct": "A) didn't want",
        "right_feedback": "Nice work. Past simple negatives use 'didn't + base verb' ('didn't want'), matching 'changed' in the second half of the sentence.",
        "wrong_reasons": {
            "B) don't want": "That's wrong because 'don't want' is present tense, whereas Adam made that choice in the past when he changed his surname.",
            "C) wasn't want": "That's wrong because 'wasn't want' is ungrammatical—you cannot use 'wasn't' directly in front of the base verb 'want'.",
            "D) didn't wanted": "That's wrong because after 'didn't', the verb must stay in its base form 'want', not past tense 'wanted'.",
        },
    },
    {
        "id": 4,
        "prompt": '"________ Kevin and Jeanette check the airport before they booked?" "No, they didn\'t."',
        "options": [
            "A) Do",
            "B) Does",
            "C) Were",
            "D) Did",
        ],
        "correct": "D) Did",
        "right_feedback": "Correct. Past simple yes/no questions with action verbs ('check') start with 'Did', which also matches the short answer 'No, they didn't.'",
        "wrong_reasons": {
            "A) Do": "That's wrong because 'Do' asks about the present or general habits, whereas 'before they booked' and 'didn't' show the question is about the past.",
            "B) Does": "That's wrong because 'Does' is present tense and only used with singular subjects, not 'Kevin and Jeanette' in a past event.",
            "C) Were": "That's wrong because 'Were' is a form of 'be' and cannot pair with the action verb 'check' in a standard past simple question like this.",
        },
    },
    {
        "id": 5,
        "prompt": "We ________ a taxi using an app yesterday morning, and it arrived in five minutes.",
        "options": [
            "A) call",
            "B) called",
            "C) calls",
            "D) calling",
        ],
        "correct": "B) called",
        "right_feedback": "Exactly right. 'Yesterday morning' sets the event in the completed past, so 'called' is the right past simple form.",
        "wrong_reasons": {
            "A) call": "That's wrong because 'call' is the base/present form, not the past simple needed for 'yesterday morning'.",
            "C) calls": "That's wrong because 'calls' is present simple for third-person singular ('he/she/it'), not 'We' in the past.",
            "D) calling": "That's wrong because 'calling' is an '-ing' form and cannot act on its own as the past simple verb for a completed action yesterday.",
        },
    },
    {
        "id": 6,
        "prompt": "I studied until late ________, not today.",
        "options": [
            "A) the day before yesterday",
            "B) the last week",
            "C) the last month",
            "D) tomorrow",
        ],
        "correct": "A) the day before yesterday",
        "right_feedback": "Spot on. 'The day before yesterday' is a natural past time expression that contrasts cleanly with 'not today'.",
        "wrong_reasons": {
            "B) the last week": "That's wrong because in English we say 'last week' without 'the'—adding 'the' before 'last week' is unnatural/incorrect here.",
            "C) the last month": "That's wrong because we say 'last month' without 'the' for a past time phrase, and 'until late last month' doesn't fit a single study session against 'not today'.",
            "D) tomorrow": "That's wrong because 'tomorrow' refers to the future, which clashes with the past-tense verb 'studied' and 'not today'.",
        },
    },
    {
        "id": 7,
        "prompt": "They ________ in 2017, and they still talk about that trip every summer.",
        "options": [
            "A) travel",
            "B) travelling",
            "C) travelled",
            "D) did travel",
        ],
        "correct": "C) travelled",
        "right_feedback": "Great job. 'In 2017' marks a finished past year, so the past simple 'travelled' is the right choice.",
        "wrong_reasons": {
            "A) travel": "That's wrong because 'travel' is present/base form, whereas 'in 2017' refers to a completed trip in the past.",
            "B) travelling": "That's wrong because 'travelling' alone is not a complete past simple verb for 'in 2017'.",
            "D) did travel": "That's wrong because 'did travel' is emphatic/question/negative usage—in a plain past statement about 2017, 'travelled' is the standard form.",
        },
    },
    {
        "id": 8,
        "prompt": '"Did you play a computer game last night?" "No, I ________."',
        "options": [
            "A) didn't played",
            "B) didn't",
            "C) don't",
            "D) wasn't",
        ],
        "correct": "B) didn't",
        "right_feedback": "Right choice. For a negative short answer to a 'Did you...' question about an action verb ('play'), 'No, I didn't.' is the natural response.",
        "wrong_reasons": {
            "A) didn't played": "That's wrong because even if you wrote the full clause, 'didn't' is followed by the base verb 'play', never 'played'—and short answers simply end with 'didn't'.",
            "C) don't": "That's wrong because 'don't' is present tense, whereas the question asked about 'last night'.",
            "D) wasn't": "That's wrong because the question used the auxiliary 'Did' with the action verb 'play', so the matching short answer uses 'didn't', not 'wasn't'.",
        },
    },
    {
        "id": 9,
        "prompt": "When Adam ________ the mistake, he phoned the airline to fix the booking.",
        "options": [
            "A) realise",
            "B) realises",
            "C) realised",
            "D) realising",
        ],
        "correct": "C) realised",
        "right_feedback": "Well done. Both noticing the mistake ('realised') and phoning the airline ('phoned') happened as past sequence events, so 'realised' is right.",
        "wrong_reasons": {
            "A) realise": "That's wrong because 'realise' is not in the past simple and fails to match the past action 'phoned'.",
            "B) realises": "That's wrong because 'realises' is present simple, whereas the story takes place in the past ('phoned the airline').",
            "D) realising": "That's wrong because 'realising' is an '-ing' form and cannot serve on its own as the past simple verb here.",
        },
    },
    {
        "id": 10,
        "prompt": "We watched football on TV ________, not *the* last week.",
        "options": [
            "A) last week",
            "B) the last summer",
            "C) ago three days",
            "D) yesterday since",
        ],
        "correct": "A) last week",
        "right_feedback": "Correct. 'Last week' is the exact, natural past time expression here (without 'the').",
        "wrong_reasons": {
            "B) the last summer": "That's wrong because 'last summer' does not take 'the' in this time expression, and it doesn't match 'not *the* last week'.",
            "C) ago three days": "That's wrong because in English the word order is 'three days ago', not 'ago three days'.",
            "D) yesterday since": "That's wrong because 'yesterday since' is not a valid English time phrase.",
        },
    },
]

st.markdown(
    """
    <style>
    .block-container {
        max-width: 780px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    .hero-card {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        color: #F8FAFC;
        padding: 1.5rem 1.75rem;
        border-radius: 14px;
        border: 1px solid #334155;
        margin-bottom: 1.25rem;
    }
    .hero-title {
        font-size: 1.65rem;
        font-weight: 800;
        margin: 0 0 0.35rem 0;
        letter-spacing: -0.02em;
    }
    .hero-sub {
        color: #CBD5E1;
        font-size: 0.98rem;
        margin: 0;
    }
    .q-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1.15rem 1.35rem 0.65rem 1.35rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    .q-badge {
        display: inline-block;
        background: #EFF6FF;
        color: #1D4ED8;
        font-weight: 700;
        font-size: 0.8rem;
        padding: 0.2rem 0.6rem;
        border-radius: 999px;
        margin-bottom: 0.45rem;
    }
    .q-text {
        font-size: 1.08rem;
        font-weight: 600;
        color: #0F172A;
        line-height: 1.5;
        margin-bottom: 0.5rem;
    }
    .fb-right {
        background: #F0FDF4;
        border-left: 4px solid #16A34A;
        color: #14532D;
        padding: 0.8rem 1rem;
        border-radius: 8px;
        margin-top: 0.4rem;
        margin-bottom: 0.6rem;
        font-size: 0.95rem;
        line-height: 1.48;
    }
    .fb-wrong {
        background: #FEF2F2;
        border-left: 4px solid #DC2626;
        color: #7F1D1D;
        padding: 0.8rem 1rem;
        border-radius: 8px;
        margin-top: 0.4rem;
        margin-bottom: 0.6rem;
        font-size: 0.95rem;
        line-height: 1.48;
    }
    .score-banner {
        background: linear-gradient(135deg, #1E3A8A 0%, #1D4ED8 100%);
        color: #FFFFFF;
        padding: 1.35rem 1.6rem;
        border-radius: 12px;
        margin-top: 1rem;
        margin-bottom: 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "submitted" not in st.session_state:
    st.session_state.submitted = False
if "reset_counter" not in st.session_state:
    st.session_state.reset_counter = 0


def reset_quiz() -> None:
    st.session_state.submitted = False
    st.session_state.reset_counter += 1


st.markdown(
    """
    <div class="hero-card">
        <div class="hero-title">📘 Past Simple Multiple-Choice Drill</div>
        <p class="hero-sub">Answer all 10 questions below, then click <b>Check All Answers</b> to review your results and feedback.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

top_col1, top_col2 = st.columns([3, 1])
with top_col1:
    student_name = st.text_input(
        "Student Name (optional)",
        placeholder="Enter your name...",
        key=f"student_name_{st.session_state.reset_counter}",
    )
with top_col2:
    st.write("")
    st.write("")
    st.button("Reset Quiz", on_click=reset_quiz, use_container_width=True)

answered_count = 0
user_answers = {}

for q in QUESTIONS:
    qid = q["id"]
    widget_key = f"q_{qid}_{st.session_state.reset_counter}"

    st.markdown(
        f"""
        <div class="q-card">
            <span class="q-badge">Question {qid} of {len(QUESTIONS)}</span>
            <div class="q-text">{qid}. {q['prompt']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    choice = st.radio(
        label=f"Select an option for Question {qid}",
        options=q["options"],
        index=None,
        key=widget_key,
        label_visibility="collapsed",
        disabled=st.session_state.submitted,
    )
    user_answers[qid] = choice
    if choice is not None:
        answered_count += 1

    if st.session_state.submitted:
        if choice == q["correct"]:
            st.markdown(
                f'<div class="fb-right"><b>Correct ({q["correct"]}):</b> {q["right_feedback"]}</div>',
                unsafe_allow_html=True,
            )
        else:
            why_wrong = q["wrong_reasons"].get(
                choice,
                "That choice does not fit the past simple tense or time phrase in the sentence.",
            )
            st.markdown(
                f'<div class="fb-wrong"><b>Wrong — you chose {choice}.</b> {why_wrong}<br>'
                f'<b>Correct answer:</b> {q["correct"]}</div>',
                unsafe_allow_html=True,
            )

st.divider()

progress_val = answered_count / len(QUESTIONS)
st.progress(progress_val, text=f"Answered {answered_count} of {len(QUESTIONS)} questions")

if not st.session_state.submitted:
    if st.button("Check All Answers", type="primary", use_container_width=True):
        if answered_count < len(QUESTIONS):
            missing = [str(q["id"]) for q in QUESTIONS if user_answers[q["id"]] is None]
            st.warning(f"Please answer all 10 questions before submitting. Unanswered: Question {', '.join(missing)}.")
        else:
            st.session_state.submitted = True
            st.rerun()
else:
    score = sum(1 for q in QUESTIONS if user_answers[q["id"]] == q["correct"])
    pct = int(round((score / len(QUESTIONS)) * 100))
    display_name = student_name.strip() if student_name.strip() else "Student"

    if score == 10:
        remark = "Full marks—all 10 past simple items are spot on."
    elif score >= 8:
        remark = "Strong work—check the red feedback boxes above to review the ones you missed."
    elif score >= 5:
        remark = "Solid attempt—read through the explanations for each incorrect item and try again."
    else:
        remark = "Review the past simple forms, 'did/didn't' rules, and time phrases above, then click Try Again."

    st.markdown(
        f"""
        <div class="score-banner">
            <div style="font-size:1.35rem;font-weight:800;margin-bottom:0.3rem;">
                {display_name}'s Result: {score} / {len(QUESTIONS)} ({pct}%)
            </div>
            <div style="font-size:0.98rem;color:#DBEAFE;">{remark}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.button("Try Again", type="primary", on_click=reset_quiz, use_container_width=True)
