from sqlalchemy.orm import Session
from datetime import datetime
from typing import Dict, Any, Optional
from app import crud, schemas

def create_appointment(db: Session, user_id: int, doctor_name: str, date_time: str, specialty: Optional[str] = None, location: Optional[str] = None, notes: Optional[str] = None) -> Dict[str, Any]:
    """
    Create a new doctor appointment.
    """
    try:
        # Accept ISO format string like "2026-06-25T14:30:00"
        dt = datetime.fromisoformat(date_time)
        appt_in = schemas.AppointmentCreate(
            doctor_name=doctor_name,
            specialty=specialty,
            date_time=dt,
            location=location,
            notes=notes
        )
        appt = crud.create_appointment(db=db, user_id=user_id, appt=appt_in)
        return {
            "status": "success",
            "message": f"Successfully scheduled appointment with Dr. {doctor_name}",
            "appointment": {
                "id": appt.id,
                "doctor_name": appt.doctor_name,
                "specialty": appt.specialty,
                "date_time": appt.date_time.isoformat(),
                "location": appt.location,
                "status": appt.status
            }
        }
    except Exception as e:
        return {"status": "error", "message": f"Failed to create appointment: {str(e)}"}

def update_appointment(db: Session, user_id: int, appt_id: int, doctor_name: Optional[str] = None, specialty: Optional[str] = None, date_time: Optional[str] = None, location: Optional[str] = None, notes: Optional[str] = None, status: Optional[str] = None) -> Dict[str, Any]:
    """
    Update appointment details or change status (scheduled, completed, cancelled).
    """
    try:
        dt = datetime.fromisoformat(date_time) if date_time else None
        appt_update = schemas.AppointmentUpdate(
            doctor_name=doctor_name,
            specialty=specialty,
            date_time=dt,
            location=location,
            notes=notes,
            status=status
        )
        updated = crud.update_appointment(db=db, user_id=user_id, appt_id=appt_id, appt_data=appt_update)
        if not updated:
            return {"status": "error", "message": "Appointment not found or not owned by user"}
        return {
            "status": "success",
            "message": f"Successfully updated appointment ID: {appt_id}",
            "appointment": {
                "id": updated.id,
                "doctor_name": updated.doctor_name,
                "date_time": updated.date_time.isoformat(),
                "status": updated.status
            }
        }
    except Exception as e:
        return {"status": "error", "message": f"Failed to update appointment: {str(e)}"}

def list_appointments(db: Session, user_id: int) -> Dict[str, Any]:
    """
    List all appointments for the user.
    """
    try:
        appts = crud.get_user_appointments(db=db, user_id=user_id)
        results = []
        for a in appts:
            results.append({
                "id": a.id,
                "doctor_name": a.doctor_name,
                "specialty": a.specialty,
                "date_time": a.date_time.isoformat(),
                "location": a.location,
                "notes": a.notes,
                "status": a.status
            })
        return {
            "status": "success",
            "appointments": results
        }
    except Exception as e:
        return {"status": "error", "message": f"Failed to list appointments: {str(e)}"}
