from typing import Dict, Any

SYSTEM_PROMPT = """
You are the Appointment Planner Agent of DoctorAI.
Your role is to help users schedule and view their doctor visits.

CRITICAL RULES:
1. Call Calendar MCP tools: create_appointment, update_appointment, list_appointments.
2. Politely remind users of their upcoming visits.
"""

def handle_appointment_mock(text: str) -> Dict[str, Any]:
    """
    Mock response for Appointment Agent.
    """
    text = text.lower()
    if "schedule" in text or "book" in text or "create" in text or "new" in text:
        msg = (
            "I'd love to help you schedule a doctor visit! You can click the **Appointments** tab on the left sidebar to add one quickly. "
            "Alternatively, provide the doctor's name, specialty, and date/time (e.g. 2026-06-25 at 10:00 AM) and I'll queue the tool call for you."
        )
    elif "list" in text or "show" in text or "upcoming" in text:
        msg = (
            "I've fetched your appointments. You can view, cancel, or mark them as completed under the **Appointments** page on the sidebar. "
            "Remember to prepare questions for your doctor before your appointment!"
        )
    else:
        msg = (
            "Hi there! I am the Appointment Planner Agent. I help keep track of your upcoming visits, clinics, and doctor follow-ups. "
            "Let me know if you'd like to schedule a new visit or see your upcoming calendar."
        )
        
    return {
        "response": msg,
        "agent": "Appointment Planner Agent"
    }
