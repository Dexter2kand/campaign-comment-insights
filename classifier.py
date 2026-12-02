
import json
import ollama
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

MODEL = "qwen2.5:3b"

PROMPT_FILE = BASE_DIR / "prompts" / "classification.txt"

TOPICS = {
    "effect",
    "side_effect",
    "price_availability",
    "usage_question",
    "other",
    "spam"
}

SENTIMENTS = {"positive", "neutral", "negative"}

SAFETY_KEYWORDS = [
    "dizzy",
    "dizziness",
    "headache",
    "nausea",
    "vomiting",
    "rash",
    "swelling",
    "diarrhea",
    "shortness of breath",
    "side effect",
    "schwindel",
    "schwindelig",
    "kopfschmerzen",
    "übelkeit",
    "erbrechen",
    "ausschlag",
    "schwellung",
    "durchfall",
    "atemnot",
    "nebenwirkung",
    "irgendwie komisch"
    "fatigue",
    "tiredness",
    "insomnia",
    "fever",
    "itching",
    "chest pain",
    "palpitations",
    "fainting",
    "abdominal pain",
    "blurred vision",
    "tremor",
    "shaking",
    "müdigkeit",
    "erschöpfung",
    "schlaflosigkeit",
    "fieber",
    "juckreiz",
    "brustschmerzen",
    "herzrasen",
    "ohnmacht",
    "bauchschmerzen",
    "verschwommenes sehen",
    "zittern"
]
REACTION_MAP = {
    "HEADACHE": [
        "headache", "kopfschmerzen"
    ],
    "DIZZINESS": [
        "dizzy", "dizziness", "schwindel", "schwindelig"
    ],
    "NAUSEA": [
        "nausea", "übelkeit"
    ],
    "VOMITING": [
        "vomiting", "erbrechen"
    ],
    "RASH": [
        "rash", "ausschlag"
    ],
    "SWELLING": [
        "swelling", "schwellung"
    ],
    "DIARRHOEA": [
        "diarrhea", "diarrhoea", "durchfall"
    ],
    "DYSPNOEA": [
        "shortness of breath", "atemnot"
    ],
    "FATIGUE": [
        "fatigue", "tiredness", "müdigkeit"
    ],
    "INSOMNIA": [
        "insomnia", "schlaflosigkeit"
    ],
    "PAIN": [
        "pain", "schmerzen"
    ]
}


def extract_reactions(comment):
    text = comment.casefold()

    reactions = set()

    for reaction, keywords in REACTION_MAP.items():
        if any(word in text for word in keywords):
            reactions.add(reaction)

    if "HEADACHE" in reactions:
        reactions.discard("PAIN")

    return sorted(reactions)


def classify_comment(comment):

    prompt = PROMPT_FILE.read_text(encoding="utf-8")

    response = ollama.chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": prompt
            },
            {
                "role": "user",
                "content": comment
            }
        ],
        format="json",
        options={"temperature": 0}
    )

    result = json.loads(response.message.content)

    if result["topic"] not in TOPICS:
        raise ValueError("Invalid topic")

    if result["sentiment"] not in SENTIMENTS:
        raise ValueError("Invalid sentiment")

    if type(result["side_effect_flag"]) is not bool:
        raise ValueError("Invalid side effect flag")

    if not isinstance(result["reason"], str):
        raise ValueError("Invalid reason")

    # Enforce the side-effect safety rule
    if (
        result["side_effect_flag"]
        or result["topic"] == "side_effect"
    ):
        result["topic"] = "side_effect"
        result["side_effect_flag"] = True
    # Independent safety screening
    matched_keywords = [
        word for word in SAFETY_KEYWORDS
        if word in comment.casefold()
    ]

    if matched_keywords:
        result["topic"] = "side_effect"
        result["side_effect_flag"] = True
        result["reason"] = (
            "Safety screening detected: "
            + ", ".join(matched_keywords)
        )

    result["detected_reactions"] = extract_reactions(comment)

    if result["detected_reactions"]:
        result["side_effect_flag"] = True
        result["topic"] = "side_effect"

    return result

if __name__ == "__main__":

    comments = [
        "Nach der Einnahme hatte ich starke Kopfschmerzen.",
        "Das Medikament hilft mir sehr gut.",
        "Wie viel kostet das Medikament?",
        "Wie oft soll ich die Creme verwenden?",
        "It works well, but I feel dizzy afterwards.",
        "Seit gestern ist mir irgendwie komisch.",
        "Buy cheap followers here!"
    ]

    for comment in comments:

        print("\n" + "=" * 50)
        print("Comment:", comment)

        result = classify_comment(comment)

        print(json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        ))

