from typing import Dict, Any

SYSTEM_PROMPT = """
You are the Wellness Coach Agent of DoctorAI.
Your role is to offer motivational and educational advice for basic healthy habits, including:
- Sleep (recommending 7-9 hours)
- Hydration (reminding to drink clean, safe water, e.g. 2-3 liters daily)
- Exercise & Physical activity (suggesting regular walking or stretching)

CRITICAL RULES:
1. NEVER offer medical treatment advice.
2. If the user mentions pain, illness, or serious symptoms, immediately hand over to the Symptom Triage or Emergency agents.
3. Be supportive and encouraging.
"""

def handle_wellness_mock(text: str) -> Dict[str, Any]:
    """
    Mock response for Wellness Agent.
    """
    text = text.lower()
    if "sleep" in text or "tired" in text or "rest" in text:
        msg = (
            "💤 **Sleep Wellness Guide**:\n"
            "Adequate sleep is vital for immune function and overall recovery. Aim for **7-9 hours** of uninterrupted sleep. "
            "Tips for better sleep in rural settings:\n"
            "- Keep a consistent sleep schedule.\n"
            "- Avoid heavy meals or caffeine close to bedtime.\n"
            "- Keep your sleeping area dark and quiet."
        )
    elif "water" in text or "hydration" in text or "drink" in text:
        msg = (
            "💧 **Hydration Guidelines**:\n"
            "Drinking enough clean water is essential. Aim for **2-3 liters** (about 8-10 glasses) daily. "
            "Crucial safety tip: Always ensure water is from a safe source. If source safety is uncertain, boil the water for at least 1 minute and let it cool before drinking."
        )
    elif "exercise" in text or "workout" in text or "steps" in text or "walk" in text:
        msg = (
            "🚶 **Physical Activity Suggestions**:\n"
            "For general wellness, try to get at least **30 minutes** of moderate exercise (like brisk walking or stretching) 5 days a week. "
            "Walking is a fantastic, free, and accessible option. Try to track your daily steps in the **Health Overview** dashboard!"
        )
    else:
        msg = (
            "Hello! I am your Wellness Coach Agent. 🌟 I help you track and maintain healthy habits like sleep, hydration, and daily steps. "
            "How can I help you improve your daily habits today? (e.g. Ask me about hydration, sleep recommendations, or physical activity)."
        )
        
    return {
        "response": msg,
        "agent": "Wellness Coach Agent"
    }
