import io
import re
import wave
from typing import Dict, Any, Optional

try:
    from gtts import gTTS
except ImportError:  # pragma: no cover
    gTTS = None

try:
    import speech_recognition as sr
except ImportError:  # pragma: no cover
    sr = None


def text_to_speech_bytes(text: str, lang: str = "en") -> Optional[bytes]:
    """Convert text into MP3 audio bytes for Streamlit playback."""
    cleaned = (text or "").strip()
    if not cleaned or gTTS is None:
        return None
    try:
        tts = gTTS(text=cleaned, lang=lang, slow=False)
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)
        data = buf.read()
        return data if data else None
    except Exception:
        return None


def _estimate_wav_duration_seconds(audio_bytes: bytes) -> float:
    """Estimate duration in seconds if audio_bytes is a valid WAV container."""
    if not audio_bytes:
        return 0.0
    try:
        with wave.open(io.BytesIO(audio_bytes), "rb") as wav_file:
            frames = wav_file.getnframes()
            rate = wav_file.getframerate()
            if rate > 0:
                return round(frames / float(rate), 2)
    except Exception:
        pass
    # Fallback rough estimate (~16 KB/sec for compressed/mono streams)
    return round(max(1.0, len(audio_bytes) / 16000.0), 2)


def transcribe_audio_bytes(audio_bytes: bytes, language: str = "en-US") -> Dict[str, Any]:
    """Transcribe recorded microphone audio bytes into text with duration metadata."""
    if not audio_bytes:
        return {
            "success": False,
            "text": "",
            "duration_sec": 0.0,
            "error": "No audio data received from the microphone.",
        }

    duration_sec = _estimate_wav_duration_seconds(audio_bytes)

    if sr is None:
        return {
            "success": False,
            "text": "",
            "duration_sec": duration_sec,
            "error": "SpeechRecognition library is not installed. Type or paste your spoken words in the box.",
        }

    recognizer = sr.Recognizer()
    recognizer.dynamic_energy_threshold = True

    try:
        audio_stream = io.BytesIO(audio_bytes)
        with sr.AudioFile(audio_stream) as source:
            # Calibrate slightly for ambient room noise
            recognizer.adjust_for_ambient_noise(source, duration=0.25)
            recorded = recognizer.record(source)

        transcript = recognizer.recognize_google(recorded, language=language).strip()
        if not transcript:
            return {
                "success": False,
                "text": "",
                "duration_sec": duration_sec,
                "error": "No clear speech was detected. Speak closer to the microphone or enter text manually.",
            }

        return {
            "success": True,
            "text": transcript,
            "duration_sec": duration_sec,
            "error": "",
        }
    except sr.UnknownValueError:
        return {
            "success": False,
            "text": "",
            "duration_sec": duration_sec,
            "error": "Speech could not be understood clearly. Try speaking a bit more slowly and clearly.",
        }
    except sr.RequestError:
        return {
            "success": False,
            "text": "",
            "duration_sec": duration_sec,
            "error": "Speech recognition service is unreachable (check internet connection or type your transcript).",
        }
    except Exception as exc:
        return {
            "success": False,
            "text": "",
            "duration_sec": duration_sec,
            "error": f"Audio processing error: {exc}",
        }


def estimate_speech_metrics(transcript: str, duration_sec: float = 0.0) -> Dict[str, Any]:
    """Compute word count, estimated speaking time, words per minute (WPM), and filler counts."""
    cleaned = re.sub(r"\s+", " ", (transcript or "").strip())
    words = re.findall(r"[A-Za-z0-9']+", cleaned)
    word_count = len(words)

    # If timer/audio duration wasn't provided, estimate at ~115 WPM natural speaking speed
    effective_sec = float(duration_sec) if duration_sec and duration_sec > 0 else round((word_count / 115.0) * 60.0, 1)
    effective_sec = max(1.0, effective_sec) if word_count > 0 else 0.0

    wpm = int(round((word_count / effective_sec) * 60.0)) if effective_sec > 0 else 0

    if wpm == 0:
        pace_label = "No Speech"
    elif wpm < 85:
        pace_label = "Slow / Deliberate"
    elif wpm <= 155:
        pace_label = "Natural Pace"
    else:
        pace_label = "Fast"

    lower_words = [w.lower() for w in words]
    filler_vocab = {"um", "uh", "er", "ah", "like", "basically", "actually"}
    fillers_found: list[str] = []
    for i, w in enumerate(lower_words):
        if w in {"um", "uh", "er", "ah"}:
            fillers_found.append(w)
        elif w in {"like", "basically", "actually"} and word_count > 6 and i > 0:
            # Flag repeated/excessive discourse fillers conservatively
            if lower_words.count(w) >= 2:
                fillers_found.append(w)

    # Deduplicate while preserving order
    unique_fillers = list(dict.fromkeys(fillers_found))
    filler_count = len(fillers_found)

    return {
        "word_count": word_count,
        "duration_sec": round(effective_sec, 1),
        "wpm": wpm,
        "pace_label": pace_label,
        "filler_count": filler_count,
        "fillers_found": unique_fillers,
    }
