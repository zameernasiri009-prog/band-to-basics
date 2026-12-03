import re
from typing import Dict, List, Any


PRONUNCIATION_WATCHLIST: Dict[str, Dict[str, str]] = {
    "think": {"phonetic": "/θɪŋk/", "tip": "Place the tip of your tongue gently between your teeth for unvoiced 'th', then end with a crisp 'nk'."},
    "thought": {"phonetic": "/θɔːt/", "tip": "Start with unvoiced 'th' (tongue between teeth) and end with a clean 't' sound—'gh' is silent."},
    "three": {"phonetic": "/θriː/", "tip": "Unvoiced 'th' + 'r' blend without adding an extra vowel sound before 'r'."},
    "they": {"phonetic": "/ðeɪ/", "tip": "Use voiced 'th' (vocal cords vibrating) followed by the long 'ay' vowel."},
    "this": {"phonetic": "/ðɪs/", "tip": "Voiced 'th' at the start and a short 'i' as in 'sit', ending with 's'."},
    "that": {"phonetic": "/ðæt/", "tip": "Voiced 'th' at the start and an open 'a' as in 'cat', ending with 't'."},
    "comfortable": {"phonetic": "/ˈkʌmftərbəl/", "tip": "Usually pronounced in 3 syllables (COMF-ter-bul), not four separate heavy syllables."},
    "vegetable": {"phonetic": "/ˈvedʒtəbəl/", "tip": "Pronounced in 3 syllables (VEJ-tuh-bul)—the middle 'e' is dropped in natural speech."},
    "schedule": {"phonetic": "/ˈskedʒuːl/ or /ˈʃedjuːl/", "tip": "Stress the first syllable clearly and watch the 'ch' sound ('sk' in US English, 'sh' in UK English)."},
    "pronunciation": {"phonetic": "/prəˌnʌnsiˈeɪʃən/", "tip": "Say 'nun' in the middle—not 'noun' like the verb 'pronounce'."},
    "usually": {"phonetic": "/ˈjuːʒuəli/", "tip": "Start with a 'yoo' sound and keep the stress on the first syllable (YOO-zhuh-lee)."},
    "because": {"phonetic": "/bɪˈkʌz/", "tip": "Stress the second syllable ('cuz') and end with a voiced 'z' sound, not 's'."},
    "different": {"phonetic": "/ˈdɪfrənt/", "tip": "Often reduced to 2–3 smooth syllables (DIF-rent), with primary stress on 'DIF'."},
    "interesting": {"phonetic": "/ˈɪntrəstɪŋ/", "tip": "Typically 3 syllables (IN-truh-sting) in natural spoken English."},
    "environment": {"phonetic": "/ɪnˈvaɪrənmənt/", "tip": "Pronounce the 'n' in '-viron-' clearly and put stress on 'VIH'."},
    "experience": {"phonetic": "/ɪkˈspɪriəns/", "tip": "Stress the second syllable ('SPIR') and enunciate the '-ence' ending."},
}


def split_into_sentences(text: str) -> List[str]:
    """Split spoken/transcribed text into clean sentence units."""
    cleaned = re.sub(r"\s+", " ", (text or "").strip())
    if not cleaned:
        return []

    # Split on sentence-ending punctuation (. ! ?), or if punctuation is missing, on clause/line breaks
    parts = [s.strip() for s in re.split(r"[.!?]+", cleaned) if s.strip()]
    if len(parts) == 1 and len(cleaned.split()) > 14 and not re.search(r"[.!?]", cleaned):
        # Soft split on conjunctions when user types unpunctuated multi-clause speech
        soft_parts = [p.strip() for p in re.split(r"\b(?:and then|after that|so |but )\b", cleaned, flags=re.IGNORECASE) if p.strip()]
        if len(soft_parts) > 1:
            return soft_parts
    return parts


def _check_target_grammar(transcript: str, prompt_data: Dict[str, Any]) -> tuple[bool, str]:
    """Verify whether the speaker's text shows evidence of the target grammar rule."""
    lower_text = f" {re.sub(r'[^a-z0-9\'\s]', ' ', transcript.lower())} "
    grammar_id = prompt_data.get("grammar_id", "")
    grammar_name = prompt_data.get("grammar_name", "Target Grammar")
    cues = [c.lower() for c in prompt_data.get("required_cues", [])]

    # Specialized checks for higher-signal grammar rules
    if grammar_id == "elem_comparatives":
        has_comp = (" than " in lower_text) or bool(re.search(r"\b(better|worse|more\s+\w+|older|younger|faster|slower|easier|harder)\b", lower_text))
        if has_comp:
            return True, f"Target grammar detected: you used comparative structure for '{grammar_name}'."
        return False, f"Missing comparative pattern ('...er than' or 'more ... than') required for '{grammar_name}'."

    if grammar_id == "preint_first_conditional":
        has_if = " if " in lower_text
        has_future = bool(re.search(r"\b(will|won't|can|may|might)\b", lower_text))
        if has_if and has_future:
            return True, f"Target grammar detected: you combined an 'if' condition with a future result ({grammar_name})."
        return False, f"For '{grammar_name}', include an 'if' clause in present simple plus a future result ('will / can / might')."

    if grammar_id == "int_second_conditional":
        has_if = " if " in lower_text
        has_would = bool(re.search(r"\b(would|wouldn't|could|might)\b", lower_text))
        if has_if and has_would:
            return True, f"Target grammar detected: you used hypothetical 'if' + 'would/could/might' ({grammar_name})."
        return False, f"For '{grammar_name}', use 'if' + past/were alongside 'would / could / might + base verb'."

    if grammar_id == "beg_present_continuous":
        has_be = bool(re.search(r"\b(am|is|are|i'm|he's|she's|it's|we're|they're)\b", lower_text))
        has_ing = bool(re.search(r"\b\w{2,}ing\b", lower_text))
        if has_be and has_ing:
            return True, f"Target grammar detected: you used 'be + verb-ing' ({grammar_name})."
        return False, f"For '{grammar_name}', use 'am / is / are + verb-ing' (for example: 'I am speaking')."

    # General cue matching
    matched = [c for c in cues if c in lower_text]
    if matched or not cues:
        return True, f"Target grammar cue matched for '{grammar_name}'."
    return (
        False,
        f"No clear marker for '{grammar_name}' was detected yet. Review formula: {prompt_data.get('grammar_formula', '')}.",
    )


def _detect_grammar_issues(transcript: str) -> tuple[List[Dict[str, str]], str]:
    """Detect common spoken grammar errors and return structured fixes + a polished text."""
    issues: List[Dict[str, str]] = []
    polished = re.sub(r"\s+", " ", transcript.strip())

    # Rule 1: 'I is' / 'He are' / 'She are' / 'They is'
    patterns = [
        (
            r"\bI\s+is\b",
            "I am",
            "Subject-Verb Agreement ('I' + 'am')",
            "First-person singular 'I' always pairs with 'am' (or 'I'm'), never 'is'.",
        ),
        (
            r"\b(?:he|she|it)\s+are\b",
            lambda m: f"{m.group(0).split()[0]} is",
            "Subject-Verb Agreement (Singular Subject + 'is')",
            "Singular third-person subjects ('he', 'she', 'it') take 'is', not 'are'.",
        ),
        (
            r"\b(?:we|they|you)\s+is\b",
            lambda m: f"{m.group(0).split()[0]} are",
            "Subject-Verb Agreement (Plural/'You' Subject + 'are')",
            "'We', 'they', and 'you' take 'are', not 'is'.",
        ),
        (
            r"\b(?:he|she|it)\s+don't\b",
            lambda m: f"{m.group(0).split()[0]} doesn't",
            "Negative Auxiliary ('doesn't' for 3rd-Person Singular)",
            "Use 'doesn't + base verb' with 'he', 'she', or 'it'—not 'don't'.",
        ),
        (
            r"\b(?:I|you|we|they)\s+doesn't\b",
            lambda m: f"{m.group(0).split()[0]} don't",
            "Negative Auxiliary ('don't' for I/You/We/They)",
            "Use 'don't + base verb' with 'I', 'you', 'we', or 'they'.",
        ),
        (
            r"\bmore\s+(?:better|worse|faster|slower|easier|harder)\b",
            lambda m: m.group(0).split()[1],
            "Double Comparative",
            "Comparative words like 'better', 'worse', or '-er' adjectives do not take 'more' in front of them.",
        ),
        (
            r"\bdid\s+(?:went|had|did|came|saw|ate|took|spoke)\b",
            lambda m: f"did { {'went':'go','had':'have','did':'do','came':'come','saw':'see','ate':'eat','took':'take','spoke':'speak'}.get(m.group(0).split()[1].lower(), m.group(0).split()[1]) }",
            "Verb Form After 'Did'",
            "After 'did' or 'didn't', return the main verb to its base form (e.g., 'did go', 'didn't go').",
        ),
        (
            r"\b(?:a)\s+([aeiouAEIOU]\w*)\b",
            lambda m: f"an {m.group(1)}",
            "Indefinite Article ('a' vs. 'an')",
            "Use 'an' before a vowel sound (such as 'an apple' or 'an hour').",
        ),
    ]

    for regex_pat, repl, issue_title, explanation in patterns:
        for match in re.finditer(regex_pat, polished):
            orig_str = match.group(0)
            corr_str = repl(match) if callable(repl) else repl
            if orig_str.lower() != corr_str.lower():
                issues.append(
                    {
                        "issue": issue_title,
                        "original": orig_str,
                        "correction": corr_str,
                        "explanation": explanation,
                    }
                )
        polished = re.sub(regex_pat, repl, polished)

    # Ensure clean capitalization and ending punctuation on polished output
    sentences = split_into_sentences(polished)
    if sentences:
        rebuilt = []
        for s in sentences:
            s_cap = s[0].upper() + s[1:] if len(s) > 1 else s.upper()
            if s_cap[-1] not in ".!?":
                s_cap += "."
            rebuilt.append(s_cap)
        polished = " ".join(rebuilt)

    return issues, polished


def _detect_pronunciation_flags(transcript: str) -> List[Dict[str, str]]:
    """Flag tricky words in the user's transcript that commonly trip up learners."""
    words = re.findall(r"[a-zA-Z']+", (transcript or "").lower())
    flags: List[Dict[str, str]] = []
    seen = set()

    for w in words:
        clean_w = w.strip("'")
        if clean_w in PRONUNCIATION_WATCHLIST and clean_w not in seen:
            seen.add(clean_w)
            entry = PRONUNCIATION_WATCHLIST[clean_w]
            flags.append(
                {
                    "word": clean_w,
                    "phonetic": entry["phonetic"],
                    "tip": entry["tip"],
                }
            )
    return flags


def evaluate_speech(
    transcript: str,
    prompt_data: Dict[str, Any],
    target_sentences: int,
    speech_metrics: Dict[str, Any],
    level: str,
) -> Dict[str, Any]:
    """Run complete diagnostic evaluation across sentence count, target grammar, general grammar, pronunciation, and fluency."""
    sentences = split_into_sentences(transcript)
    detected_count = len(sentences)
    sentence_count_ok = detected_count == target_sentences

    if detected_count == target_sentences:
        sentence_feedback = (
            f"Exact match: you spoke {detected_count} "
            f"{'sentence' if target_sentences == 1 else 'sentences'} as requested."
        )
    elif detected_count < target_sentences:
        diff = target_sentences - detected_count
        sentence_feedback = (
            f"You spoke {detected_count} {'sentence' if detected_count == 1 else 'sentences'}, "
            f"but the target is {target_sentences}. Add {diff} more "
            f"{'sentence' if diff == 1 else 'sentences'} to hit the exact count."
        )
    else:
        diff = detected_count - target_sentences
        sentence_feedback = (
            f"You spoke {detected_count} sentences, which is {diff} above the target of {target_sentences}. "
            f"Tighten your response to {target_sentences} crisp {'sentence' if target_sentences == 1 else 'sentences'}."
        )

    target_grammar_passed, target_grammar_feedback = _check_target_grammar(transcript, prompt_data)
    grammar_issues, corrected_full_text = _detect_grammar_issues(transcript)
    pronunciation_flags = _detect_pronunciation_flags(transcript)

    # Calculate composite score out of 100
    score = 100
    if not sentence_count_ok:
        score -= min(25, abs(detected_count - target_sentences) * 12)
    if not target_grammar_passed:
        score -= 25
    if grammar_issues:
        score -= min(30, len(grammar_issues) * 10)

    filler_count = speech_metrics.get("filler_count", 0)
    if filler_count > 0:
        score -= min(10, filler_count * 3)

    if speech_metrics.get("pace_label") in {"Slow / Deliberate", "Fast"} and speech_metrics.get("word_count", 0) > 4:
        score -= 5

    overall_score = max(0, min(100, score))

    return {
        "level": level,
        "overall_score": overall_score,
        "detected_sentences": detected_count,
        "target_sentences": target_sentences,
        "sentence_count_ok": sentence_count_ok,
        "sentence_feedback": sentence_feedback,
        "target_grammar_passed": target_grammar_passed,
        "target_grammar_feedback": target_grammar_feedback,
        "grammar_issues": grammar_issues,
        "corrected_full_text": corrected_full_text,
        "pronunciation_flags": pronunciation_flags,
        "metrics": speech_metrics,
    }
