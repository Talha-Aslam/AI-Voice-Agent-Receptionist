import os
from datetime import datetime
from typing import Optional
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlmodel import Session, SQLModel, create_engine, select

from . import models, schemas
from .services import appointments, availability, conversation, patients
from .stt.whisper import transcribe_audio

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./voice_receptionist.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

app = FastAPI(title="Clinic Voice Receptionist", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_session():
    with Session(engine) as session:
        yield session


@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)


@app.get("/health")
def health():
    return {"status": "ok", "time": datetime.utcnow().isoformat()}


# Patients
@app.post("/patients", response_model=schemas.PatientRead)
def upsert_patient(payload: schemas.PatientCreate, session: Session = Depends(get_session)):
    return patients.upsert_patient(session, payload)


@app.get("/patients/by-phone", response_model=Optional[schemas.PatientRead])
def get_patient_by_phone(phone: str, session: Session = Depends(get_session)):
    return patients.get_by_phone(session, phone)


# Doctors and availability
@app.get("/doctors", response_model=list[schemas.DoctorRead])
def list_doctors(session: Session = Depends(get_session)):
    return availability.list_doctors(session)


@app.get("/doctors/{doctor_id}/slots", response_model=list[schemas.DoctorSlotRead])
def list_slots(doctor_id: int, session: Session = Depends(get_session)):
    return availability.list_slots(session, doctor_id)


# Appointments
@app.post("/appointments", response_model=schemas.AppointmentRead)
def book_appointment(payload: schemas.AppointmentCreate, session: Session = Depends(get_session)):
    return appointments.book(session, payload)


@app.put("/appointments/{appointment_id}", response_model=schemas.AppointmentRead)
def reschedule_appointment(appointment_id: int, payload: schemas.AppointmentReschedule, session: Session = Depends(get_session)):
    return appointments.reschedule(session, appointment_id, payload)


@app.delete("/appointments/{appointment_id}")
def cancel_appointment(appointment_id: int, session: Session = Depends(get_session)):
    appointments.cancel(session, appointment_id)
    return {"status": "cancelled", "appointment_id": appointment_id}


@app.get("/appointments/by-patient/{patient_id}", response_model=list[schemas.AppointmentRead])
def list_patient_appointments(patient_id: int, session: Session = Depends(get_session)):
    return appointments.list_by_patient(session, patient_id)


# Conversation endpoint
@app.post("/conversation", response_model=schemas.ConversationResponse)
def converse(payload: schemas.ConversationRequest, session: Session = Depends(get_session)):
    reply_text, intent, patient = conversation.handle_text(session, payload)
    audio_stream = conversation.stream_tts(reply_text)
    # Wrap streaming audio response while also returning metadata
    return schemas.ConversationResponse(
        reply=reply_text,
        intent=intent,
        patient=patient,
        audio_url=None,
        streamed=True,
    )


@app.get("/conversation/stream")
def conversation_stream(text: str):
    audio_iter = conversation.stream_tts(text)
    return StreamingResponse(audio_iter, media_type="audio/mpeg")


# Optional: Whisper STT (upload wav/m4a/mp3)
@app.post("/stt")
def stt(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    text = transcribe_audio(file)
    return {"text": text}


# Seed helper for quick start
@app.post("/seed")
def seed(session: Session = Depends(get_session)):
    if session.exec(select(models.Doctor)).first():
        return {"status": "already seeded"}
    from .seed import seed_data

    seed_data(session)
    return {"status": "seeded"}
