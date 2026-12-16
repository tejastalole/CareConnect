from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token
from app.models.user import User, UserRole
from app.models.appointment import Appointment, AppointmentStatus
from app.models.medical_record import MedicalRecord
from app.schemas.user import UserCreate, UserOut, UserLogin
from app.schemas.appointment import AppointmentCreate, AppointmentOut, AppointmentStatusUpdate
from app.schemas.medical_record import MedicalRecordCreate, MedicalRecordOut
from app.api.deps import get_current_user, require_roles

api_router = APIRouter()
db_dep = Depends(get_db)

@api_router.post("/auth/register", response_model=UserOut, status_code=201, tags=["Authentication"])
def register(data: UserCreate, db: Session = db_dep):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(409, "Email already registered")
    # Public registration deliberately permits patient accounts only.
    user = User(full_name=data.full_name, email=data.email, phone=data.phone,
                password_hash=hash_password(data.password), role=UserRole.patient)
    db.add(user); db.commit(); db.refresh(user)
    return user

@api_router.post("/auth/login", tags=["Authentication"])
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = db_dep):
    user = db.query(User).filter(User.email == form.username).first()
    if not user or not verify_password(form.password, user.password_hash) or not user.is_active:
        raise HTTPException(401, "Incorrect email or password")
    return {"access_token": create_access_token(str(user.id), user.role.value), "token_type": "bearer"}

@api_router.get("/users/me", response_model=UserOut, tags=["Users"])
def me(current: User = Depends(get_current_user)):
    return current

@api_router.get("/doctors", response_model=list[UserOut], tags=["Users"])
def list_doctors(search: str | None = None, db: Session = db_dep):
    query = db.query(User).filter(User.role == UserRole.doctor, User.is_active.is_(True))
    if search:
        query = query.filter(or_(User.full_name.ilike(f"%{search}%"), User.specialization.ilike(f"%{search}%")))
    return query.order_by(User.full_name).all()

@api_router.post("/appointments", response_model=AppointmentOut, status_code=201, tags=["Appointments"])
def book_appointment(data: AppointmentCreate, db: Session = db_dep,
                     current: User = Depends(require_roles(UserRole.patient))):
    doctor = db.query(User).filter(User.id == data.doctor_id, User.role == UserRole.doctor, User.is_active.is_(True)).first()
    if not doctor:
        raise HTTPException(404, "Doctor not found")
    if data.scheduled_at <= datetime.now():
        raise HTTPException(400, "Appointment must be in the future")
    conflict = db.query(Appointment).filter(
        Appointment.doctor_id == doctor.id,
        Appointment.scheduled_at == data.scheduled_at,
        Appointment.status.in_([AppointmentStatus.booked, AppointmentStatus.confirmed])
    ).first()
    if conflict:
        raise HTTPException(409, "Doctor already has an appointment at this time")
    item = Appointment(patient_id=current.id, doctor_id=doctor.id, scheduled_at=data.scheduled_at, reason=data.reason)
    db.add(item); db.commit(); db.refresh(item)
    return item

@api_router.get("/appointments", response_model=list[AppointmentOut], tags=["Appointments"])
def list_appointments(db: Session = db_dep, current: User = Depends(get_current_user),
                      status_filter: AppointmentStatus | None = Query(default=None)):
    query = db.query(Appointment)
    if current.role == UserRole.patient:
        query = query.filter(Appointment.patient_id == current.id)
    elif current.role == UserRole.doctor:
        query = query.filter(Appointment.doctor_id == current.id)
    if status_filter:
        query = query.filter(Appointment.status == status_filter)
    return query.order_by(Appointment.scheduled_at.desc()).all()

@api_router.patch("/appointments/{appointment_id}", response_model=AppointmentOut, tags=["Appointments"])
def update_appointment(appointment_id: int, data: AppointmentStatusUpdate, db: Session = db_dep,
                       current: User = Depends(get_current_user)):
    item = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not item:
        raise HTTPException(404, "Appointment not found")
    allowed = current.role == UserRole.admin or (current.role == UserRole.doctor and item.doctor_id == current.id) or (current.role == UserRole.patient and item.patient_id == current.id and data.status == AppointmentStatus.cancelled)
    if not allowed:
        raise HTTPException(403, "You cannot update this appointment")
    if current.role == UserRole.patient and data.status != AppointmentStatus.cancelled:
        raise HTTPException(403, "Patients may only cancel appointments")
    item.status = data.status
    if data.notes is not None and current.role in (UserRole.doctor, UserRole.admin):
        item.notes = data.notes
    db.commit(); db.refresh(item)
    return item

@api_router.post("/medical-records", response_model=MedicalRecordOut, status_code=201, tags=["Medical Records"])
def create_medical_record(data: MedicalRecordCreate, db: Session = db_dep,
                          current: User = Depends(require_roles(UserRole.doctor, UserRole.admin))):
    patient = db.query(User).filter(User.id == data.patient_id, User.role == UserRole.patient).first()
    if not patient:
        raise HTTPException(404, "Patient not found")
    if current.role == UserRole.doctor:
        # A doctor must have an established appointment relationship with this patient.
        care_query = db.query(Appointment).filter(
            Appointment.patient_id == patient.id,
            Appointment.doctor_id == current.id
        )
        if data.appointment_id:
            care_query = care_query.filter(Appointment.id == data.appointment_id)
        if not care_query.first():
            raise HTTPException(403, "No matching care relationship found")
    elif data.appointment_id:
        appt = db.query(Appointment).filter(
            Appointment.id == data.appointment_id,
            Appointment.patient_id == patient.id
        ).first()
        if not appt:
            raise HTTPException(400, "Appointment does not belong to this patient")
    record = MedicalRecord(patient_id=patient.id, doctor_id=current.id, appointment_id=data.appointment_id,
                           diagnosis=data.diagnosis, prescription=data.prescription, clinical_notes=data.clinical_notes)
    db.add(record); db.commit(); db.refresh(record)
    return record

@api_router.get("/medical-records/me", response_model=list[MedicalRecordOut], tags=["Medical Records"])
def my_records(db: Session = db_dep, current: User = Depends(require_roles(UserRole.patient))):
    return db.query(MedicalRecord).filter(MedicalRecord.patient_id == current.id).order_by(MedicalRecord.created_at.desc()).all()

@api_router.get("/patients/{patient_id}/medical-records", response_model=list[MedicalRecordOut], tags=["Medical Records"])
def patient_records(patient_id: int, db: Session = db_dep,
                    current: User = Depends(require_roles(UserRole.doctor, UserRole.admin))):
    if current.role == UserRole.doctor:
        # Doctors can access records only for patients they have an appointment with.
        has_appointment = db.query(Appointment).filter(Appointment.patient_id == patient_id, Appointment.doctor_id == current.id).first()
        if not has_appointment:
            raise HTTPException(403, "No care relationship found")
    return db.query(MedicalRecord).filter(MedicalRecord.patient_id == patient_id).order_by(MedicalRecord.created_at.desc()).all()
