 import os
import re
import uuid
from flask import Flask, request, jsonify, render_template_string

from curriculum import (
    LEVELS,
    get_grammar_topics_for_level,
    get_prompt_item,
    get_random_prompt_for_level,
)

app = Flask(__name__)

# In-memory session store so deployment never fails on file permissions
PROGRESS_STATE = {
    "total_sessions": 0,
    "score_sum": 0,
    "average_score": 0,
    "mistakes": [],
}


def compute_metrics(transcript: str, seconds: int) -> dict:
    words = re.findall(r"[a-zA-Z']+", transcript or "")
    wc = len(words)
    dur = max(1, int(seconds or 10))
    wpm = round((wc / dur) * 60)
    fillers = len(re.findall(r"\b(?:um+|uh+|er+|ah+|like)\b", (transcript or "").lower()))
    if wc == 0:
        pace = "No Speech"
    elif wpm < 85:
        pace = "Slow / Deliberate"
    elif wpm > 165:
        pace = "Fast"
    else:
        pace = "Natural"
    return {
        "word_count": wc,
        "duration_sec": dur,
        "wpm": wpm,
        "filler_count": fillers,
        "pace_label": pace,
    }


def split_sentences(text: str) -> list:
    parts = [s.strip() for s in re.split(r"[.!?]+", (text or "").strip()) if s.strip()]
    return parts


def evaluate_speech_local(transcript: str, prompt_data: dict, target_sentences: int, metrics: dict) -> dict:
    clean = (transcript or "").strip()
    sentences = split_sentences(clean)
    actual_count = len(sentences) if sentences else (1 if clean else 0)
    wc = metrics.get("word_count", 0)
    lower = clean.lower()

    grammar_issues = []
    # Common spoken grammar checks
    if re.search(r"\bi\s+is\b", lower):
        grammar_issues.append({
            "issue": "Subject-Verb Agreement ('to be')",
            "original": "I is",
            "correction": "I am",
            "explanation": "Use 'am' with 'I' in the present tense.",
        })
    if re.search(r"\b(he|she|it)\s+(have|go|do|make|want|need|like)\b", lower):
        grammar_issues.append({
            "issue": "Third-Person Singular (-s / has)",
            "original": "he/she/it + base verb",
            "correction": "he/she/it + verb-s / has",
            "explanation": "Singular third-person subjects take '-s' or 'has' in Present Simple.",
        })
    if re.search(r"\b(there\s+are\s+a\b|there\s+is\s+\w+s\b)", lower):
        grammar_issues.append({
            "issue": "There is / There are Agreement",
            "original": "singular/plural mismatch",
            "correction": "There is + singular / There are + plural",
            "explanation": "Match 'is' with singular nouns and 'are' with plural nouns.",
        })
    if re.search(r"\bmore\s+\w+er\b", lower):
        grammar_issues.append({
            "issue": "Double Comparative",
            "original": "more ...-er",
            "correction": "either '-er' or 'more + adjective'",
            "explanation": "Do not combine 'more' and '-er' on the same adjective.",
        })

    cues = [c.strip().lower() for c in (prompt_data.get("required_cues") or []) if c.strip()]
    cue_hit = any(c in lower for c in cues) if cues else True

    score = 0
    if wc > 0:
        score += 35
        if actual_count >= target_sentences:
            score += 25
        else:
            score += max(5, int(25 * (actual_count / max(1, target_sentences))))
        score += 20 if cue_hit else 8
        score += max(0, 20 - len(grammar_issues) * 7)
    score = max(0, min(100, score))

    sentence_feedback = (
        f"You produced {actual_count} sentence(s) out of {target_sentences} target sentence(s) ({wc} words, {metrics.get('wpm', 0)} WPM)."
        if wc > 0
        else "No speech or text detected yet. Try speaking or typing your answer."
    )

    if wc == 0:
        target_grammar_feedback = f"Focus on: {prompt_data.get('grammar_name', 'Target Grammar')}."
    elif cue_hit and not grammar_issues:
        target_grammar_feedback = f"Strong match for {prompt_data.get('grammar_name', 'Target Grammar')}!"
    else:
        target_grammar_feedback = (
            f"Target pattern: {prompt_data.get('grammar_formula', '')}. "
            f"Check your structure and try using a pattern like: {prompt_data.get('starter_frame', '')}"
        )

    if grammar_issues:
        corrected_full_text = grammar_issues[0]["correction"] + " — " + clean
    elif clean:
        corrected_full_text = clean[0].upper() + clean[1:] + ("" if clean[-1] in ".!?" else ".")
    else:
        corrected_full_text = prompt_data.get("model_answer", "")

    return {
        "overall_score": score,
        "sentence_feedback": sentence_feedback,
        "target_grammar_feedback": target_grammar_feedback,
        "corrected_full_text": corrected_full_text,
        "grammar_issues": grammar_issues,
    }


def generate_upgrades_local(transcript: str, prompt_data: dict, level: str) -> dict:
    model_ans = prompt_data.get("model_answer") or "I practice speaking clearly every day."
    upgrades = []
    low = (transcript or "").lower()
    if "very good" in low or "good" in low:
        upgrades.append({"basic": "good", "upgraded": "effective / helpful", "usage_note": "More specific for speaking descriptions."})
    if "want" in low:
        upgrades.append({"basic": "want to", "upgraded": "aim to / plan to", "usage_note": "Sounds more natural and intentional."})
    if "think" in low:
        upgrades.append({"basic": "I think", "upgraded": "From my perspective / I tend to think", "usage_note": "Useful for structured and IELTS-style answers."})
    if not upgrades:
        upgrades.append({
            "basic": "simple daily sentence",
            "upgraded": model_ans,
            "usage_note": f"Model structure for {level}.",
        })
    return {
        "phrase_upgrades": upgrades,
        "native_rewrite": model_ans,
    }


HTML_PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Born to Basics</title>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; margin: 0; background: #0f172a; color: #f8fafc; }
    .wrap { max-width: 780px; margin: 0 auto; padding: 16px; }
    .banner { background: linear-gradient(135deg, #1e3a8a, #0f172a); padding: 18px; border-radius: 14px; border: 1px solid #334155; margin-bottom: 14px; }
    .card { background: #1e293b; border: 1px solid #334155; border-radius: 14px; padding: 16px; margin-bottom: 14px; }
    select, textarea, input, button { width: 100%; box-sizing: border-box; border-radius: 10px; padding: 12px; font-size: 16px; margin-top: 8px; }
    select, textarea, input { background: #0f172a; color: #f8fafc; border: 1px solid #475569; }
    button { background: #2563eb; color: #fff; border: none; font-weight: 600; cursor: pointer; }
    button.secondary { background: #334155; }
    .row { display: flex; gap: 10px; }
    .row > button { flex: 1; }
    .score { font-size: 28px; font-weight: 700; color: #38bdf8; }
    .pill { display: inline-block; background: #0f172a; padding: 6px 10px; border-radius: 999px; font-size: 13px; margin-right: 6px; margin-top: 6px; }
    .mistake { background: #0f172a; padding: 12px; border-radius: 10px; margin-top: 10px; border-left: 4px solid #f59e0b; }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="banner">
      <h1 style="margin:0;">Born to Basics</h1>
      <p style="margin:6px 0 0; color:#cbd5e1;">Pre-Beginner to IELTS Speaking &amp; Grammar Coach</p>
      <div id="stats"></div>
    </div>

    <div class="card">
      <label><b>Level</b></label>
      <select id="levelSelect" onchange="loadPrompt()"></select>
      <div id="promptBox" style="margin-top:12px;"></div>
      <button type="button" class="secondary" onclick="loadPrompt()">New Prompt</button>
    </div>

    <div class="card">
      <label><b>Speak or Type Your Answer</b></label>
      <div class="row">
        <button type="button" class="secondary" onclick="startVoice()">Mic Speak</button>
        <button type="button" class="secondary" onclick="speakModel()">Listen Model</button>
      </div>
      <textarea id="transcript" rows="4" placeholder="Tap Mic Speak or type your spoken sentences here..."></textarea>
      <label style="display:block; margin-top:10px;"><b>Speaking Time (seconds)</b></label>
      <input id="seconds" type="number" value="15" min="1" max="300" />
      <button type="button" onclick="evaluateNow()">Evaluate My Speech</button>
    </div>

    <div id="resultCard" class="card" style="display:none;"></div>

    <div class="card">
      <h3 style="margin-top:0;">Mistake Review Queue</h3>
      <div id="mistakesBox">Loading...</div>
    </div>
  </div>

<script>
const LEVELS = {{ levels_json | safe }};
let currentPrompt = null;

function init() {
  const sel = document.getElementById("levelSelect");
  LEVELS.forEach(l => {
    const opt = document.createElement("option");
    opt.value = l;
    opt.textContent = l;
    sel.appendChild(opt);
  });
  loadPrompt();
  refreshProgress();
}

async function loadPrompt() {
  const level = document.getElementById("levelSelect").value;
  const res = await fetch(`/api/prompt?level=${encodeURIComponent(level)}`);
  currentPrompt = await res.json();
  document.getElementById("promptBox").innerHTML = `
    <div><b>Topic:</b> ${currentPrompt.topic_title || ""}</div>
    <div><b>Grammar:</b> ${currentPrompt.grammar_name || ""} <i>(${currentPrompt.grammar_formula || ""})</i></div>
    <div style="margin-top:6px;"><b>Target Sentences:</b> ${currentPrompt.target_sentences || 1}</div>
    <p style="font-size:17px; margin:10px 0;"><b>Prompt:</b> ${currentPrompt.prompt_text || currentPrompt.prompt || ""}</p>
    <div style="color:#cbd5e1; font-size:14px;"><b>Starter:</b> ${currentPrompt.starter_frame || ""}</div>
    <div style="color:#94a3b8; font-size:14px; margin-top:4px;"><b>Example:</b> ${currentPrompt.model_answer || ""}</div>
  `;
}

function speakModel() {
  if (!currentPrompt || !currentPrompt.model_answer || !("speechSynthesis" in window)) return;
  const u = new SpeechSynthesisUtterance(currentPrompt.model_answer);
  u.lang = "en-US";
  window.speechSynthesis.speak(u);
}

function startVoice() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    alert("Browser speech recognition isn't available here—type or use your keyboard mic in the box.");
    return;
  }
  const rec = new SR();
  rec.lang = "en-US";
  rec.onresult = (e) => {
    const text = Array.from(e.results).map(r => r[0].transcript).join(" ");
    document.getElementById("transcript").value = text;
  };
  rec.start();
}

async function evaluateNow() {
  const level = document.getElementById("levelSelect").value;
  const transcript = document.getElementById("transcript").value;
  const seconds = document.getElementById("seconds").value;
  const res = await fetch("/api/evaluate", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ level, transcript, seconds, prompt_data: currentPrompt })
  });
  const data = await res.json();
  const ev = data.eval || {};
  const up = data.upgrades || {};

  let issuesHtml = (ev.grammar_issues || []).map(i =>
    `<li><b>${i.issue}:</b> "${i.original}" → "<b>${i.correction}</b>" (${i.explanation})</li>`
  ).join("");

  let upgradesHtml = (up.phrase_upgrades || []).map(p =>
    `<li>"<b>${p.basic}</b>" → <b>${p.upgraded}</b> (${p.usage_note})</li>`
  ).join("");

  const rc = document.getElementById("resultCard");
  rc.style.display = "block";
  rc.innerHTML = `
    <div class="score">${ev.overall_score ?? 0} / 100</div>
    <div>${ev.sentence_feedback || ""}</div>
    <div style="margin-top:6px;">${ev.target_grammar_feedback || ""}</div>
    <div style="margin-top:8px;"><b>Polished Version:</b> ${ev.corrected_full_text || ""}</div>
    ${issuesHtml ? `<div style="margin-top:10px;"><b>Grammar Fixes:</b><ul>${issuesHtml}</ul></div>` : ""}
    <div style="margin-top:10px;"><b>Phrase Upgrades:</b><ul>${upgradesHtml}</ul></div>
    <div style="margin-top:10px;"><b>Natural Rewrite:</b> ${up.native_rewrite || ""}</div>
  `;
  refreshProgress();
}

async function refreshProgress() {
  const res = await fetch("/api/progress");
  const data = await res.json();
  const prog = data.progress || {};
  const mistakes = data.mistakes || [];
  document.getElementById("stats").innerHTML = `
    <span class="pill">Sessions: ${prog.total_sessions ?? 0}</span>
    <span class="pill">Avg Score: ${prog.average_score ?? 0}</span>
    <span class="pill">Pending Fixes: ${mistakes.length}</span>
  `;
  const box = document.getElementById("mistakesBox");
  if (!mistakes.length) {
    box.innerHTML = "<div style='color:#94a3b8;'>No pending mistakes right now.</div>";
    return;
  }
  box.innerHTML = mistakes.map(m => `
    <div class="mistake">
      <div><b>[${m.category}]</b> ${m.issue_summary}</div>
      <div style="margin-top:4px;">Say cleanly: <b>${m.corrected_sentence}</b></div>
      <input id="fix_${m.id}" placeholder="Type or speak the corrected line..." />
      <button type="button" onclick="clearMistake('${m.id}')">Mark Practiced</button>
    </div>
  `).join("");
}

async function clearMistake(id) {
  const val = document.getElementById("fix_" + id).value;
  await fetch("/api/mistake/practice", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ mistake_id: id, attempt: val })
  });
  refreshProgress();
}

init();
</script>
</body>
</html>
"""


def _build_prompt_payload(level: str) -> dict:
    chosen = get_random_prompt_for_level(level)
    if chosen:
        item = get_prompt_item(
            level,
            chosen.get("grammar_id", ""),
            chosen.get("prompt_index", 0),
        )
    else:
        topics = get_grammar_topics_for_level(level)
        first_id = topics[0]["id"] if topics else ""
        item = get_prompt_item(level, first_id, 0)
    item["prompt_text"] = item.get("prompt", "")
    return item


@app.route("/")
def index():
    return render_template_string(HTML_PAGE, levels_json=LEVELS)


@app.route("/api/prompt")
def api_prompt():
    level = request.args.get("level", LEVELS[0])
    return jsonify(_build_prompt_payload(level))


@app.route("/api/evaluate", methods=["POST"])
def api_evaluate():
    body = request.get_json(force=True) or {}
    level = body.get("level", LEVELS[0])
    transcript = (body.get("transcript") or "").strip()
    seconds = int(body.get("seconds") or 15)
    prompt_data = body.get("prompt_data") or _build_prompt_payload(level)
    target_sentences = int(prompt_data.get("target_sentences", 1))

    metrics = compute_metrics(transcript, seconds)
    eval_report = evaluate_speech_local(transcript, prompt_data, target_sentences, metrics)
    upgrades = generate_upgrades_local(transcript, prompt_data, level)

    score = int(eval_report.get("overall_score", 0))
    PROGRESS_STATE["total_sessions"] += 1
    PROGRESS_STATE["score_sum"] += score
    PROGRESS_STATE["average_score"] = round(
        PROGRESS_STATE["score_sum"] / max(1, PROGRESS_STATE["total_sessions"])
    )

    for issue in eval_report.get("grammar_issues", []):
        PROGRESS_STATE["mistakes"].append({
            "id": str(uuid.uuid4())[:8],
            "category": issue.get("issue", "Grammar"),
            "issue_summary": issue.get("explanation", ""),
            "corrected_sentence": issue.get("correction", ""),
        })

    return jsonify({"eval": eval_report, "upgrades": upgrades})


@app.route("/api/progress")
def api_progress():
    summary = {
        "total_sessions": PROGRESS_STATE["total_sessions"],
        "average_score": PROGRESS_STATE["average_score"],
    }
    return jsonify({"progress": summary, "mistakes": PROGRESS_STATE["mistakes"]})


@app.route("/api/mistake/practice", methods=["POST"])
def api_mistake_practice():
    body = request.get_json(force=True) or {}
    mid = body.get("mistake_id", "")
    before = len(PROGRESS_STATE["mistakes"])
    PROGRESS_STATE["mistakes"] = [m for m in PROGRESS_STATE["mistakes"] if m["id"] != mid]
    return jsonify({"cleared": len(PROGRESS_STATE["mistakes"]) < before})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
