from sqlalchemy.orm import Session
from datetime import date, datetime
from typing import List, Optional
from app import models, schemas
from app.auth import get_password_hash

# --- User CRUD ---
def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    hashed_pw = get_password_hash(user.password)
    db_user = models.User(
        email=user.email,
        hashed_password=hashed_pw,
        full_name=user.full_name,
        role="user"
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# --- Medication CRUD ---
def get_user_medications(db: Session, user_id: int, active_only: bool = False) -> List[models.Medication]:
    query = db.query(models.Medication).filter(models.Medication.user_id == user_id)
    if active_only:
        query = query.filter(models.Medication.active == True)
    return query.all()

def create_medication(db: Session, user_id: int, med: schemas.MedicationCreate) -> models.Medication:
    db_med = models.Medication(
        user_id=user_id,
        name=med.name,
        dosage=med.dosage,
        frequency=med.frequency,
        times=med.times,
        start_date=med.start_date,
        end_date=med.end_date,
        active=True
    )
    db.add(db_med)
    db.commit()
    db.refresh(db_med)
    return db_med

def update_medication(db: Session, user_id: int, med_id: int, med_data: schemas.MedicationUpdate) -> Optional[models.Medication]:
    db_med = db.query(models.Medication).filter(models.Medication.id == med_id, models.Medication.user_id == user_id).first()
    if not db_med:
        return None
    for key, value in med_data.model_dump(exclude_unset=True).items():
        setattr(db_med, key, value)
    db.commit()
    db.refresh(db_med)
    return db_med

def delete_medication(db: Session, user_id: int, med_id: int) -> bool:
    db_med = db.query(models.Medication).filter(models.Medication.id == med_id, models.Medication.user_id == user_id).first()
    if not db_med:
        return False
    db.delete(db_med)
    db.commit()
    return True

def create_medication_log(db: Session, user_id: int, med_id: int, status: str) -> Optional[models.MedicationLog]:
    db_med = db.query(models.Medication).filter(models.Medication.id == med_id, models.Medication.user_id == user_id).first()
    if not db_med:
        return None
    db_log = models.MedicationLog(
        medication_id=med_id,
        status=status,
        taken_at=datetime.utcnow()
    )
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log

# --- Appointment CRUD ---
def get_user_appointments(db: Session, user_id: int) -> List[models.Appointment]:
    return db.query(models.Appointment).filter(models.Appointment.user_id == user_id).order_by(models.Appointment.date_time.asc()).all()

def create_appointment(db: Session, user_id: int, appt: schemas.AppointmentCreate) -> models.Appointment:
    db_appt = models.Appointment(
        user_id=user_id,
        doctor_name=appt.doctor_name,
        specialty=appt.specialty,
        date_time=appt.date_time,
        location=appt.location,
        notes=appt.notes,
        status="scheduled"
    )
    db.add(db_appt)
    db.commit()
    db.refresh(db_appt)
    return db_appt

def update_appointment(db: Session, user_id: int, appt_id: int, appt_data: schemas.AppointmentUpdate) -> Optional[models.Appointment]:
    db_appt = db.query(models.Appointment).filter(models.Appointment.id == appt_id, models.Appointment.user_id == user_id).first()
    if not db_appt:
        return None
    for key, value in appt_data.model_dump(exclude_unset=True).items():
        setattr(db_appt, key, value)
    db.commit()
    db.refresh(db_appt)
    return db_appt

def delete_appointment(db: Session, user_id: int, appt_id: int) -> bool:
    db_appt = db.query(models.Appointment).filter(models.Appointment.id == appt_id, models.Appointment.user_id == user_id).first()
    if not db_appt:
        return False
    db.delete(db_appt)
    db.commit()
    return True

# --- Journal CRUD ---
def get_user_journal_entries(db: Session, user_id: int) -> List[models.JournalEntry]:
    return db.query(models.JournalEntry).filter(models.JournalEntry.user_id == user_id).order_by(models.JournalEntry.entry_date.desc()).all()

def create_journal_entry(db: Session, user_id: int, entry: schemas.JournalEntryCreate) -> models.JournalEntry:
    # Heuristic sentiment and severity analyzer (in place of model fallback)
    text = entry.content.lower()
    sentiment = "neutral"
    severity_score = 0.0
    tags_list = []

    # Simple sentiment patterns
    if any(word in text for word in ["pain", "hurt", "bad", "sick", "ache", "cough", "fever"]):
        sentiment = "negative"
    elif any(word in text for word in ["good", "better", "great", "well", "fine", "improved"]):
        sentiment = "positive"
    elif any(word in text for word in ["anxious", "scared", "fear", "worry", "stress", "tense"]):
        sentiment = "anxious"

    # Severity scoring (0.0 to 1.0)
    if "chest pain" in text or "difficulty breathing" in text or "stroke" in text or "bleeding" in text:
        severity_score = 0.9
        tags_list.append("Emergency")
    elif any(word in text for word in ["severe", "high", "acute"]):
        severity_score = 0.6
        tags_list.append("Urgent")
    elif any(word in text for word in ["fever", "cough", "headache", "cold"]):
        severity_score = 0.3
        tags_list.append("Mild")
    else:
        severity_score = 0.1
        tags_list.append("Routine")

    # Dynamic tag detection
    if "sleep" in text: tags_list.append("Sleep")
    if "water" in text or "hydration" in text: tags_list.append("Hydration")
    if "med" in text or "pill" in text: tags_list.append("Medication")

    db_entry = models.JournalEntry(
        user_id=user_id,
        entry_date=entry.entry_date or date.today(),
        content=entry.content,
        sentiment=sentiment,
        severity_score=severity_score,
        tags=",".join(tags_list)
    )
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    return db_entry

# --- Wellness CRUD ---
def get_user_wellness_logs(db: Session, user_id: int) -> List[models.WellnessLog]:
    return db.query(models.WellnessLog).filter(models.WellnessLog.user_id == user_id).order_by(models.WellnessLog.log_date.desc()).all()

def create_or_update_wellness_log(db: Session, user_id: int, log: schemas.WellnessLogCreate) -> models.WellnessLog:
    log_date = log.log_date or date.today()
    db_log = db.query(models.WellnessLog).filter(
        models.WellnessLog.user_id == user_id, 
        models.WellnessLog.log_date == log_date
    ).first()

    if db_log:
        db_log.sleep_hours = log.sleep_hours
        db_log.water_intake_ml = log.water_intake_ml
        db_log.exercise_minutes = log.exercise_minutes
        db_log.steps = log.steps
    else:
        db_log = models.WellnessLog(
            user_id=user_id,
            log_date=log_date,
            sleep_hours=log.sleep_hours,
            water_intake_ml=log.water_intake_ml,
            exercise_minutes=log.exercise_minutes,
            steps=log.steps
        )
        db.add(db_log)
    
    db.commit()
    db.refresh(db_log)
    return db_log
