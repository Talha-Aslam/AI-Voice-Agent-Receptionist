from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel, UniqueConstraint, Relationship


class Patient(SQLModel, table=True):
    __tablename__ = "patients"
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    phone: str = Field(index=True)
    issue: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    appointments: list["Appointment"] = Relationship(back_populates="patient")


class Doctor(SQLModel, table=True):
    __tablename__ = "doctors"
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    specialty: Optional[str] = None

    slots: list["DoctorSlot"] = Relationship(back_populates="doctor")


class DoctorSlot(SQLModel, table=True):
    __tablename__ = "doctor_slots"
    __table_args__ = (UniqueConstraint("doctor_id", "start_time"),)

    id: Optional[int] = Field(default=None, primary_key=True)
    doctor_id: int = Field(foreign_key="doctors.id")
    start_time: datetime
    end_time: datetime
    is_booked: bool = Field(default=False)

    doctor: Optional[Doctor] = Relationship(back_populates="slots")
    appointment: Optional["Appointment"] = Relationship(back_populates="slot")


class Appointment(SQLModel, table=True):
    __tablename__ = "appointments"
    id: Optional[int] = Field(default=None, primary_key=True)
    patient_id: int = Field(foreign_key="patients.id")
    doctor_id: int = Field(foreign_key="doctors.id")
    slot_id: int = Field(foreign_key="doctor_slots.id")
    reason: Optional[str] = None
    status: str = Field(default="booked")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    patient: Optional[Patient] = Relationship(back_populates="appointments")
    doctor: Optional[Doctor] = Relationship()
    slot: Optional[DoctorSlot] = Relationship(back_populates="appointment")
