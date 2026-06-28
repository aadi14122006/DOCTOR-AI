from sqlalchemy.orm import Session
from datetime import date
from typing import Dict, Any, Optional
from app import crud, schemas

def store_medication(db: Session, user_id: int, name: str, dosage: str, frequency: str, times: str, start_date: str, end_date: Optional[str] = None) -> Dict[str, Any]:
    """
    Store a new medication in the user's active list.
    """
    try:
        start_d = date.fromisoformat(start_date)
        end_d = date.fromisoformat(end_date) if end_date else None
        
        med_in = schemas.MedicationCreate(
            name=name,
            dosage=dosage,
            frequency=frequency,
            times=times,
            start_date=start_d,
            end_date=end_d
        )
        med = crud.create_medication(db=db, user_id=user_id, med=med_in)
        return {
            "status": "success",
            "message": f"Successfully stored medication: {name}",
            "medication": {
                "id": med.id,
                "name": med.name,
                "dosage": med.dosage,
                "frequency": med.frequency,
                "times": med.times,
                "start_date": str(med.start_date),
                "end_date": str(med.end_date) if med.end_date else None,
                "active": med.active
            }
        }
    except Exception as e:
        return {"status": "error", "message": f"Failed to store medication: {str(e)}"}

def update_medication(db: Session, user_id: int, med_id: int, name: Optional[str] = None, dosage: Optional[str] = None, frequency: Optional[str] = None, times: Optional[str] = None, active: Optional[bool] = None) -> Dict[str, Any]:
    """
    Update details of an existing medication.
    """
    try:
        med_update = schemas.MedicationUpdate(
            name=name,
            dosage=dosage,
            frequency=frequency,
            times=times,
            active=active
        )
        updated = crud.update_medication(db=db, user_id=user_id, med_id=med_id, med_data=med_update)
        if not updated:
            return {"status": "error", "message": "Medication not found or not owned by user"}
        return {
            "status": "success",
            "message": f"Successfully updated medication ID: {med_id}",
            "medication": {
                "id": updated.id,
                "name": updated.name,
                "dosage": updated.dosage,
                "frequency": updated.frequency,
                "times": updated.times,
                "active": updated.active
            }
        }
    except Exception as e:
        return {"status": "error", "message": f"Failed to update medication: {str(e)}"}

def delete_medication(db: Session, user_id: int, med_id: int) -> Dict[str, Any]:
    """
    Delete a medication record.
    """
    try:
        success = crud.delete_medication(db=db, user_id=user_id, med_id=med_id)
        if not success:
            return {"status": "error", "message": "Medication not found or not owned by user"}
        return {"status": "success", "message": f"Successfully deleted medication ID: {med_id}"}
    except Exception as e:
        return {"status": "error", "message": f"Failed to delete medication: {str(e)}"}

def get_medication_schedule(db: Session, user_id: int) -> Dict[str, Any]:
    """
    Retrieve all medications for a user to compile their daily schedule.
    """
    try:
        meds = crud.get_user_medications(db=db, user_id=user_id, active_only=True)
        results = []
        for m in meds:
            results.append({
                "id": m.id,
                "name": m.name,
                "dosage": m.dosage,
                "frequency": m.frequency,
                "times": m.times,
                "start_date": str(m.start_date),
                "end_date": str(m.end_date) if m.end_date else None
            })
        return {
            "status": "success",
            "medications": results
        }
    except Exception as e:
        return {"status": "error", "message": f"Failed to retrieve schedule: {str(e)}"}
