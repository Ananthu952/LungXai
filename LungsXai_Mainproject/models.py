from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean
from database import Base


# =========================
# DOCTOR TABLE
# =========================
class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    phone = Column(String)
    password = Column(String, nullable=False)
    must_change_password = Column(Boolean, default=True)
    reports = relationship("Report", back_populates="doctor")


# =========================
# PATIENT TABLE
# =========================
class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String, nullable=False)

    phone = Column(String, unique=True, index=True, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    reports = relationship("Report", back_populates="patient")


# =========================
class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)

    predicted_class = Column(String, nullable=False)
    confidence = Column(Float, nullable=False)

    clinical_text = Column(String)

    # NEW FIELDS
    original_image = Column(String)
    heatmap_image = Column(String)

    doctor_id = Column(Integer, ForeignKey("doctors.id"))
    patient_id = Column(Integer, ForeignKey("patients.id"))

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    doctor = relationship("Doctor", back_populates="reports")
    patient = relationship("Patient", back_populates="reports")


class Feedback(Base):

    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True)

    doctor_id = Column(Integer, ForeignKey("doctors.id"))

    message = Column(String)

    status = Column(String, default="new")

    created_at = Column(DateTime, server_default=func.now())

    doctor = relationship("Doctor")