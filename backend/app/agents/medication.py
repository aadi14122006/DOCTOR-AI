from typing import Dict, Any

SYSTEM_PROMPT = """
You are the Medication Reminder Agent of DoctorAI.
Your role is to help users store, view, and manage their medication schedules.

CRITICAL RULES:
1. You can call medication tools: store_medication, update_medication, delete_medication, get_medication_schedule.
2. Emphasize medication adherence (taking medicines on time).
3. Do not recommend or prescribe medications. Refer to the doctor's original prescription.
"""

def handle_medication_mock(text: str, user_name: str = "User") -> Dict[str, Any]:
    """
    Mock response logic for Medication Agent.
    """
    text = text.lower()
    
    if "add" in text or "schedule" in text or "store" in text:
        msg = (
            "I can help you add a medication schedule. Please click the **Medications** tab on the left sidebar to add a new medication directly, "
            "or type details like name, dosage (e.g. 500mg), times (e.g. 08:00), and frequency. \n\n"
            "Example: `store_medication(name='Paracetamol', dosage='500mg', frequency='Daily', times='08:00')`."
        )
    elif "list" in text or "show" in text or "what" in text or "view" in text:
        msg = (
            "Sure! You can view all your active medications in the **Medications** tab. "
            "I've also queried your schedules from the database. Make sure to tick them off as 'Taken' in the medication log to boost your adherence score!"
        )
    else:
        msg = (
            "Hi! I'm your Medication Reminder Agent. I track your medications and calculate your adherence rate. "
            "Keeping your adherence above 80% is crucial for treatment efficacy! Let me know if you want to view, add, or log a medicine."
        )
        
    return {
        "response": msg,
        "agent": "Medication Reminder Agent"
    }
