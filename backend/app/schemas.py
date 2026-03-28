from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class PatientCreate(BaseModel):
    name: str
    phone: str
    issue: Optional[str] = None


class PatientRead(PatientCreate):
    id: int
    created_at: datetime


class DoctorRead(BaseModel):
    id: int
    name: str
    specialty: Optional[str] = None


class DoctorSlotRead(BaseModel):
    id: int
    doctor_id: int
    start_time: datetime
    end_time: datetime
    is_booked: bool


class AppointmentCreate(BaseModel):
    patient_phone: str
    patient_name: str
    doctor_id: int
    slot_id: int
    reason: Optional[str] = None


class AppointmentReschedule(BaseModel):
    slot_id: int
    reason: Optional[str] = None


class AppointmentRead(BaseModel):
    id: int
    patient_id: int
    doctor_id: int
    slot_id: int
    reason: Optional[str]
    status: str
    created_at: datetime


class ConversationRequest(BaseModel):
    text: str
    session_id: Optional[str] = None
    patient_phone: Optional[str] = None


class ConversationResponse(BaseModel):
    reply: str
    intent: str
    patient: Optional[PatientRead] = None
    audio_url: Optional[str] = None
    streamed: bool = False
