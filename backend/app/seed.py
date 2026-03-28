from datetime import datetime, timedelta

from sqlmodel import Session

from . import models


def seed_data(session: Session):
    doctors = [
        models.Doctor(name="Dr. Alice Green", specialty="General"),
        models.Doctor(name="Dr. Ben Lee", specialty="Pediatrics"),
        models.Doctor(name="Dr. Carla Diaz", specialty="Dermatology"),
    ]
    session.add_all(doctors)
    session.commit()

    now = datetime.utcnow().replace(minute=0, second=0, microsecond=0)
    slots = []
    for doctor in doctors:
        for i in range(3):
            start = now + timedelta(hours=i + 1)
            end = start + timedelta(minutes=30)
            slots.append(models.DoctorSlot(doctor_id=doctor.id, start_time=start, end_time=end))
    session.add_all(slots)
    session.commit()
