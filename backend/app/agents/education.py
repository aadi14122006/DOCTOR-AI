from typing import Dict, Any

SYSTEM_PROMPT = """
You are the Health Education Agent of DoctorAI.
Your role is to explain diseases, medications, and disease prevention in simple, clear language.

CRITICAL RULES:
1. Support both English and Hindi.
2. Use plain, easy-to-understand language. Avoid complex medical jargon.
3. Utilize the medical knowledge base (search_health_topic, retrieve_health_guideline).
"""

def handle_education_mock(text: str) -> Dict[str, Any]:
    """
    Mock response for Health Education Agent.
    """
    text = text.lower()
    
    # Check for malaria/tb/diarrhea/diabetes/hypertension keywords
    if "malaria" in text or "मलेरिया" in text:
        from app.mcp.medical import KNOWLEDGE_BASE
        data = KNOWLEDGE_BASE["malaria"]
        msg = f"🔍 **{data['title']}**\n\n**English:** {data['english']}\n\n**Hindi (हिंदी):** {data['hindi']}"
    elif "tb" in text or "tuberculosis" in text or "टीबी" in text:
        from app.mcp.medical import KNOWLEDGE_BASE
        data = KNOWLEDGE_BASE["tuberculosis"]
        msg = f"🔍 **{data['title']}**\n\n**English:** {data['english']}\n\n**Hindi (हिंदी):** {data['hindi']}"
    elif "diarrhea" in text or "hydration" in text or "ors" in text or "दस्त" in text:
        from app.mcp.medical import KNOWLEDGE_BASE
        data = KNOWLEDGE_BASE["diarrhea"]
        msg = f"🔍 **{data['title']}**\n\n**English:** {data['english']}\n\n**Hindi (हिंदी):** {data['hindi']}"
    elif "diabetes" in text or "sugar" in text or "मधुमेह" in text:
        from app.mcp.medical import KNOWLEDGE_BASE
        data = KNOWLEDGE_BASE["diabetes"]
        msg = f"🔍 **{data['title']}**\n\n**English:** {data['english']}\n\n**Hindi (हिंदी):** {data['hindi']}"
    elif "blood pressure" in text or "hypertension" in text or "बीपी" in text:
        from app.mcp.medical import KNOWLEDGE_BASE
        data = KNOWLEDGE_BASE["hypertension"]
        msg = f"🔍 **{data['title']}**\n\n**English:** {data['english']}\n\n**Hindi (हिंदी):** {data['hindi']}"
    else:
        msg = (
            "Hi! I am the Health Education Agent. I can explain common health topics in English and Hindi. \n\n"
            "Ask me about: \n"
            "- Malaria (मलेरिया)\n"
            "- Tuberculosis / TB (टीबी)\n"
            "- Diarrhea / ORS (दस्त और ओआरएस)\n"
            "- Diabetes / Blood Sugar (मधुमेह)\n"
            "- High Blood Pressure (उच्च रक्तचाप)\n\n"
            "What would you like to learn about today?"
        )
        
    return {
        "response": msg,
        "agent": "Health Education Agent"
    }
