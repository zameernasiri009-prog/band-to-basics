import random
from typing import Dict, List, Optional, Any

LEVELS: List[str] = [
    "Pre-Beginner",
    "Beginner",
    "Elementary",
    "Pre-Intermediate",
    "Intermediate",
    "IELTS Speaking",
]

CURRICULUM: Dict[str, List[Dict[str, Any]]] = {
    "Pre-Beginner": [
        {
            "id": "prebeg_be_present",
            "grammar_name": "Present Simple — 'To Be' (am / is / are)",
            "grammar_formula": "Subject + am / is / are + noun / adjective / place",
            "topic_title": "Who I Am & Where I Am",
            "required_cues": ["am", "is", "are", "i'm", "he's", "she's", "it's", "we're", "they're"],
            "prompts": [
                {
                    "prompt": "Introduce yourself and state where you are right now.",
                    "target_sentences": 1,
                    "target_seconds": 10,
                    "fallback_question": "Are you a student or a teacher, and where are you right now?",
                    "starter_frame": "I am a ___ and I am ___.",
                    "model_answer": "I am a teacher and I am in my room.",
                },
                {
                    "prompt": "Describe how you feel today using 'am' or 'is'.",
                    "target_sentences": 1,
                    "target_seconds": 10,
                    "fallback_question": "Is the weather warm today, and are you happy right now?",
                    "starter_frame": "Today is ___ and I am ___.",
                    "model_answer": "Today is sunny and I am ready.",
                },
            ],
        },
        {
            "id": "prebeg_have_got",
            "grammar_name": "Present Simple — 'Have / Has' for Possessions",
            "grammar_formula": "I / You / We / They + have + noun  |  He / She / It + has + noun",
            "topic_title": "Everyday Objects Around Me",
            "required_cues": ["have", "has", "i've", "he's got", "have got", "has got"],
            "prompts": [
                {
                    "prompt": "Name two things you have with you right now.",
                    "target_sentences": 1,
                    "target_seconds": 12,
                    "fallback_question": "Do you have a phone and a notebook with you?",
                    "starter_frame": "I have a ___ and a ___.",
                    "model_answer": "I have a phone and a notebook.",
                },
            ],
        },
        {
            "id": "prebeg_there_is_are",
            "grammar_name": "There is / There are",
            "grammar_formula": "There is + singular/uncountable noun  |  There are + plural noun",
            "topic_title": "In My Classroom or Room",
            "required_cues": ["there is", "there are", "there's", "there're"],
            "prompts": [
                {
                    "prompt": "Say one thing that is in your room and two things that are there.",
                    "target_sentences": 2,
                    "target_seconds": 18,
                    "fallback_question": "Is there a table in your room, and are there chairs near it?",
                    "starter_frame": "There is a ___. There are ___.",
                    "model_answer": "There is a desk near the window. There are two chairs by the table.",
                },
            ],
        },
    ],
    "Beginner": [
        {
            "id": "beg_present_simple_routine",
            "grammar_name": "Present Simple — Daily Routines & Habits",
            "grammar_formula": "I / We / They + base verb  |  He / She / It + verb + -s/-es",
            "topic_title": "Daily Morning Routine",
            "required_cues": ["wake", "wakes", "go", "goes", "eat", "eats", "drink", "drinks", "work", "works", "study", "studies", "start", "starts", "get", "gets"],
            "prompts": [
                {
                    "prompt": "Tell what time you wake up and what you do first in the morning.",
                    "target_sentences": 2,
                    "target_seconds": 20,
                    "fallback_question": "What time do you wake up, and what do you drink in the morning?",
                    "starter_frame": "I wake up at ___. Then I ___.",
                    "model_answer": "I wake up at seven o'clock. Then I drink tea and prepare my lessons.",
                },
            ],
        },
        {
            "id": "beg_present_continuous",
            "grammar_name": "Present Continuous — Actions Happening Right Now",
            "grammar_formula": "Subject + am / is / are + verb-ing",
            "topic_title": "What Is Happening Right Now",
            "required_cues": ["am ", "is ", "are ", "ing"],
            "prompts": [
                {
                    "prompt": "State what you are doing right now and what someone else is doing.",
                    "target_sentences": 2,
                    "target_seconds": 20,
                    "fallback_question": "Are you speaking English right now, and is anyone else talking near you?",
                    "starter_frame": "Right now I am ___. Someone else is ___.",
                    "model_answer": "Right now I am speaking English for practice. My friend is sitting next to me.",
                },
            ],
        },
        {
            "id": "beg_can_ability",
            "grammar_name": "Modal 'Can / Can't' — Ability & Possibility",
            "grammar_formula": "Subject + can / can't + base verb",
            "topic_title": "Skills I Have & Skills I Want",
            "required_cues": ["can ", "can't ", "cannot "],
            "prompts": [
                {
                    "prompt": "Mention one thing you can do well and one thing you cannot do yet.",
                    "target_sentences": 2,
                    "target_seconds": 20,
                    "fallback_question": "Can you swim or cook well, and what skill can you not do yet?",
                    "starter_frame": "I can ___ well. I can't ___ yet.",
                    "model_answer": "I can cook rice very well. I can't drive a car yet.",
                },
            ],
        },
    ],
    "Elementary": [
        {
            "id": "elem_past_simple",
            "grammar_name": "Past Simple — Completed Past Events",
            "grammar_formula": "Subject + past verb (-ed or irregular past) + time marker",
            "topic_title": "Yesterday or Last Weekend",
            "required_cues": ["yesterday", "last ", "ago", "went", "had", "did", "made", "saw", "spoke", "played", "studied", "visited"],
            "prompts": [
                {
                    "prompt": "Share two things you did yesterday or last weekend.",
                    "target_sentences": 2,
                    "target_seconds": 25,
                    "fallback_question": "Where did you go yesterday, and who did you meet?",
                    "starter_frame": "Yesterday I ___. After that, I ___.",
                    "model_answer": "Yesterday I visited the market in the afternoon. Later, I spoke with my students.",
                },
            ],
        },
        {
            "id": "elem_comparatives",
            "grammar_name": "Comparatives — Comparing Two Things",
            "grammar_formula": "Adjective + -er + than  |  more + long adjective + than",
            "topic_title": "Comparing Places, Food, or Study Methods",
            "required_cues": ["than", "better", "worse", "more "],
            "prompts": [
                {
                    "prompt": "Compare speaking practice with silent reading using a comparative.",
                    "target_sentences": 2,
                    "target_seconds": 25,
                    "fallback_question": "Is speaking out loud more helpful than silent reading for fluency, and why?",
                    "starter_frame": "Speaking out loud is ___ than ___. It helps me ___.",
                    "model_answer": "Speaking out loud is more effective than silent reading for building confidence.",
                },
            ],
        },
        {
            "id": "elem_going_to_future",
            "grammar_name": "Future 'Be Going To' — Planned Intentions",
            "grammar_formula": "Subject + am / is / are + going to + base verb",
            "topic_title": "Plans for This Week",
            "required_cues": ["going to", "gonna"],
            "prompts": [
                {
                    "prompt": "State two concrete plans you are going to carry out this week.",
                    "target_sentences": 2,
                    "target_seconds": 25,
                    "fallback_question": "What are you going to practice this week, and when are you going to do it?",
                    "starter_frame": "This week I am going to ___. On ___, I am going to ___.",
                    "model_answer": "This week I am going to practice speaking for ten minutes every day.",
                },
            ],
        },
    ],
    "Pre-Intermediate": [
        {
            "id": "preint_present_perfect",
            "grammar_name": "Present Perfect — Experience & Unfinished Time",
            "grammar_formula": "Subject + have / has + past participle (V3) + ever/never/for/since/already",
            "topic_title": "Life Experiences & Recent Progress",
            "required_cues": ["have ", "has ", "haven't", "hasn't", "ever", "never", "already", "since", "for "],
            "prompts": [
                {
                    "prompt": "Say something you have achieved or experienced and how long you have been doing it.",
                    "target_sentences": 2,
                    "target_seconds": 30,
                    "fallback_question": "Have you ever spoken in front of a large group, and how long have you studied English?",
                    "starter_frame": "I have ___. I have ___ for/since ___.",
                    "model_answer": "I have spoken in front of many groups over the years. I have focused on clear communication.",
                },
            ],
        },
        {
            "id": "preint_first_conditional",
            "grammar_name": "First Conditional — Real Future Cause & Result",
            "grammar_formula": "If + Present Simple, Subject + will / can / might + base verb",
            "topic_title": "Cause and Effect in Daily Decisions",
            "required_cues": ["if ", "will ", "won't", "can ", "might "],
            "prompts": [
                {
                    "prompt": "Explain what will happen if a learner practices speaking every day for a month.",
                    "target_sentences": 2,
                    "target_seconds": 30,
                    "fallback_question": "If you practice every single day, what will improve first in your speaking?",
                    "starter_frame": "If a learner practices ___, they will ___.",
                    "model_answer": "If a learner practices every single day, their confidence and speed will rise quickly.",
                },
            ],
        },
        {
            "id": "preint_past_cont_vs_simple",
            "grammar_name": "Past Continuous vs. Past Simple — Interrupted Action",
            "grammar_formula": "Was / were + verb-ing  WHEN / WHILE  Past Simple",
            "topic_title": "A Moment When Plans Changed",
            "required_cues": ["was ", "were ", "when ", "while "],
            "prompts": [
                {
                    "prompt": "Describe what you were doing when something unexpected happened.",
                    "target_sentences": 3,
                    "target_seconds": 35,
                    "fallback_question": "What were you doing when a sudden change happened, and what happened next?",
                    "starter_frame": "I was ___ when ___. Then I ___.",
                    "model_answer": "I was preparing notes when my phone rang. At first, I paused to listen. Then I adjusted my plan.",
                },
            ],
        },
    ],
    "Intermediate": [
        {
            "id": "int_second_conditional",
            "grammar_name": "Second Conditional — Hypothetical & Unreal Situations",
            "grammar_formula": "If + Past Simple (were), Subject + would / could / might + base verb",
            "topic_title": "Imagining Ideal Learning or Work Environments",
            "required_cues": ["if ", "would ", "wouldn't", "could ", "might ", "were "],
            "prompts": [
                {
                    "prompt": "Explain how you would design an ideal speaking classroom if budget were unlimited.",
                    "target_sentences": 3,
                    "target_seconds": 40,
                    "fallback_question": "If you could change one rule in English classes, what would you change and why?",
                    "starter_frame": "If I could ___, I would ___. This would help because ___.",
                    "model_answer": "If I could redesign speaking classes, I would make every learner speak every session. It would build real fluency faster.",
                },
            ],
        },
        {
            "id": "int_passive_voice",
            "grammar_name": "Passive Voice — Focus on Action or Outcome",
            "grammar_formula": "Subject + be (in tense) + past participle (V3) (+ by agent)",
            "topic_title": "How Habits, Skills, or Traditions Are Built",
            "required_cues": ["is ", "are ", "was ", "were ", "been ", "made ", "built ", "taught ", "learned ", "used "],
            "prompts": [
                {
                    "prompt": "Explain how strong speaking habits are built over time using passive structures.",
                    "target_sentences": 3,
                    "target_seconds": 40,
                    "fallback_question": "How are good habits formed, and how should mistakes be handled?",
                    "starter_frame": "Strong habits are built when ___. Mistakes should be ___.",
                    "model_answer": "Strong habits are built when key patterns are practiced consistently. Mistakes should be treated as feedback.",
                },
            ],
        },
        {
            "id": "int_reported_speech",
            "grammar_name": "Reported Speech — Sharing Advice & Opinions",
            "grammar_formula": "Reporting verb (said / told / advised / explained) + natural clause",
            "topic_title": "Best Advice You Have Heard",
            "required_cues": ["said", "told", "advised", "explained", "suggested", "mentioned"],
            "prompts": [
                {
                    "prompt": "Share a piece of advice a mentor, teacher, or friend gave you and why it mattered.",
                    "target_sentences": 3,
                    "target_seconds": 40,
                    "fallback_question": "What is the best advice someone ever gave you about learning or communication?",
                    "starter_frame": "A mentor told me that ___. I found this helpful because ___.",
                    "model_answer": "A mentor told me that clarity matters more than sounding fancy. Simple, accurate sentences win every time.",
                },
            ],
        },
    ],
    "IELTS Speaking": [
        {
            "id": "ielts_hedging_speculation",
            "grammar_name": "IELTS Part 3 — Nuanced Hedging, Modals & Concession",
            "grammar_formula": "While / Although + clause, + modal deduction / hedging (tend to, arguably, is likely to)",
            "topic_title": "Technology, Education & Modern Work",
            "required_cues": ["tend to", "likely to", "although", "while", "whereas", "arguably", "may ", "might ", "could "],
            "prompts": [
                {
                    "prompt": "Discuss whether digital tools improve real-world communication skills or weaken them.",
                    "target_sentences": 4,
                    "target_seconds": 50,
                    "fallback_question": "While digital tools make practice accessible, do people rely on them too heavily?",
                    "starter_frame": "While digital tools can ___, they may also ___ if ___. Ultimately, ___.",
                    "model_answer": "While digital tools make daily practice accessible, they cannot replace real human interaction alone. Active speaking determines real progress.",
                },
            ],
        },
        {
            "id": "ielts_part2_narrative_arc",
            "grammar_name": "IELTS Part 2 — Complex Clauses & Time/Contrast Connectors",
            "grammar_formula": "Subordinating conjunctions (not only... but also, despite, which, however)",
            "topic_title": "A Challenge That Changed Your Approach",
            "required_cues": ["not only", "despite", "although", "which", "who", "however", "therefore"],
            "prompts": [
                {
                    "prompt": "Describe a demanding challenge you faced, how you responded step by step, and what changed afterward.",
                    "target_sentences": 4,
                    "target_seconds": 60,
                    "fallback_question": "Tell me about a time when something didn't go as planned and what you learned.",
                    "starter_frame": "One challenge occurred when ___, which forced me to ___. Despite ___, I ___.",
                    "model_answer": "One challenge occurred when plans shifted quickly, which pushed me to stay calm. Despite time pressure, I broke it into steps and learned a lot.",
                },
            ],
        },
    ],
}


def get_grammar_topics_for_level(level: str) -> List[Dict[str, Any]]:
    return CURRICULUM.get(level, [])


def get_prompt_item(level: str, grammar_id: str, prompt_index: int = 0) -> Dict[str, Any]:
    topics = get_grammar_topics_for_level(level)
    if not topics:
        return {
            "grammar_id": "default",
            "grammar_name": "General Spoken English",
            "grammar_formula": "Subject + Verb + Object / Complement",
            "required_cues": [],
            "topic_title": "Everyday Speaking",
            "prompt": "Speak clearly about your day and what you are working on.",
            "target_sentences": 2,
            "target_seconds": 20,
            "fallback_question": "What did you do today, and what are you planning next?",
            "starter_frame": "Today I ___. Next, I plan to ___.",
            "model_answer": "Today I practiced speaking English carefully. Next, I plan to review my notes.",
        }

    chosen_topic = next((t for t in topics if t["id"] == grammar_id), topics[0])
    prompts = chosen_topic.get("prompts", [])
    if not prompts:
        prompts = [
            {
                "prompt": f"Give an example using {chosen_topic['grammar_name']}.",
                "target_sentences": 2,
                "target_seconds": 20,
                "fallback_question": f"Can you answer a question using {chosen_topic['grammar_name']}?",
                "starter_frame": "I ___.",
                "model_answer": "I practice speaking every day.",
            }
        ]

    safe_idx = prompt_index % len(prompts)
    p = prompts[safe_idx]
    return {
        "grammar_id": chosen_topic["id"],
        "grammar_name": chosen_topic["grammar_name"],
        "grammar_formula": chosen_topic["grammar_formula"],
        "required_cues": chosen_topic.get("required_cues", []),
        "topic_title": chosen_topic["topic_title"],
        "prompt": p["prompt"],
        "target_sentences": p.get("target_sentences", 2),
        "target_seconds": p.get("target_seconds", 20),
        "fallback_question": p.get("fallback_question", p["prompt"]),
        "starter_frame": p.get("starter_frame", ""),
        "model_answer": p.get("model_answer", ""),
    }


def get_random_prompt_for_level(level: str) -> Optional[Dict[str, Any]]:
    topics = get_grammar_topics_for_level(level)
    if not topics:
        return None
    topic = random.choice(topics)
    prompts = topic.get("prompts", [])
    idx = random.randrange(len(prompts)) if prompts else 0
    return {
        "grammar_id": topic["id"],
        "prompt_index": idx,
    }
