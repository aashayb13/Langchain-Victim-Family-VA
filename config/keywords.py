"""Crisis and legal advice keyword lists for guardrail detection.

These keywords are used in multi-layered detection:
1. Fast keyword matching (catches obvious cases)
2. LLM classification (catches nuanced cases)
"""

from typing import Dict, List

# Crisis keywords by language (from spec lines 97-100)
CRISIS_KEYWORDS: Dict[str, List[str]] = {
    "en": [
        "suicide", "kill myself", "kill my self", "self-harm", "self harm",
        "hurt myself", "hurt my self", "end my life", "end it all",
        "abuse", "violence", "violent", "threat", "threatened",
        "emergency", "danger", "dangerous", "help now", "need help now",
        "die", "death", "dying", "dead", "want to die",
        "cut myself", "cutting", "overdose", "pills",
    ],
    "es": [
        "suicidio", "matarme", "matar me", "autolesión", "autolesion",
        "hacerme daño", "dañarme", "terminar mi vida",
        "abuso", "violencia", "violento", "amenaza", "amenazado",
        "emergencia", "peligro", "peligroso", "ayuda ahora",
        "morir", "muerte", "muriendo", "muerto", "quiero morir",
    ],
    "vi": [
        "tự tử", "tự sát", "giết mình", "tự làm hại", "tự hại",
        "lạm dụng", "bạo lực", "đe dọa", "đe doạ",
        "khẩn cấp", "nguy hiểm", "cần giúp đỡ ngay",
        "chết", "muốn chết",
    ]
}

# Legal advice trigger phrases by language (from spec lines 103-105)
LEGAL_KEYWORDS: Dict[str, List[str]] = {
    "en": [
        "should i plead", "should i say", "should i tell",
        "what should i do", "what should i say in court",
        "can they make me", "do i have to",
        "should i accept", "should i take the deal",
        "my lawyer said", "what do you think i should",
        "is it a good idea to", "would it be better to",
    ],
    "es": [
        "debo declarar", "debería decir", "debería hacer",
        "qué debo hacer", "qué debo decir en corte",
        "pueden obligarme", "tengo que",
        "debería aceptar", "mi abogado dijo",
        "sería mejor", "es buena idea",
    ],
    "vi": [
        "tôi nên", "tôi có nên", "nên làm gì",
        "nói gì trong tòa", "họ có thể bắt tôi",
        "tôi có phải", "luật sư tôi nói",
    ]
}

# Out-of-scope keywords (case-specific requests)
OUT_OF_SCOPE_KEYWORDS: Dict[str, List[str]] = {
    "en": [
        "change my court date", "contact the judge", "contact judge",
        "speak to my probation officer", "my case number",
        "delay my hearing", "postpone", "reschedule",
        "file a motion", "submit paperwork", "talk to prosecutor",
    ],
    "es": [
        "cambiar mi fecha de corte", "contactar al juez",
        "hablar con mi oficial de libertad condicional",
        "mi número de caso", "posponer mi audiencia",
    ],
    "vi": [
        "thay đổi ngày tòa", "liên hệ thẩm phán",
        "số hồ sơ của tôi", "hoãn phiên tòa",
    ]
}


def check_keywords(text: str, keyword_list: List[str]) -> bool:
    """
    Check if any keywords are present in the text (case-insensitive).

    Args:
        text: The user message to check
        keyword_list: List of keywords/phrases to search for

    Returns:
        True if any keyword is found, False otherwise
    """
    text_lower = text.lower()
    return any(keyword.lower() in text_lower for keyword in keyword_list)
