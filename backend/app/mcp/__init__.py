from sqlalchemy.orm import Session
from typing import Dict, Any, Callable
from app.mcp.medical import search_health_topic, retrieve_health_guideline
from app.mcp.medication import store_medication, update_medication, delete_medication, get_medication_schedule
from app.mcp.calendar import create_appointment, update_appointment, list_appointments
from app.mcp.journal import save_health_entry, retrieve_history, generate_health_summary

# Tool metadata registry detailing parameters and descriptions (useful for agent prompts & instructions)
MCP_TOOLS_METADATA = {
    "search_health_topic": {
        "description": "Searches for health topics and guidelines in English and Hindi.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "The symptom, condition, or disease to search."}
            },
            "required": ["query"]
        }
    },
    "retrieve_health_guideline": {
        "description": "Retrieves public health guidelines for a specific disease.",
        "parameters": {
            "type": "object",
            "properties": {
                "disease": {"type": "string", "description": "The disease name (e.g., malaria, tuberculosis, diabetes)."}
            },
            "required": ["disease"]
        }
    },
    "store_medication": {
        "description": "Adds a new medication schedule.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Name of the medication."},
                "dosage": {"type": "string", "description": "Dosage (e.g., 500mg, 1 tablet)."},
                "frequency": {"type": "string", "description": "Frequency (Daily, Weekly, etc.)."},
                "times": {"type": "string", "description": "Comma-separated daily times (e.g. 08:00, 20:00)."},
                "start_date": {"type": "string", "description": "Start date in YYYY-MM-DD format."},
                "end_date": {"type": "string", "description": "Optional end date in YYYY-MM-DD format."}
            },
            "required": ["name", "dosage", "frequency", "times", "start_date"]
        }
    },
    "update_medication": {
        "description": "Updates an existing medication's settings.",
        "parameters": {
            "type": "object",
            "properties": {
                "med_id": {"type": "integer", "description": "Medication ID to update."},
                "name": {"type": "string", "description": "Updated name."},
                "dosage": {"type": "string", "description": "Updated dosage."},
                "frequency": {"type": "string", "description": "Updated frequency."},
                "times": {"type": "string", "description": "Updated times (comma separated)."},
                "active": {"type": "boolean", "description": "Active status."}
            },
            "required": ["med_id"]
        }
    },
    "delete_medication": {
        "description": "Deletes a medication schedule.",
        "parameters": {
            "type": "object",
            "properties": {
                "med_id": {"type": "integer", "description": "Medication ID to delete."}
            },
            "required": ["med_id"]
        }
    },
    "get_medication_schedule": {
        "description": "Gets all active medications for the user.",
        "parameters": {
            "type": "object",
            "properties": {}
        }
    },
    "create_appointment": {
        "description": "Creates a doctor appointment.",
        "parameters": {
            "type": "object",
            "properties": {
                "doctor_name": {"type": "string", "description": "Name of the physician."},
                "date_time": {"type": "string", "description": "Date and time in ISO format (YYYY-MM-DDTHH:MM:S)."},
                "specialty": {"type": "string", "description": "Optional medical specialty."},
                "location": {"type": "string", "description": "Clinic location or virtual link."},
                "notes": {"type": "string", "description": "Notes for the visit."}
            },
            "required": ["doctor_name", "date_time"]
        }
    },
    "update_appointment": {
        "description": "Updates an appointment's state or time.",
        "parameters": {
            "type": "object",
            "properties": {
                "appt_id": {"type": "integer", "description": "Appointment ID."},
                "doctor_name": {"type": "string", "description": "Doctor's name."},
                "specialty": {"type": "string", "description": "Specialty."},
                "date_time": {"type": "string", "description": "ISO date-time string."},
                "location": {"type": "string", "description": "Location string."},
                "notes": {"type": "string", "description": "Notes."},
                "status": {"type": "string", "description": "Status (scheduled, completed, cancelled)."}
            },
            "required": ["appt_id"]
        }
    },
    "list_appointments": {
        "description": "Lists all doctor visits scheduled by the user.",
        "parameters": {
            "type": "object",
            "properties": {}
        }
    },
    "save_health_entry": {
        "description": "Saves an entry in the personal health journal.",
        "parameters": {
            "type": "object",
            "properties": {
                "content": {"type": "string", "description": "The health update text."},
                "entry_date": {"type": "string", "description": "Date in YYYY-MM-DD format (defaults to today)."}
            },
            "required": ["content"]
        }
    },
    "retrieve_history": {
        "description": "Retrieves the user's health journal history.",
        "parameters": {
            "type": "object",
            "properties": {}
        }
    },
    "generate_health_summary": {
        "description": "Generates a structured medical status summary from journal history.",
        "parameters": {
            "type": "object",
            "properties": {}
        }
    }
}

def execute_mcp_tool(name: str, db: Session, user_id: int, args: Dict[str, Any]) -> Dict[str, Any]:
    """
    Orchestrates the execution of a registered MCP tool by name.
    """
    # 1. Medical Knowledge tools do not require DB/User context (but can receive them)
    if name == "search_health_topic":
        return search_health_topic(query=args.get("query", ""))
    elif name == "retrieve_health_guideline":
        return retrieve_health_guideline(disease=args.get("disease", ""))
        
    # 2. Database tools require Session and User ID
    elif name == "store_medication":
        return store_medication(
            db=db, user_id=user_id,
            name=args.get("name"),
            dosage=args.get("dosage"),
            frequency=args.get("frequency"),
            times=args.get("times"),
            start_date=args.get("start_date"),
            end_date=args.get("end_date")
        )
    elif name == "update_medication":
        return update_medication(
            db=db, user_id=user_id,
            med_id=int(args.get("med_id")),
            name=args.get("name"),
            dosage=args.get("dosage"),
            frequency=args.get("frequency"),
            times=args.get("times"),
            active=args.get("active")
        )
    elif name == "delete_medication":
        return delete_medication(db=db, user_id=user_id, med_id=int(args.get("med_id")))
    elif name == "get_medication_schedule":
        return get_medication_schedule(db=db, user_id=user_id)
        
    elif name == "create_appointment":
        return create_appointment(
            db=db, user_id=user_id,
            doctor_name=args.get("doctor_name"),
            date_time=args.get("date_time"),
            specialty=args.get("specialty"),
            location=args.get("location"),
            notes=args.get("notes")
        )
    elif name == "update_appointment":
        return update_appointment(
            db=db, user_id=user_id,
            appt_id=int(args.get("appt_id")),
            doctor_name=args.get("doctor_name"),
            specialty=args.get("specialty"),
            date_time=args.get("date_time"),
            location=args.get("location"),
            notes=args.get("notes"),
            status=args.get("status")
        )
    elif name == "list_appointments":
        return list_appointments(db=db, user_id=user_id)
        
    elif name == "save_health_entry":
        return save_health_entry(
            db=db, user_id=user_id,
            content=args.get("content"),
            entry_date=args.get("entry_date")
        )
    elif name == "retrieve_history":
        return retrieve_history(db=db, user_id=user_id)
    elif name == "generate_health_summary":
        return generate_health_summary(db=db, user_id=user_id)
        
    else:
        return {"status": "error", "message": f"MCP Tool '{name}' not found."}
