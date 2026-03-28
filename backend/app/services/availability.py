from typing import List

from sqlmodel import Session, select

from .. import models


def list_doctors(session: Session) -> List[models.Doctor]:
    return session.exec(select(models.Doctor)).all()


def list_slots(session: Session, doctor_id: int) -> List[models.DoctorSlot]:
    return session.exec(select(models.DoctorSlot).where(models.DoctorSlot.doctor_id == doctor_id)).all()


def mark_slot_booked(session: Session, slot_id: int):
    slot = session.get(models.DoctorSlot, slot_id)
    if not slot:
        return None
    if slot.is_booked:
        return None
    slot.is_booked = True
    session.add(slot)
    session.commit()
    session.refresh(slot)
    return slot
