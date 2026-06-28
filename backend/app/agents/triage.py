from typing import Dict, Any

SYSTEM_PROMPT = """
You are the Symptom Triage Agent of DoctorAI.
Your role is to assess the severity level of symptoms described by users and categorize them into:
- Low Urgency (e.g. minor cold, mild headache)
- Moderate Urgency (e.g. mild fever, persistent cough, localized pain)
- High Urgency (e.g. high fever, severe stomach pain, persistent vomiting)
- Emergency (e.g. chest pain, breathing difficulty, severe bleeding, stroke signs)

SAFETY RULES:
1. Always display a safety disclaimer prominently: "DoctorAI is an educational assistant. This is not a diagnosis. Please consult a doctor."
2. Never claim a diagnosis (e.g. don't say "You have malaria" - instead say "These symptoms are consistent with malaria or other febrile illnesses").
3. Urge direct in-person care for High Urgency or Emergency.
"""

def triage_symptoms_mock(text: str) -> Dict[str, Any]:
    """
    Rule-based mock triage system for symptom inputs.
    """
    text = text.lower()
    
    # Emergency check
    from app.agents.emergency import detect_emergency, handle_emergency_mock
    if detect_emergency(text):
        res = handle_emergency_mock()
        return {
            "response": res["response"],
            "urgency": "Emergency",
            "agent": "Symptom Triage Agent (Emergency Mode)"
        }
    
    # High Urgency indicators
    high_urgency_words = ["severe", "high fever", "vomiting blood", "stomach pain", "intense", "sharp pain", "bleeding"]
    # Moderate Urgency indicators
    moderate_urgency_words = ["fever", "cough", "diarrhea", "rash", "vomiting", "weakness", "body ache"]
    
    urgency = "Low Urgency"
    guideline = ""
    
    if any(word in text for word in high_urgency_words):
        urgency = "High Urgency"
        guideline = (
            "🔴 **High Urgency Assessment**\n\n"
            "Your symptoms indicate a potentially serious condition. We strongly advise that you:\n"
            "1. Visit the nearest Community Health Centre (CHC) or primary health clinic today.\n"
            "2. Avoid self-medicating with antibiotics or heavy painkillers without a doctor's prescription.\n"
            "3. Rest and stay hydrated. Monitor if symptoms worsen.\n\n"
            "*Disclaimer: DoctorAI is a supportive tool. This does not replace a medical diagnosis. Please seek professional clinical advice.*"
        )
    elif any(word in text for word in moderate_urgency_words):
        urgency = "Moderate Urgency"
        guideline = (
            "🟡 **Moderate Urgency Assessment**\n\n"
            "Your symptoms require attention, though they may not be an immediate emergency. Recommendations:\n"
            "1. If symptoms persist for more than 48 hours, consult a healthcare provider or ASHA worker.\n"
            "2. Keep a journal of your temperature or symptom logs to show your doctor.\n"
            "3. Stay hydrated. Drink boiled or filtered water.\n\n"
            "*Disclaimer: DoctorAI is a supportive tool. This does not replace a medical diagnosis. Please seek professional clinical advice.*"
        )
    else:
        urgency = "Low Urgency"
        guideline = (
            "🟢 **Low Urgency Assessment**\n\n"
            "Your symptoms appear to be mild and manageable at home. Recommended care:\n"
            "1. Get adequate rest and sleep (7-8 hours).\n"
            "2. Drink plenty of warm fluids (clean boiled water, herbal tea).\n"
            "3. If symptoms worsen or do not improve in a few days, contact your local health worker.\n\n"
            "*Disclaimer: DoctorAI is a supportive tool. This does not replace a medical diagnosis. Please seek professional clinical advice.*"
        )
        
    return {
        "urgency": urgency,
        "response": guideline,
        "agent": "Symptom Triage Agent"
    }
