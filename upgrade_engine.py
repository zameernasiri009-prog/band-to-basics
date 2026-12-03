
import re
from typing import Dict, List, Any


PHRASE_UPGRADE_RULES: List[Dict[str, str]] = [
    {
        "pattern": r"\bvery good\b",
        "basic": "very good",
        "upgraded": "spot-on / solid / effective",
        "usage_note": "More specific and natural than repeating 'very good' in spoken English.",
    },
    {
        "pattern": r"\bvery important\b",
        "basic": "very important",
        "upgraded": "crucial / essential / vital",
        "usage_note": "Stronger vocabulary for explanations, opinions, and IELTS answers.",
    },
    {
        "pattern": r"\bi think that\b",
        "basic": "I think that",
        "upgraded": "From my perspective / In my view / I'd say",
        "usage_note": "Adds variety and natural spoken flow when stating opinions.",
    },
    {
        "pattern": r"\bbecause of this\b",
        "basic": "because of this",
        "upgraded": "As a result / That's why / Consequently",
        "usage_note": "Connects cause and effect smoothly across sentences.",
    },
    {
        "pattern": r"\ba lot of\b",
        "basic": "a lot of",
        "upgraded": "plenty of / a wide range of / loads of (informal)",
        "usage_note": "Helps avoid repeating 'a lot of' multiple times in a turn.",
    },
    {
        "pattern": r"\btry to improve\b",
        "basic": "try to improve",
        "upgraded": "work on sharpening / build up / level up",
        "usage_note": "Action-oriented verbs make speaking sound more lively and direct.",
    },
]


TOPIC_IDIOMS: Dict[str, List[Dict[str, str]]] = {
    "Pre-Beginner": [
        {
            "expression": "step by step",
            "meaning": "one small stage at a time",
            "example": "I am learning English step by step.",
        },
        {
            "expression": "right now",
            "meaning": "at this exact moment",
            "example": "I am speaking right now.",
        },
    ],
    "Beginner": [
        {
            "expression": "on a daily basis",
            "meaning": "every day as a regular habit",
            "example": "I practice speaking on a daily basis.",
        },
        {
            "expression": "get the hang of",
            "meaning": "start to understand or do something well",
            "example": "I am getting the hang of speaking in full sentences.",
        },
    ],
    "Elementary": [
        {
            "expression": "at first",
            "meaning": "in the beginning of a situation",
            "example": "At first, speaking felt tricky, but then it got easier.",
        },
        {
            "expression": "make a big difference",
            "meaning": "have a noticeable, helpful effect",
            "example": "Speaking out loud makes a big difference.",
        },
    ],
    "Pre-Intermediate": [
        {
            "expression": "practice makes perfect",
            "meaning": "regular effort leads to skill and confidence",
            "example": "Practice makes perfect when you train your grammar out loud.",
        },
        {
            "expression": "keep in mind",
            "meaning": "remember an important point while acting",
            "example": "Keep in mind that clear structure beats rushing.",
        },
    ],
    "Intermediate": [
        {
            "expression": "hit the ground running",
            "meaning": "start fast and with strong momentum",
            "example": "With a clear grammar prompt, learners hit the ground running.",
        },
        {
            "expression": "the bottom line",
            "meaning": "the most important point or result",
            "example": "The bottom line is that active speaking builds real fluency.",
        },
    ],
    "IELTS Speaking": [
        {
            "expression": "a double-edged sword",
            "meaning": "something with both strong advantages and drawbacks",
            "example": "Fast digital tools can be a double-edged sword if learners skip active speaking.",
        },
        {
            "expression": "bridge the gap",
            "meaning": "reduce the difference between two sides or levels",
            "example": "Targeted grammar drills help bridge the gap between knowing a rule and speaking it naturally.",
        },
    ],
}


def generate_phrase_and_idiom_upgrades(
    transcript: str,
    prompt_data: Dict[str, Any],
    level: str,
) -> Dict[str, Any]:
    """Generate phrase upgrades, topic/level idioms, and an upgraded sample response."""
    lower_text = (transcript or "").lower()
    matched_upgrades: List[Dict[str, str]] = []

    for rule in PHRASE_UPGRADE_RULES:
        if re.search(rule["pattern"], lower_text):
            matched_upgrades.append(
                {
                    "basic": rule["basic"],
                    "upgraded": rule["upgraded"],
                    "usage_note": rule["usage_note"],
                }
            )

    # Always provide at least two helpful upgrades tailored to the learner's level
    if not matched_upgrades:
        matched_upgrades = [
            {
                "basic": "I think...",
                "upgraded": "From my point of view / I'd say...",
                "usage_note": "Clean spoken opener that sounds natural without overcomplicating.",
            },
            {
                "basic": "And then...",
                "upgraded": "After that / On top of that...",
                "usage_note": "Links ideas smoothly when speaking multiple sentences.",
            },
        ]

    idioms = TOPIC_IDIOMS.get(level) or TOPIC_IDIOMS["Beginner"]
    model_answer = prompt_data.get("model_answer", "").strip()
    native_rewrite = model_answer if model_answer else transcript.strip()

    return {
        "phrase_upgrades": matched_upgrades[:4],
        "recommended_idioms": idioms[:2],
        "native_rewrite": native_rewrite,
    }
