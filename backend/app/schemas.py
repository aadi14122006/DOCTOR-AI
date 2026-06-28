from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any
from datetime import datetime, date

# --- Token & Auth Schemas ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
    user_id: Optional[int] = None
    role: Optional[str] = None

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    full_name: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str] = None
    role: str
    created_at: datetime

    class Config:
        from_attributes = True

# --- Medication Schemas ---
class MedicationCreate(BaseModel):
    name: str
    dosage: str
    frequency: str
    times: str  # comma-separated e.g. "08:00,20:00"
    start_date: date
    end_date: Optional[date] = None

class MedicationUpdate(BaseModel):
    name: Optional[str] = None
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    times: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    active: Optional[bool] = None

class MedicationLogCreate(BaseModel):
    status: str  # "taken", "skipped", "missed"

class MedicationLogOut(BaseModel):
    id: int
    medication_id: int
    taken_at: datetime
    status: str

    class Config:
        from_attributes = True

class MedicationOut(BaseModel):
    id: int
    user_id: int
    name: str
    dosage: str
    frequency: str
    times: str
    start_date: date
    end_date: Optional[date] = None
    active: bool
    created_at: datetime
    logs: List[MedicationLogOut] = []

    class Config:
        from_attributes = True

# --- Appointment Schemas ---
class AppointmentCreate(BaseModel):
    doctor_name: str
    specialty: Optional[str] = None
    date_time: datetime
    location: Optional[str] = None
    notes: Optional[str] = None

class AppointmentUpdate(BaseModel):
    doctor_name: Optional[str] = None
    specialty: Optional[str] = None
    date_time: Optional[datetime] = None
    location: Optional[str] = None
    notes: Optional[str] = None
    status: Optional[str] = None

class AppointmentOut(BaseModel):
    id: int
    user_id: int
    doctor_name: str
    specialty: Optional[str] = None
    date_time: datetime
    location: Optional[str] = None
    notes: Optional[str] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

# --- Journal Schemas ---
class JournalEntryCreate(BaseModel):
    content: str
    entry_date: Optional[date] = None

class JournalEntryOut(BaseModel):
    id: int
    user_id: int
    entry_date: date
    content: str
    sentiment: Optional[str] = None
    severity_score: float
    tags: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# --- Wellness Schemas ---
class WellnessLogCreate(BaseModel):
    log_date: Optional[date] = None
    sleep_hours: float = 0.0
    water_intake_ml: int = 0
    exercise_minutes: int = 0
    steps: int = 0

class WellnessLogOut(BaseModel):
    id: int
    user_id: int
    log_date: date
    sleep_hours: float
    water_intake_ml: int
    exercise_minutes: int
    steps: int
    created_at: datetime

    class Config:
        from_attributes = True

# --- Multi-Agent Chat Schemas ---
class AgentLogStep(BaseModel):
    agent: str
    action: str  # e.g., "planning", "tool_call", "reasoning", "response"
    message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    steps: List[AgentLogStep]
