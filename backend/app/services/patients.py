from sqlmodel import Session, select

from .. import models, schemas


def upsert_patient(session: Session, payload: schemas.PatientCreate) -> models.Patient:
    existing = session.exec(select(models.Patient).where(models.Patient.phone == payload.phone)).first()
    if existing:
        existing.name = payload.name
        existing.issue = payload.issue
        session.add(existing)
        session.commit()
        session.refresh(existing)
        return existing
    patient = models.Patient(name=payload.name, phone=payload.phone, issue=payload.issue)
    session.add(patient)
    session.commit()
    session.refresh(patient)
    return patient


def get_by_phone(session: Session, phone: str):
    return session.exec(select(models.Patient).where(models.Patient.phone == phone)).first()
