from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models import Appointment, Patient, Tutor, User
from app.schemas import AppointmentCreate, AppointmentUpdate, AppointmentResponse
from app.auth import get_current_active_user, User

router = APIRouter(prefix="/appointments", tags=["appointments"])

@router.get("/", response_model=List[AppointmentResponse])
def get_appointments(
    skip: int = Query(0, ge=0, description="Número de registros para pular"),
    limit: int = Query(100, ge=1, le=100, description="Número máximo de registros"),
    date: Optional[str] = Query(None, description="Filtrar por data (YYYY-MM-DD)"),
    status_filter: Optional[str] = Query(None, description="Filtrar por status"),
    veterinarian_id: Optional[int] = Query(None, description="Filtrar por veterinário"),
    patient_id: Optional[int] = Query(None, description="Filtrar por paciente"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Lista todos os agendamentos com paginação e filtros opcionais
    """
    query = db.query(Appointment)
    
    # Filtro por data
    if date:
        query = query.filter(Appointment.date == date)
    
    # Filtro por status
    if status_filter:
        query = query.filter(Appointment.status == status_filter)
    
    # Filtro por veterinário
    if veterinarian_id:
        query = query.filter(Appointment.veterinarian_id == veterinarian_id)
    
    # Filtro por paciente
    if patient_id:
        query = query.filter(Appointment.patient_id == patient_id)
    
    appointments = query.order_by(Appointment.date, Appointment.time).offset(skip).limit(limit).all()
    return appointments

@router.get("/{appointment_id}", response_model=AppointmentResponse)
def get_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Busca um agendamento específico por ID
    """
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    return appointment

@router.post("/", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
def create_appointment(
    appointment: AppointmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Cria um novo agendamento
    """
    # Verificar se o paciente existe
    patient = db.query(Patient).filter(Patient.id == appointment.patient_id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    # Verificar se o veterinário existe
    veterinarian = db.query(User).filter(User.id == appointment.veterinarian_id).first()
    if not veterinarian:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Veterinarian not found"
        )
    
    # Verificar se o veterinário tem role adequada
    if veterinarian.role not in ["admin", "veterinarian"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is not a veterinarian"
        )
    
    # Validar formato de data
    try:
        datetime.strptime(appointment.date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid date format. Use YYYY-MM-DD"
        )
    
    # Validar formato de hora
    try:
        datetime.strptime(appointment.time, "%H:%M")
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid time format. Use HH:MM"
        )
    
    # Verificar conflitos de horário (mesmo veterinário, mesma data e hora)
    existing_appointment = db.query(Appointment).filter(
        Appointment.veterinarian_id == appointment.veterinarian_id,
        Appointment.date == appointment.date,
        Appointment.time == appointment.time,
        Appointment.status == "scheduled"
    ).first()
    
    if existing_appointment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Veterinarian already has an appointment at this time"
        )
    
    # Criar novo agendamento
    db_appointment = Appointment(
        patient_id=appointment.patient_id,
        tutor_id=patient.tutor_id,  # Usar tutor_id do paciente
        veterinarian_id=appointment.veterinarian_id,
        date=appointment.date,
        time=appointment.time,
        status="scheduled",
        notes=appointment.notes
    )
    
    db.add(db_appointment)
    db.commit()
    db.refresh(db_appointment)
    
    return db_appointment

@router.put("/{appointment_id}", response_model=AppointmentResponse)
def update_appointment(
    appointment_id: int,
    appointment_update: AppointmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Atualiza um agendamento existente
    """
    db_appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not db_appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    
    # Verificar se o paciente está sendo alterado
    if appointment_update.patient_id and appointment_update.patient_id != db_appointment.patient_id:
        patient = db.query(Patient).filter(Patient.id == appointment_update.patient_id).first()
        if not patient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Patient not found"
            )
        db_appointment.patient_id = appointment_update.patient_id
        db_appointment.tutor_id = patient.tutor_id  # Atualizar tutor_id também
    
    # Verificar se o veterinário está sendo alterado
    if appointment_update.veterinarian_id and appointment_update.veterinarian_id != db_appointment.veterinarian_id:
        veterinarian = db.query(User).filter(User.id == appointment_update.veterinarian_id).first()
        if not veterinarian:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Veterinarian not found"
            )
        if veterinarian.role not in ["admin", "veterinarian"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User is not a veterinarian"
            )
        db_appointment.veterinarian_id = appointment_update.veterinarian_id
    
    # Validar formato de data se fornecida
    if appointment_update.date:
        try:
            datetime.strptime(appointment_update.date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid date format. Use YYYY-MM-DD"
            )
        db_appointment.date = appointment_update.date
    
    # Validar formato de hora se fornecida
    if appointment_update.time:
        try:
            datetime.strptime(appointment_update.time, "%H:%M")
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid time format. Use HH:MM"
            )
        db_appointment.time = appointment_update.time
    
    # Verificar conflitos de horário se data/hora/veterinário foram alterados
    if appointment_update.veterinarian_id or appointment_update.date or appointment_update.time:
        vet_id = appointment_update.veterinarian_id or db_appointment.veterinarian_id
        date = appointment_update.date or db_appointment.date
        time = appointment_update.time or db_appointment.time
        
        existing_appointment = db.query(Appointment).filter(
            Appointment.id != appointment_id,
            Appointment.veterinarian_id == vet_id,
            Appointment.date == date,
            Appointment.time == time,
            Appointment.status == "scheduled"
        ).first()
        
        if existing_appointment:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Veterinarian already has an appointment at this time"
            )
    
    # Atualizar outros campos
    if appointment_update.status:
        valid_statuses = ["scheduled", "completed", "cancelled"]
        if appointment_update.status not in valid_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
            )
        db_appointment.status = appointment_update.status
    
    if appointment_update.notes is not None:
        db_appointment.notes = appointment_update.notes
    
    db.commit()
    db.refresh(db_appointment)
    
    return db_appointment

@router.delete("/{appointment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Deleta um agendamento
    """
    db_appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not db_appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    
    # Verificar se o agendamento tem consultas associadas
    if db_appointment.consultations:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete appointment with associated consultations. Please remove consultations first."
        )
    
    db.delete(db_appointment)
    db.commit()
    
    return None

@router.get("/date/{date}", response_model=List[AppointmentResponse])
def get_appointments_by_date(
    date: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Lista todos os agendamentos de uma data específica
    """
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid date format. Use YYYY-MM-DD"
        )
    
    appointments = db.query(Appointment).filter(
        Appointment.date == date
    ).order_by(Appointment.time).all()
    
    return appointments

