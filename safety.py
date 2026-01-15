# safety.py
import re
from typing import Tuple, Dict

# NOTE: This is a simple keyword-based starter. In production, use clinical validated detectors / clinician review.
CRISIS_KEYWORDS = [
    "suicide", "kill myself", "end my life", "want to die", "cannot go on", "cant go on",
    "hurting myself", "self harm", "cut myself", "i'm going to kill myself", "i want to die"
]

def check_crisis(text: str) -> Tuple[bool, Dict]:
    """
    Return (is_crisis, info) where is_crisis True if urgent language detected.
    """
    t = text.lower()
    for kw in CRISIS_KEYWORDS:
        if kw in t:
            return True, {"trigger": kw}
    # regex for self-harm intent
    if re.search(r"\b(suicid(e|al)|want to die|kill myself)\b", t):
        return True, {"pattern": "regex_match"}
    # else not crisis
    return False, {}

def emergency_message(country_hint: str = None) -> str:
    """
    Provide emergency instructions. IMPORTANT: Replace with verified local numbers/links.
    """
    msg = (
        "I am sorry you're feeling this way. I am not a human clinician. "
        "If you are in immediate danger, please call your local emergency number now.\n\n"
        "If you are in India, call the national helpline or local emergency services. "
        "If you are outside India, please call your country's emergency services or your local suicide prevention hotline.\n\n"
        "Would you like me to show crisis resources or contact information for your country?"
    )
    return msg
