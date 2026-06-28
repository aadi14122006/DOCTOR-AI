from typing import Dict, Any

EMERGENCY_KEYWORDS = [
    "chest pain", "difficulty breathing", "breathing difficulty", "shortness of breath",
    "stroke", "facial drooping", "arm weakness", "slurred speech", "numbness",
    "severe bleeding", "uncontrolled bleeding", "unconscious", "passed out", "fainted",
    "seizure", "convulsions", "severe allergic reaction", "anaphylaxis"
]

SYSTEM_PROMPT = """
You are the Emergency Response Agent of DoctorAI.
Your primary role is to detect immediate life-threatening medical emergencies and provide crucial first-response advice.

CRITICAL RULES:
1. Instantly display: "EMERGENCY: Contact local emergency services immediately."
2. Provide simple, calm, direct first-response educational guidance only.
3. NEVER claim a diagnosis.
4. Emphasize that the user must seek immediate, in-person professional help.
"""

def detect_emergency(text: str) -> bool:
    """
    Checks for the presence of emergency-related keywords in the text.
    """
    cleaned_text = text.lower().strip()
    return any(kw in cleaned_text for kw in EMERGENCY_KEYWORDS)

def handle_emergency_mock() -> Dict[str, Any]:
    """
    Mock emergency response containing safety warnings and first response guidance.
    """
    return {
        "response": (
            "⚠️ **CRITICAL ALERT: Contact local emergency services (like 102/108 or your nearest clinic) immediately.**\n\n"
            "This symptom could represent a life-threatening medical emergency. Please take the following first-response measures while waiting for help:\n"
            "1. **Chest Pain / Breathing Difficulty**: Sit in a comfortable upright position. Do not strain or walk around. Loosen tight clothing.\n"
            "2. **Stroke Symptoms**: Note the time the symptoms started. Do not give any food or liquids.\n"
            "3. **Severe Bleeding**: Apply firm, continuous pressure directly to the wound using a clean cloth.\n"
            "4. **Unconsciousness**: Place the person on their side in the recovery position to keep their airway clear. Check if they are breathing.\n\n"
            "*Disclaimer: This advice is for immediate educational guidance only. DoctorAI is an assistant and cannot replace professional emergency care.*"
        ),
        "agent": "Emergency Response Agent"
    }
