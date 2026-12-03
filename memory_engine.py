import json
import os
import re
import time
import uuid
from typing import Dict, List, Any

PROGRESS_FILE = "born_to_basics_progress.json"


def _default_state() -> Dict[str, Any]:
    return {
        "total_sessions": 0,
        "total_score_sum": 0,
        "average_score": 0,
        "history": [],
        "mistakes": [],
    }


def load_user_progress() -> Dict[str, Any]:
    """Load saved progress and mistake queue from disk safely."""
    if not os.path.exists(PROGRESS_FILE):
        return _default_state()
    try:
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return _default_state()
        base = _default_state()
        base.update(data)
        return base
    except Exception:
        return _default_state()


def _save_user_progress(data: Dict[str, Any]) -> None:
    """Write updated progress state atomically to disk."""
    tmp_path = f"{PROGRESS_FILE}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp_path, PROGRESS_FILE)


def record_session_result(
    level: str,
    grammar_name: str,
    eval_report: Dict[str, Any],
) -> None:
    """Record completed drill metrics and queue any flagged mistakes for spaced review."""
    state = load_user_progress()
    score = int(eval_report.get("overall_score", 0))

    state["total_sessions"] = int(state.get("total_sessions", 0)) + 1
    state["total_score_sum"] = int(state.get("total_score_sum", 0)) + score
    state["average_score"] = round(state["total_score_sum"] / max(1, state["total_sessions"]))

    state["history"].append(
        {
            "timestamp": int(time.time()),
            "level": level,
            "grammar_name": grammar_name,
            "score": score,
            "detected_sentences": eval_report.get("detected_sentences", 0),
            "target_sentences": eval_report.get("target_sentences", 0),
        }
    )
    # Keep last 200 sessions to stay lightweight
    state["history"] = state["history"][-200:]

    existing_keys = {
        (m.get("corrected_sentence", "").strip().lower(), m.get("category", ""))
        for m in state["mistakes"]
        if not m.get("cleared", False)
    }

    # 1. Queue surface grammar issues
    for err in eval_report.get("grammar_issues", []):
        corrected = (err.get("correction") or eval_report.get("corrected_full_text", "")).strip()
        key = (corrected.lower(), "Grammar")
        if corrected and key not in existing_keys:
            existing_keys.add(key)
            state["mistakes"].append(
                {
                    "id": str(uuid.uuid4())[:8],
                    "created_at": int(time.time()),
                    "level": level,
                    "category": "Grammar",
                    "issue_summary": err.get("issue", "Grammar Slip"),
                    "user_sentence": err.get("original", ""),
                    "corrected_sentence": corrected,
                    "explanation": err.get("explanation", ""),
                    "cleared": False,
                }
            )

    # 2. Queue target grammar miss if no surface error was already added for the full text
    if not eval_report.get("target_grammar_passed", True):
        corrected_full = (eval_report.get("corrected_full_text") or "").strip()
        key = (corrected_full.lower(), "Target Grammar")
        if corrected_full and key not in existing_keys:
            existing_keys.add(key)
            state["mistakes"].append(
                {
                    "id": str(uuid.uuid4())[:8],
                    "created_at": int(time.time()),
                    "level": level,
                    "category": "Target Grammar",
                    "issue_summary": f"Missing pattern: {grammar_name}",
                    "user_sentence": corrected_full,
                    "corrected_sentence": corrected_full,
                    "explanation": eval_report.get("target_grammar_feedback", ""),
                    "cleared": False,
                }
            )

    # 3. Queue pronunciation trouble spots
    for pf in eval_report.get("pronunciation_flags", []):
        word = (pf.get("word") or "").strip()
        key = (word.lower(), "Pronunciation")
        if word and key not in existing_keys:
            existing_keys.add(key)
            state["mistakes"].append(
                {
                    "id": str(uuid.uuid4())[:8],
                    "created_at": int(time.time()),
                    "level": level,
                    "category": "Pronunciation",
                    "issue_summary": f"Pronunciation trap: '{word}' ({pf.get('phonetic', '')})",
                    "user_sentence": word,
                    "corrected_sentence": word,
                    "explanation": pf.get("tip", ""),
                    "cleared": False,
                }
            )

    _save_user_progress(state)


def get_due_mistakes() -> List[Dict[str, Any]]:
    """Return all active (un-cleared) mistakes ordered oldest-first."""
    state = load_user_progress()
    return [m for m in state.get("mistakes", []) if not m.get("cleared", False)]


def _normalize_for_match(text: str) -> str:
    return re.sub(r"[^a-z0-9\s]", "", (text or "").lower()).strip()


def mark_mistake_practiced(mistake_id: str, user_attempt: str) -> bool:
    """Verify if the learner accurately produced the corrected target and clear it from queue."""
    state = load_user_progress()
    attempt_norm = _normalize_for_match(user_attempt)
    if not attempt_norm:
        return False

    for item in state.get("mistakes", []):
        if item.get("id") == mistake_id and not item.get("cleared", False):
            target_norm = _normalize_for_match(item.get("corrected_sentence", ""))
            if target_norm and (attempt_norm == target_norm or target_norm in attempt_norm):
                item["cleared"] = True
                item["cleared_at"] = int(time.time())
                _save_user_progress(state)
                return True
            return False

    return False
