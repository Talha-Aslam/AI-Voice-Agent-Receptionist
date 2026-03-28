from sqlmodel import Session, select

from .. import models, schemas
from . import availability, patients


def book(session: Session, payload: schemas.AppointmentCreate) -> models.Appointment:
    patient = patients.upsert_patient(
        session,
        schemas.PatientCreate(name=payload.patient_name, phone=payload.patient_phone, issue=payload.reason),
    )
    slot = session.get(models.DoctorSlot, payload.slot_id)
    if not slot or slot.doctor_id != payload.doctor_id:
        raise ValueError("Slot not found for doctor")
    if slot.is_booked:
        raise ValueError("Slot already booked")

    slot.is_booked = True
    appointment = models.Appointment(
        patient_id=patient.id,
        doctor_id=payload.doctor_id,
        slot_id=payload.slot_id,
        reason=payload.reason,
        status="booked",
    )
    session.add(slot)
    session.add(appointment)
    session.commit()
    session.refresh(appointment)
    return appointment


def reschedule(session: Session, appointment_id: int, payload: schemas.AppointmentReschedule) -> models.Appointment:
    appt = session.get(models.Appointment, appointment_id)
    if not appt:
        raise ValueError("Appointment not found")
    new_slot = session.get(models.DoctorSlot, payload.slot_id)
    if not new_slot:
        raise ValueError("Slot not found")
    if new_slot.is_booked:
        raise ValueError("Slot already booked")

    # free old slot
    old_slot = session.get(models.DoctorSlot, appt.slot_id)
    if old_slot:
        old_slot.is_booked = False
        session.add(old_slot)

    new_slot.is_booked = True
    appt.slot_id = payload.slot_id
    appt.doctor_id = new_slot.doctor_id
    appt.reason = payload.reason or appt.reason
    session.add(new_slot)
    session.add(appt)
    session.commit()
    session.refresh(appt)
    return appt


def cancel(session: Session, appointment_id: int):
    appt = session.get(models.Appointment, appointment_id)
    if not appt:
        raise ValueError("Appointment not found")
    slot = session.get(models.DoctorSlot, appt.slot_id)
    if slot:
        slot.is_booked = False
        session.add(slot)
    appt.status = "cancelled"
    session.add(appt)
    session.commit()


def list_by_patient(session: Session, patient_id: int):
    return session.exec(select(models.Appointment).where(models.Appointment.patient_id == patient_id)).all()
