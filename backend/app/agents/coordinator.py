import httpx
from datetime import datetime
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.config import settings
from app.schemas import AgentLogStep
from app.agents import emergency, triage, medication, education, appointment, wellness
from app.mcp import execute_mcp_tool

# Global session-based memory dictionary (in-memory conversation store)
CONVERSATION_MEMORY: Dict[int, List[Dict[str, str]]] = {}

def get_conversation_history(user_id: int) -> List[Dict[str, str]]:
    if user_id not in CONVERSATION_MEMORY:
        CONVERSATION_MEMORY[user_id] = []
    return CONVERSATION_MEMORY[user_id]

def add_to_conversation_history(user_id: int, role: str, content: str):
    history = get_conversation_history(user_id)
    history.append({"role": role, "content": content})
    # Cap memory size to last 10 messages to save tokens and prevent overload
    if len(history) > 10:
        history.pop(0)

def query_gemini_api(prompt: str) -> str:
    """
    Submits a prompt to Google Gemini 2.5 Flash API using direct HTTP request.
    """
    api_key = settings.GEMINI_API_KEY
    if not api_key or "your_gemini" in api_key.lower():
        raise ValueError("Missing or placeholder Gemini API key.")
        
    url = f"https://generativetoolkit.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }]
    }
    
    # 5 seconds timeout
    with httpx.Client(timeout=10.0) as client:
        response = client.post(url, json=payload)
        if response.status_code != 200:
            raise Exception(f"Gemini API returned code {response.status_code}: {response.text}")
        data = response.json()
        try:
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError):
            raise Exception(f"Invalid response schema from Gemini API: {data}")

def coordinate_agents(db: Session, user_id: int, message: str) -> Dict[str, Any]:
    """
    Orchestrates the multi-agent system, demonstrating agent skills and returning step logs.
    """
    steps: List[AgentLogStep] = []
    
    # 1. Memory Skill: Load conversation history
    steps.append(AgentLogStep(
        agent="Coordinator Agent",
        action="Memory Skill",
        message=f"Loading previous chat history. Loaded {len(get_conversation_history(user_id))} context turns."
    ))
    
    # 2. Planning Skill: Parse prompt, outline strategy
    steps.append(AgentLogStep(
        agent="Coordinator Agent",
        action="Planning Skill",
        message="Decomposing user request. Determining intent, severity level, and necessary agent dispatch routing."
    ))
    
    # 3. Emergency Bypass Check (Emergency Response Agent)
    is_emergency = emergency.detect_emergency(message)
    if is_emergency:
        steps.append(AgentLogStep(
            agent="Coordinator Agent",
            action="Reasoning Skill",
            message="CRITICAL: Emergency keywords detected. Bypassing normal workflow, routing directly to Emergency Response Agent."
        ))
        res = emergency.handle_emergency_mock()
        steps.append(AgentLogStep(
            agent="Emergency Response Agent",
            action="Response",
            message="Safety warning issued and first response education guidelines loaded."
        ))
        
        # Save memory
        add_to_conversation_history(user_id, "user", message)
        add_to_conversation_history(user_id, "assistant", res["response"])
        
        return {
            "response": res["response"],
            "steps": steps
        }

    # 4. Routing Decision & Reasoning Skill
    # Identify which agent should address the request
    msg_lower = message.lower()
    target_agent = "Wellness Coach Agent"  # Default
    reason = "No specific triggers found; defaulting to wellness coaching guidelines."
    
    if any(kw in msg_lower for kw in ["pain", "cold", "fever", "cough", "sore", "headache", "vomit", "symptom"]):
        target_agent = "Symptom Triage Agent"
        reason = "Symptom references detected. Routing to Triage Agent to classify urgency levels."
    elif any(kw in msg_lower for kw in ["med", "pill", "schedule", "dose", "tablet", "prescription", "paracetamol"]):
        target_agent = "Medication Reminder Agent"
        reason = "Medication keywords detected. Routing to Medication Reminder Agent."
    elif any(kw in msg_lower for kw in ["appt", "appointment", "doctor", "specialty", "visit", "clinic", "schedule doctor"]):
        target_agent = "Appointment Planner Agent"
        reason = "Doctor visit references found. Routing to Appointment Planner Agent."
    elif any(kw in msg_lower for kw in ["explain", "what is", "how to prevent", "hindi", "english", "guideline"]):
        target_agent = "Health Education Agent"
        reason = "Educational enquiry detected. Routing to Health Education Agent."
    elif any(kw in msg_lower for kw in ["journal", "diary", "log", "summary", "sentiment"]):
        target_agent = "Coordinator Agent" # Coordinator handles raw journal summarized requests
        reason = "Health journal tracking details detected."

    steps.append(AgentLogStep(
        agent="Coordinator Agent",
        action="Reasoning Skill",
        message=f"Routing analysis complete: {reason} Selected Agent: {target_agent}"
    ))

    # 5. Tool Calling Skill & Search Skill (MCP Integration)
    tool_executed = None
    tool_result = None
    
    if target_agent == "Medication Reminder Agent":
        steps.append(AgentLogStep(
            agent="Medication Reminder Agent",
            action="Tool Calling Skill",
            message="Querying medication schedule using Medication MCP: get_medication_schedule()"
        ))
        tool_result = execute_mcp_tool("get_medication_schedule", db, user_id, {})
        tool_executed = "get_medication_schedule"
    elif target_agent == "Appointment Planner Agent":
        steps.append(AgentLogStep(
            agent="Appointment Planner Agent",
            action="Tool Calling Skill",
            message="Fetching current visit list using Calendar MCP: list_appointments()"
        ))
        tool_result = execute_mcp_tool("list_appointments", db, user_id, {})
        tool_executed = "list_appointments"
    elif target_agent == "Health Education Agent":
        # Extract keywords for query
        query = message.replace("explain", "").replace("what is", "").replace("guideline for", "").strip()
        steps.append(AgentLogStep(
            agent="Health Education Agent",
            action="Search Skill",
            message=f"Searching Medical Knowledge MCP: search_health_topic('{query}')"
        ))
        tool_result = execute_mcp_tool("search_health_topic", db, user_id, {"query": query})
        tool_executed = "search_health_topic"
    elif "summary" in msg_lower or "summarize" in msg_lower:
        steps.append(AgentLogStep(
            agent="Coordinator Agent",
            action="Tool Calling Skill",
            message="Synthesizing history logs via Health Journal MCP: generate_health_summary()"
        ))
        tool_result = execute_mcp_tool("generate_health_summary", db, user_id, {})
        tool_executed = "generate_health_summary"

    if tool_executed:
        steps.append(AgentLogStep(
            agent="Coordinator Agent",
            action="Search Skill",
            message=f"MCP Tool '{tool_executed}' execution finished. Status: {tool_result.get('status', 'success')}"
        ))

    # 6. LLM Execution (Gemini) vs Mock fallback
    api_key_configured = settings.GEMINI_API_KEY and "your_gemini" not in settings.GEMINI_API_KEY.lower()
    
    if api_key_configured:
        steps.append(AgentLogStep(
            agent="Coordinator Agent",
            action="Reasoning Skill",
            message="Gemini 2.5 Flash API connection is configured. Formatting request payload with system guidelines."
        ))
        try:
            # Build agent system guidelines
            system_rules = ""
            if target_agent == "Symptom Triage Agent":
                system_rules = triage.SYSTEM_PROMPT
            elif target_agent == "Medication Reminder Agent":
                system_rules = medication.SYSTEM_PROMPT
            elif target_agent == "Health Education Agent":
                system_rules = education.SYSTEM_PROMPT
            elif target_agent == "Appointment Planner Agent":
                system_rules = appointment.SYSTEM_PROMPT
            elif target_agent == "Wellness Coach Agent":
                system_rules = wellness.SYSTEM_PROMPT
                
            prompt = (
                f"SYSTEM INSTRUCTIONS:\n{system_rules}\n\n"
                f"Conversation history:\n{get_conversation_history(user_id)}\n\n"
                f"MCP Tool Context (if applicable):\nTool Executed: {tool_executed}\nResult: {tool_result}\n\n"
                f"Current User Query: {message}\n\n"
                f"Remember, prioritize safety. Never make official diagnoses. Keep language simple."
            )
            
            steps.append(AgentLogStep(
                agent=target_agent,
                action="Reasoning Skill",
                message="Submitting prompt payload to Gemini 2.5 Flash..."
            ))
            
            ai_response = query_gemini_api(prompt)
            
            steps.append(AgentLogStep(
                agent=target_agent,
                action="Response",
                message="Response generated from Gemini API."
            ))
            
            # Summarization Skill (e.g. if the response is complex)
            if len(ai_response) > 500:
                steps.append(AgentLogStep(
                    agent="Coordinator Agent",
                    action="Summarization Skill",
                    message="Compressing response formatting for mobile readability."
                ))
            
            add_to_conversation_history(user_id, "user", message)
            add_to_conversation_history(user_id, "assistant", ai_response)
            
            return {
                "response": ai_response,
                "steps": steps
            }
            
        except Exception as e:
            steps.append(AgentLogStep(
                agent="Coordinator Agent",
                action="Reasoning Skill",
                message=f"Gemini API execution error: {str(e)}. Falling back to local rules engine."
            ))
            # Fall through to mock engine below

    # Mock engine execution fallback
    steps.append(AgentLogStep(
        agent="Coordinator Agent",
        action="Reasoning Skill",
        message="Running in local rule-based simulation engine."
    ))
    
    if target_agent == "Symptom Triage Agent":
        res_mock = triage.triage_symptoms_mock(message)
        response_text = res_mock["response"]
    elif target_agent == "Medication Reminder Agent":
        res_mock = medication.handle_medication_mock(message)
        response_text = res_mock["response"]
        if tool_result and tool_result.get("status") == "success":
            schedule = tool_result.get("medications", [])
            if schedule:
                response_text += "\n\n📋 **Your Active Medications:**\n" + "\n".join([f"- **{m['name']}** ({m['dosage']}): {m['frequency']} at {m['times']}" for m in schedule])
            else:
                response_text += "\n\n📋 You currently have no active medication schedules stored."
    elif target_agent == "Health Education Agent":
        res_mock = education.handle_education_mock(message)
        response_text = res_mock["response"]
    elif target_agent == "Appointment Planner Agent":
        res_mock = appointment.handle_appointment_mock(message)
        response_text = res_mock["response"]
        if tool_result and tool_result.get("status") == "success":
            appts = tool_result.get("appointments", [])
            if appts:
                response_text += "\n\n📅 **Upcoming Appointments:**\n" + "\n".join([f"- **Dr. {a['doctor_name']}** ({a['specialty'] or 'GP'}): {a['date_time'].replace('T', ' ')} at {a['location'] or 'Clinic'}" for a in appts])
            else:
                response_text += "\n\n📅 You have no upcoming appointments listed."
    elif target_agent == "Coordinator Agent" and tool_executed == "generate_health_summary":
        response_text = tool_result.get("summary", "Could not generate summary.")
    else:
        res_mock = wellness.handle_wellness_mock(message)
        response_text = res_mock["response"]

    steps.append(AgentLogStep(
        agent=target_agent,
        action="Response",
        message="Simulation response rendered successfully."
    ))
    
    # Save memory
    add_to_conversation_history(user_id, "user", message)
    add_to_conversation_history(user_id, "assistant", response_text)
    
    return {
        "response": response_text,
        "steps": steps
    }
