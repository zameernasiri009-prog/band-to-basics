import time
import streamlit as st

from curriculum import (
    LEVELS,
    get_grammar_topics_for_level,
    get_prompt_item,
    get_random_prompt_for_level,
)
from audio_engine import (
    text_to_speech_bytes,
    transcribe_audio_bytes,
    estimate_speech_metrics,
)
from evaluator_engine import evaluate_speech
from upgrade_engine import generate_phrase_and_idiom_upgrades
from memory_engine import (
    load_user_progress,
    record_session_result,
    get_due_mistakes,
    mark_mistake_practiced,
)

# ---------------------------------------------------------------------------
# Page Configuration & Styling
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Born to Basics — Guided English Speaking",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .main-banner {
        padding: 1.2rem 1.5rem;
        border-radius: 12px;
        background: linear-gradient(135deg, #102a43 0%, #243b53 100%);
        color: #ffffff;
        margin-bottom: 1.2rem;
    }
    .main-banner h1 {
        margin: 0;
        font-size: 2rem;
        letter-spacing: 0.4px;
    }
    .main-banner p {
        margin: 0.35rem 0 0 0;
        color: #d9e2ec;
        font-size: 1rem;
    }
    .prompt-card {
        padding: 1.25rem;
        border-radius: 10px;
        background-color: #f0f4f8;
        border-left: 6px solid #1f6feb;
        margin-bottom: 1rem;
        color: #102a43;
    }
    .target-badge {
        display: inline-block;
        padding: 0.25rem 0.65rem;
        border-radius: 6px;
        font-weight: 600;
        font-size: 0.85rem;
        margin-right: 0.5rem;
        margin-bottom: 0.4rem;
    }
    .badge-grammar { background-color: #dbeafe; color: #1e40af; }
    .badge-count { background-color: #dcfce7; color: #166534; }
    .badge-time { background-color: #fef3c7; color: #92400e; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Session State Initialization
# ---------------------------------------------------------------------------
def init_session_state() -> None:
    if "selected_level" not in st.session_state:
        st.session_state.selected_level = LEVELS[0]
    if "selected_grammar_id" not in st.session_state:
        topics = get_grammar_topics_for_level(LEVELS[0])
        st.session_state.selected_grammar_id = topics[0]["id"] if topics else ""
    if "prompt_index" not in st.session_state:
        st.session_state.prompt_index = 0
    if "mode" not in st.session_state:
        st.session_state.mode = "Guided Drill"
    if "show_fallback_question" not in st.session_state:
        st.session_state.show_fallback_question = False
    if "last_evaluation" not in st.session_state:
        st.session_state.last_evaluation = None
    if "last_upgrades" not in st.session_state:
        st.session_state.last_upgrades = None
    if "last_transcript" not in st.session_state:
        st.session_state.last_transcript = ""
    if "speech_start_ts" not in st.session_state:
        st.session_state.speech_start_ts = None
    if "active_review_mistake" not in st.session_state:
        st.session_state.active_review_mistake = None


init_session_state()


# ---------------------------------------------------------------------------
# Header Banner
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="main-banner">
        <h1>🎙️ Born to Basics</h1>
        <p>Step-by-step English speaking mastery — from your very first sentence to IELTS fluency.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Sidebar: Level Buttons, Mode Switcher & Progress Snapshot
# ---------------------------------------------------------------------------
with st.sidebar:
    st.subheader("1. Choose Your Level")
    for lvl in LEVELS:
        is_current = st.session_state.selected_level == lvl
        button_type = "primary" if is_current else "secondary"
        if st.button(lvl, key=f"lvl_btn_{lvl}", use_container_width=True, type=button_type):
            st.session_state.selected_level = lvl
            topics = get_grammar_topics_for_level(lvl)
            st.session_state.selected_grammar_id = topics[0]["id"] if topics else ""
            st.session_state.prompt_index = 0
            st.session_state.show_fallback_question = False
            st.session_state.last_evaluation = None
            st.session_state.last_upgrades = None
            st.session_state.active_review_mistake = None
            st.rerun()

    st.divider()
    st.subheader("2. Practice Mode")
    selected_mode = st.radio(
        "Select Mode",
        options=["Guided Drill", "Extended Speaking (1–5 Min)", "Mistake Review Queue"],
        index=["Guided Drill", "Extended Speaking (1–5 Min)", "Mistake Review Queue"].index(
            st.session_state.mode
        ),
        label_visibility="collapsed",
    )
    if selected_mode != st.session_state.mode:
        st.session_state.mode = selected_mode
        st.session_state.last_evaluation = None
        st.session_state.last_upgrades = None
        st.rerun()

    st.divider()
    progress = load_user_progress()
    due_mistakes = get_due_mistakes()
    st.subheader("3. Your Progress")
    col_p1, col_p2 = st.columns(2)
    col_p1.metric("Sessions", progress.get("total_sessions", 0))
    col_p2.metric("Avg Score", f"{progress.get('average_score', 0)}%")
    st.metric("Mistakes to Fix", len(due_mistakes))


# ---------------------------------------------------------------------------
# Mode 3: Mistake Review Queue
# ---------------------------------------------------------------------------
if st.session_state.mode == "Mistake Review Queue":
    st.header("🔁 Mistake Review Queue")
    st.caption(
        "Every grammar slip, missed target, or pronunciation flag is saved here until you speak it cleanly."
    )

    due_list = get_due_mistakes()
    if not due_list:
        st.success("Zero pending mistakes! Switch to Guided Drill or Extended Speaking to practice new targets.")
    else:
        for idx, item in enumerate(due_list):
            with st.expander(
                f"#{idx + 1} [{item.get('level', 'General')}] {item.get('category', 'Grammar')} — {item.get('issue_summary', '')}",
                expanded=(idx == 0),
            ):
                st.write(f"**What you said:** `{item.get('user_sentence', '')}`")
                st.write(f"**Target correction:** `{item.get('corrected_sentence', '')}`")
                st.write(f"**Rule reminder:** {item.get('explanation', '')}")

                practice_text = st.text_input(
                    "Say or type the corrected sentence accurately to clear this item:",
                    key=f"review_input_{item['id']}",
                )
                col_r1, col_r2 = st.columns([1, 1])
                with col_r1:
                    if st.button("🔊 Listen to Correct Sentence", key=f"tts_rev_{item['id']}"):
                        audio_bytes = text_to_speech_bytes(item.get("corrected_sentence", ""))
                        if audio_bytes:
                            st.audio(audio_bytes, format="audio/mp3")
                with col_r2:
                    if st.button("✅ Verify & Mark Practiced", key=f"verify_rev_{item['id']}", type="primary"):
                        if practice_text.strip():
                            passed = mark_mistake_practiced(item["id"], practice_text.strip())
                            if passed:
                                st.success("Clean match! Mistake cleared from your queue.")
                                time.sleep(0.6)
                                st.rerun()
                            else:
                                st.warning("Close, but not an exact match yet. Check every word and try again.")
                        else:
                            st.warning("Speak or enter the corrected sentence first.")
    st.stop()


# ---------------------------------------------------------------------------
# Active Prompt Resolution (Guided Drill & Extended Speaking)
# ---------------------------------------------------------------------------
current_level = st.session_state.selected_level
grammar_topics = get_grammar_topics_for_level(current_level)

if not grammar_topics:
    st.error(f"No grammar topics configured for level: {current_level}")
    st.stop()

grammar_labels = {t["id"]: f"{t['grammar_name']} — {t['topic_title']}" for t in grammar_topics}
selected_gid = st.session_state.selected_grammar_id
if selected_gid not in grammar_labels:
    selected_gid = grammar_topics[0]["id"]
    st.session_state.selected_grammar_id = selected_gid

col_top1, col_top2, col_top3 = st.columns([3, 1, 1])
with col_top1:
    chosen_gid = st.selectbox(
        "Target Grammar & Topic",
        options=list(grammar_labels.keys()),
        format_func=lambda gid: grammar_labels[gid],
        index=list(grammar_labels.keys()).index(selected_gid),
    )
    if chosen_gid != st.session_state.selected_grammar_id:
        st.session_state.selected_grammar_id = chosen_gid
        st.session_state.prompt_index = 0
        st.session_state.show_fallback_question = False
        st.session_state.last_evaluation = None
        st.session_state.last_upgrades = None
        st.rerun()

with col_top2:
    st.write("")
    st.write("")
    if st.button("➡️ Next Prompt", use_container_width=True):
        st.session_state.prompt_index += 1
        st.session_state.show_fallback_question = False
        st.session_state.last_evaluation = None
        st.session_state.last_upgrades = None
        st.rerun()

with col_top3:
    st.write("")
    st.write("")
    if st.button("🎲 Random Drill", use_container_width=True):
        rand_item = get_random_prompt_for_level(current_level)
        if rand_item:
            st.session_state.selected_grammar_id = rand_item["grammar_id"]
            st.session_state.prompt_index = rand_item["prompt_index"]
            st.session_state.show_fallback_question = False
            st.session_state.last_evaluation = None
            st.session_state.last_upgrades = None
            st.rerun()

prompt_data = get_prompt_item(
    level=current_level,
    grammar_id=st.session_state.selected_grammar_id,
    prompt_index=st.session_state.prompt_index,
)

# Determine sentence count & duration target based on mode
if st.session_state.mode == "Extended Speaking (1–5 Min)":
    duration_choice = st.select_slider(
        "Select Extended Speaking Target Duration",
        options=["1 Minute", "2 Minutes", "3 Minutes", "5 Minutes"],
        value="3 Minutes",
    )
    duration_minutes = int(duration_choice.split()[0])
    target_sentences = max(prompt_data.get("target_sentences", 3), duration_minutes * 4)
    target_duration_sec = duration_minutes * 60
    target_badge_text = f"Target: ~{target_sentences}+ sentences ({duration_choice} monologue)"
else:
    target_sentences = prompt_data.get("target_sentences", 1)
    target_duration_sec = prompt_data.get("target_seconds", 15)
    sentence_word = "sentence" if target_sentences == 1 else "sentences"
    target_badge_text = f"Exact Target: Speak {target_sentences} {sentence_word}"


# ---------------------------------------------------------------------------
# Prompt & Speaker Card
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="prompt-card">
        <span class="target-badge badge-grammar">Level: {current_level}</span>
        <span class="target-badge badge-grammar">Grammar: {prompt_data['grammar_name']}</span>
        <span class="target-badge badge-count">{target_badge_text}</span>
        <span class="target-badge badge-time">Suggested Pace: ~{target_duration_sec}s</span>
        <h3 style="margin-top:0.6rem; margin-bottom:0.4rem;">Topic: {prompt_data['topic_title']}</h3>
        <p style="font-size:1.1rem; margin-bottom:0.5rem;"><strong>Prompt:</strong> {prompt_data['prompt']}</p>
        <p style="font-size:0.95rem; color:#334e68; margin:0;">
            <strong>Grammar Pattern Formula:</strong> <code>{prompt_data['grammar_formula']}</code>
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Speaker Controls & Stuck/Fallback Question Button
col_spk1, col_spk2, col_spk3 = st.columns([1.2, 1.4, 1.4])

with col_spk1:
    if st.button("🔊 Listen to Prompt", use_container_width=True):
        spoken_text = f"{prompt_data['prompt']}. {target_badge_text}."
        audio_bytes = text_to_speech_bytes(spoken_text)
        if audio_bytes:
            st.audio(audio_bytes, format="audio/mp3", autoplay=True)
        else:
            st.info("Audio playback unavailable on this system—read the prompt card above.")

with col_spk2:
    if st.button("🆘 Stuck? Give Me a Grammar Question", use_container_width=True):
        st.session_state.show_fallback_question = not st.session_state.show_fallback_question

with col_spk3:
    if st.button("👂 Hear Model Answer", use_container_width=True):
        model_audio = text_to_speech_bytes(prompt_data.get("model_answer", ""))
        if model_audio:
            st.audio(model_audio, format="audio/mp3", autoplay=True)

if st.session_state.show_fallback_question:
    st.info(
        f"**Guided Question (using {prompt_data['grammar_name']}):** {prompt_data['fallback_question']}\n\n"
        f"**Starter Frame:** _{prompt_data['starter_frame']}_"
    )
    with st.expander("View Model Example"):
        st.write(prompt_data.get("model_answer", ""))


# ---------------------------------------------------------------------------
# Speaking Input Section (Microphone Recorder + Live Timer + Text Fallback)
# ---------------------------------------------------------------------------
st.subheader("🎤 Tap Speaker / Record Your Answer")

col_rec1, col_rec2 = st.columns([1, 1])
recorded_transcript = ""
measured_duration_sec = 0.0

with col_rec1:
    st.markdown("**Option A: Speak into Microphone**")
    audio_input = st.audio_input("Tap the mic icon to record your voice")
    if audio_input is not None:
        raw_bytes = audio_input.getvalue()
        with st.spinner("Transcribing every word..."):
            trans_result = transcribe_audio_bytes(raw_bytes)
        if trans_result.get("success"):
            recorded_transcript = trans_result.get("text", "")
            measured_duration_sec = trans_result.get("duration_sec", 0.0)
            st.success(f"Captured ({measured_duration_sec:.1f}s): \"{recorded_transcript}\"")
        else:
            st.warning(
                trans_result.get(
                    "error",
                    "Could not transcribe audio automatically. You can type or paste what you spoke on the right.",
                )
            )

with col_rec2:
    st.markdown("**Option B: Live Timer + Transcript Box**")
    t_col1, t_col2 = st.columns(2)
    with t_col1:
        if st.button("▶️ Start Speaking Timer", use_container_width=True):
            st.session_state.speech_start_ts = time.time()
    with t_col2:
        if st.button("⏹️ Stop Timer", use_container_width=True):
            if st.session_state.speech_start_ts:
                elapsed = time.time() - st.session_state.speech_start_ts
                st.session_state.last_timer_sec = round(elapsed, 1)
                st.session_state.speech_start_ts = None

    if st.session_state.speech_start_ts:
        st.caption("🔴 Timer running... speak now, then press Stop Timer.")
    elif st.session_state.get("last_timer_sec"):
        st.caption(f"⏱️ Recorded speaking duration: {st.session_state['last_timer_sec']}s")

    manual_transcript = st.text_area(
        "Spoken response text (auto-filled from mic or enter manually):",
        value=recorded_transcript if recorded_transcript else "",
        height=115,
        placeholder=f"Speak or enter {target_sentences} sentence(s) using {prompt_data['grammar_name']}...",
    )

final_text = recorded_transcript.strip() if recorded_transcript.strip() else manual_transcript.strip()
if measured_duration_sec <= 0:
    measured_duration_sec = float(st.session_state.get("last_timer_sec", 0.0))


# ---------------------------------------------------------------------------
# Evaluate Button & Complete Feedback Report
# ---------------------------------------------------------------------------
if st.button("🔍 Check Every Single Point", type="primary", use_container_width=True):
    if not final_text:
        st.error("Please speak into the microphone or enter your spoken response first.")
    else:
        speech_metrics = estimate_speech_metrics(final_text, duration_sec=measured_duration_sec)
        eval_report = evaluate_speech(
            transcript=final_text,
            prompt_data=prompt_data,
            target_sentences=target_sentences,
            speech_metrics=speech_metrics,
            level=current_level,
        )
        upgrades = generate_phrase_and_idiom_upgrades(
            transcript=final_text,
            prompt_data=prompt_data,
            level=current_level,
        )

        record_session_result(
            level=current_level,
            grammar_name=prompt_data["grammar_name"],
            eval_report=eval_report,
        )

        st.session_state.last_transcript = final_text
        st.session_state.last_evaluation = eval_report
        st.session_state.last_upgrades = upgrades


# ---------------------------------------------------------------------------
# Render Detailed Evaluation & Upgrades
# ---------------------------------------------------------------------------
if st.session_state.last_evaluation:
    report = st.session_state.last_evaluation
    upgrades = st.session_state.last_upgrades or {}

    st.divider()
    st.header("📊 Complete Speaking Diagnosis")

    # Top Scorecards
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Overall Score", f"{report['overall_score']}/100")
    m2.metric(
        "Sentence Count",
        f"{report['detected_sentences']} / {report['target_sentences']}",
        delta="Exact Match" if report["sentence_count_ok"] else "Adjust Length",
    )
    m3.metric(
        "Target Grammar",
        "Passed" if report["target_grammar_passed"] else "Needs Fix",
    )
    m4.metric(
        "Fluency Pace",
        f"{report['metrics']['wpm']} WPM",
        delta=report["metrics"]["pace_label"],
    )

    # 1. Sentence Count & Structure Check
    st.subheader("1. Sentence Count & Task Completion")
    if report["sentence_count_ok"]:
        st.success(report["sentence_feedback"])
    else:
        st.warning(report["sentence_feedback"])

    # 2. Target Grammar & All Grammar Mistakes
    st.subheader("2. Grammar Check (Target Pattern + Every Sentence)")
    if report["target_grammar_passed"]:
        st.success(report["target_grammar_feedback"])
    else:
        st.error(report["target_grammar_feedback"])

    if report["grammar_issues"]:
        for err in report["grammar_issues"]:
            st.markdown(
                f"- **Issue:** {err['issue']}  \n"
                f"  - **You said:** `{err['original']}`  \n"
                f"  - **Corrected:** `{err['correction']}`  \n"
                f"  - **Why:** {err['explanation']}"
            )
    else:
        st.info("No surface grammar errors detected across your sentences.")

    st.markdown(f"**Polished Corrected Version of Your Speech:**\n> {report['corrected_full_text']}")
    if st.button("🔊 Listen to Your Corrected Version"):
        corr_audio = text_to_speech_bytes(report["corrected_full_text"])
        if corr_audio:
            st.audio(corr_audio, format="audio/mp3", autoplay=True)

    # 3. Pronunciation & Word Clarity Check
    st.subheader("3. Pronunciation & Stress Watchlist")
    pron_flags = report.get("pronunciation_flags", [])
    if pron_flags:
        for pf in pron_flags:
            st.markdown(
                f"- **Word:** `{pf['word']}` (`{pf['phonetic']}`) — {pf['tip']}"
            )
    else:
        st.success("No high-risk pronunciation traps flagged in your words.")

    # 4. Fluency, Fillers & Pacing
    st.subheader("4. Fluency, Fillers & Pacing")
    st.write(
        f"- **Word Count:** {report['metrics']['word_count']} words  \n"
        f"- **Estimated Speaking Rate:** {report['metrics']['wpm']} WPM ({report['metrics']['pace_label']})  \n"
        f"- **Filler Words Detected:** {report['metrics']['filler_count']} "
        f"({', '.join(report['metrics']['fillers_found']) if report['metrics']['fillers_found'] else 'None'})"
    )

    # 5. Best Phrases, Collocations & Idioms Upgrade
    st.subheader("5. Natural Phrases & Idioms to Sound Stronger")
    col_u1, col_u2 = st.columns(2)
    with col_u1:
        st.markdown("**Upgraded Phrases for Your Answer**")
        for item in upgrades.get("phrase_upgrades", []):
            st.markdown(
                f"- Instead of _{item['basic']}_ → Try **`{item['upgraded']}`**  \n"
                f"  _{item['usage_note']}_"
            )
    with col_u2:
        st.markdown("**Best Idioms & Connectors for This Topic**")
        for idiom in upgrades.get("recommended_idioms", []):
            st.markdown(
                f"- **`{idiom['expression']}`** — {idiom['meaning']}  \n"
                f"  *Example:* \"{idiom['example']}\""
            )

    if upgrades.get("native_rewrite"):
        st.markdown(f"**High-Scoring Native-Style Version ({current_level}):**")
        st.info(upgrades["native_rewrite"])
