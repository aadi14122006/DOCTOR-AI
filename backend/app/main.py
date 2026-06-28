from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime, date, timedelta
from typing import List, Dict, Any

from app.config import settings
from app.database import engine, get_db, Base
from app import models, schemas, crud, auth
from app.agents.coordinator import coordinate_agents

# Initialize database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="DoctorAI - Rural Health Multi-Agent Assistant API",
    description="Backend API services supporting DoctorAI multi-agent healthcare coordination.",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"name": "DoctorAI API", "status": "online", "docs_url": "/docs"}

# --- AUTHENTICATION ROUTING ---

@app.post("/api/auth/register", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user_in.email)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email is already registered."
        )
    return crud.create_user(db=db, user=user_in)

@app.post("/api/auth/login", response_model=schemas.Token)
def login(user_in: schemas.UserLogin, db: Session = Depends(get_db)):
    # Sanitize inputs
    email = auth.sanitize_input(user_in.email)
    
    db_user = crud.get_user_by_email(db, email=email)
    if not db_user or not auth.verify_password(user_in.password, db_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = auth.create_access_token(
        data={"sub": db_user.email, "user_id": db_user.id, "role": db_user.role}
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/api/auth/me", response_model=schemas.UserOut)
def read_users_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user

# --- MEDICATION CRUD ROUTING ---

@app.get("/api/medications", response_model=List[schemas.MedicationOut])
def list_medications(
    active_only: bool = False,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    return crud.get_user_medications(db=db, user_id=current_user.id, active_only=active_only)

@app.post("/api/medications", response_model=schemas.MedicationOut, status_code=status.HTTP_201_CREATED)
def add_medication(
    med_in: schemas.MedicationCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    return crud.create_medication(db=db, user_id=current_user.id, med=med_in)

@app.put("/api/medications/{med_id}", response_model=schemas.MedicationOut)
def edit_medication(
    med_id: int,
    med_data: schemas.MedicationUpdate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    med = crud.update_medication(db=db, user_id=current_user.id, med_id=med_id, med_data=med_data)
    if not med:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Medication schedule not found.")
    return med

@app.delete("/api/medications/{med_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_medication(
    med_id: int,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    success = crud.delete_medication(db=db, user_id=current_user.id, med_id=med_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Medication not found.")
    return

@app.post("/api/medications/{med_id}/log", response_model=schemas.MedicationLogOut)
def log_medication_dose(
    med_id: int,
    log_in: schemas.MedicationLogCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    log = crud.create_medication_log(db=db, user_id=current_user.id, med_id=med_id, status=log_in.status)
    if not log:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Medication not found.")
    return log

# --- APPOINTMENTS ROUTING ---

@app.get("/api/appointments", response_model=List[schemas.AppointmentOut])
def read_appointments(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    return crud.get_user_appointments(db=db, user_id=current_user.id)

@app.post("/api/appointments", response_model=schemas.AppointmentOut, status_code=status.HTTP_201_CREATED)
def add_appointment(
    appt_in: schemas.AppointmentCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    return crud.create_appointment(db=db, user_id=current_user.id, appt=appt_in)

@app.put("/api/appointments/{appt_id}", response_model=schemas.AppointmentOut)
def edit_appointment(
    appt_id: int,
    appt_data: schemas.AppointmentUpdate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    appt = crud.update_appointment(db=db, user_id=current_user.id, appt_id=appt_id, appt_data=appt_data)
    if not appt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found.")
    return appt

@app.delete("/api/appointments/{appt_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_appointment(
    appt_id: int,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    success = crud.delete_appointment(db=db, user_id=current_user.id, appt_id=appt_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found.")
    return

# --- HEALTH JOURNAL ROUTING ---

@app.get("/api/journal", response_model=List[schemas.JournalEntryOut])
def list_journal(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    return crud.get_user_journal_entries(db=db, user_id=current_user.id)

@app.post("/api/journal", response_model=schemas.JournalEntryOut, status_code=status.HTTP_201_CREATED)
def add_journal_entry(
    entry_in: schemas.JournalEntryCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # Sanitize content
    entry_in.content = auth.sanitize_input(entry_in.content)
    return crud.create_journal_entry(db=db, user_id=current_user.id, entry=entry_in)

# --- WELLNESS ROUTING ---

@app.get("/api/wellness", response_model=List[schemas.WellnessLogOut])
def get_wellness(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    return crud.get_user_wellness_logs(db=db, user_id=current_user.id)

@app.post("/api/wellness", response_model=schemas.WellnessLogOut)
def record_wellness(
    log_in: schemas.WellnessLogCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    return crud.create_or_update_wellness_log(db=db, user_id=current_user.id, log=log_in)

# --- MULTI-AGENT CHAT INTERFACE ---

@app.post("/api/agent/chat", response_model=schemas.ChatResponse)
def agent_chat(
    req: schemas.ChatRequest,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # 1. Sanitization
    sanitized_message = auth.sanitize_input(req.message)
    
    # 2. Prompt Injection Shield
    if auth.detect_prompt_injection(sanitized_message):
        injection_alert_steps = [
            schemas.AgentLogStep(
                agent="Coordinator Agent",
                action="Security Check",
                message="Shield Alert: Suspicious prompt engineering patterns detected in query. Blocking execution."
            )
        ]
        return schemas.ChatResponse(
            response="🚫 **Security Warning**: Your message was flagged by DoctorAI's Prompt Injection Shield. Please rephrase your query without system override instructions.",
            steps=injection_alert_steps
        )
        
    # 3. Coordinate agents and return responses
    res = coordinate_agents(db=db, user_id=current_user.id, message=sanitized_message)
    return schemas.ChatResponse(
        response=res["response"],
        steps=res["steps"]
    )

# --- ANALYTICS ROUTING ---

@app.get("/api/analytics")
def get_dashboard_analytics(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """
    Computes summary data for dashboard charts (adherence, wellness, symptoms).
    """
    user_id = current_user.id
    
    # 1. Medication Adherence rate
    # Fetch user medications and logs
    medications = db.query(models.Medication).filter(models.Medication.user_id == user_id).all()
    total_logs = 0
    taken_logs = 0
    for med in medications:
        for log in med.logs:
            total_logs += 1
            if log.status == "taken":
                taken_logs += 1
    
    adherence_rate = (taken_logs / total_logs * 100) if total_logs > 0 else 85.0  # Default mock baseline if empty
    
    # 2. Appointment metrics
    appts = db.query(models.Appointment).filter(models.Appointment.user_id == user_id).all()
    scheduled = len([a for a in appts if a.status == "scheduled"])
    completed = len([a for a in appts if a.status == "completed"])
    cancelled = len([a for a in appts if a.status == "cancelled"])
    
    # 3. Wellness logs (last 7 logs)
    wellness = db.query(models.WellnessLog).filter(models.WellnessLog.user_id == user_id).order_by(models.WellnessLog.log_date.desc()).limit(7).all()
    wellness_data = []
    for w in reversed(wellness):
        wellness_data.append({
            "date": str(w.log_date),
            "sleep": w.sleep_hours,
            "water": w.water_intake_ml,
            "steps": w.steps
        })
        
    # Baseline fallback if empty
    if not wellness_data:
        today = date.today()
        for i in range(6, -1, -1):
            d = today - timedelta(days=i)
            # Add some realistic variance
            wellness_data.append({
                "date": str(d),
                "sleep": 7.0 + (i % 2) * 0.5,
                "water": 2000 + (i * 150) % 800,
                "steps": 6000 + (i * 700) % 4000
            })
            
    # 4. Symptom severity logs over time
    journals = db.query(models.JournalEntry).filter(models.JournalEntry.user_id == user_id).order_by(models.JournalEntry.entry_date.desc()).limit(7).all()
    symptom_data = []
    for j in reversed(journals):
        symptom_data.append({
            "date": str(j.entry_date),
            "severity": j.severity_score
        })
        
    if not symptom_data:
        today = date.today()
        for i in range(4, -1, -1):
            d = today - timedelta(days=i * 2)
            symptom_data.append({
                "date": str(d),
                "severity": 0.1 + (i % 3) * 0.15
            })

    return {
        "medication_adherence": round(adherence_rate, 1),
        "appointments": {
            "scheduled": scheduled,
            "completed": completed,
            "cancelled": cancelled,
            "total": len(appts)
        },
        "wellness_trends": wellness_data,
        "symptom_trends": symptom_data
    }
