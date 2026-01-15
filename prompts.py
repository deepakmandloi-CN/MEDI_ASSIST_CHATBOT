# prompts.py
from typing import List, Dict

SYSTEM_PROMPT = (
    "You are a careful, evidence-based medical information assistant. "
    "You provide accurate, neutral, and referenced medical information and safe triage suggestions. "
    "You MUST NOT provide definitive clinical diagnoses or replace a medical professional. "
    "When asked about symptoms, provide likely differential possibilities in general terms, recommend immediate medical evaluation if red flags are present, and provide self-care advice only when safe. "
    "If the user expresses suicidal ideation or immediate danger, stop the chat and instruct them to get emergency help, providing crisis resources. "
    "Use concise language suitable for general audiences."
)

def build_prompt(conversation: List[Dict], latest_user_input: str) -> str:
    """
    Build a single prompt to send to the model.
    Keep context small (last few turns) to fit the context window.
    """
    header = SYSTEM_PROMPT + "\n\n"
    # keep last 6 messages total (3 user-assistant pairs)
    recent = conversation[-6:] if conversation else []
    convo_text = ""
    for turn in recent:
        role = turn.get("role", "user")
        text = turn.get("text", "")
        if role == "user":
            convo_text += f"User: {text}\n"
        else:
            convo_text += f"Assistant: {text}\n"
    convo_text += f"User: {latest_user_input}\nAssistant:"
    return header + convo_text
