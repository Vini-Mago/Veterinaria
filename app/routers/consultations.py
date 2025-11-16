from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models import Consultation, Patient, User, Appointment
from app.schemas import ConsultationCreate, ConsultationUpdate, ConsultationResponse
from app.auth import get_current_active_user, User

router = APIRouter(prefix="/consultations", tags=["consultations"])

@router.get("/", response_model=List[ConsultationResponse])
def get_consultations(
    skip: int = Query(0, ge=0, description="Número de registros para pular"),
    limit: int = Query(100, ge=1, le=100, description="Número máximo de registros"),
    date: Optional[str] = Query(None, description="Filtrar por data (YYYY-MM-DD)"),
    patient_id: Optional[int] = Query(None, description="Filtrar por paciente"),
    veterinarian_id: Optional[int] = Query(None, description="Filtrar por veterinário"),
    appointment_id: Optional[int] = Query(None, description="Filtrar por agendamento"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Lista todas as consultas com paginação e filtros opcionais
    """
    query = db.query(Consultation)
    
    # Filtro por data
    if date:
        query = query.filter(Consultation.date == date)
    
    # Filtro por paciente
    if patient_id:
        query = query.filter(Consultation.patient_id == patient_id)
    
    # Filtro por veterinário
    if veterinarian_id:
        query = query.filter(Consultation.veterinarian_id == veterinarian_id)
    
    # Filtro por agendamento
    if appointment_id:
        query = query.filter(Consultation.appointment_id == appointment_id)
    
    consultations = query.order_by(Consultation.date.desc(), Consultation.created_at.desc()).offset(skip).limit(limit).all()
    return consultations

@router.get("/{consultation_id}", response_model=ConsultationResponse)
def get_consultation(
    consultation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Busca uma consulta específica por ID
    """
    consultation = db.query(Consultation).filter(Consultation.id == consultation_id).first()
    if not consultation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Consultation not found"
        )
    return consultation

@router.post("/", response_model=ConsultationResponse, status_code=status.HTTP_201_CREATED)
def create_consultation(
    consultation: ConsultationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Cria uma nova consulta
    """
    # Verificar se o paciente existe
    patient = db.query(Patient).filter(Patient.id == consultation.patient_id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    # Verificar se o veterinário existe
    veterinarian = db.query(User).filter(User.id == consultation.veterinarian_id).first()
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
    
    # Verificar se o agendamento existe (se fornecido)
    if consultation.appointment_id:
        appointment = db.query(Appointment).filter(Appointment.id == consultation.appointment_id).first()
        if not appointment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Appointment not found"
            )
        
        # Verificar se o agendamento está relacionado ao paciente correto
        if appointment.patient_id != consultation.patient_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Appointment does not match the patient"
            )
        
        # Verificar se o agendamento está relacionado ao veterinário correto
        if appointment.veterinarian_id != consultation.veterinarian_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Appointment does not match the veterinarian"
            )
    
    # Validar formato de data
    try:
        datetime.strptime(consultation.date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid date format. Use YYYY-MM-DD"
        )
    
    # Criar nova consulta
    db_consultation = Consultation(
        appointment_id=consultation.appointment_id,
        patient_id=consultation.patient_id,
        veterinarian_id=consultation.veterinarian_id,
        date=consultation.date,
        diagnosis=consultation.diagnosis,
        treatment=consultation.treatment,
        exams=consultation.exams,
        observations=consultation.observations,
        medications=consultation.medications
    )
    
    db.add(db_consultation)
    
    # Se a consulta está vinculada a um agendamento, atualizar o status do agendamento para "completed"
    if consultation.appointment_id:
        appointment = db.query(Appointment).filter(Appointment.id == consultation.appointment_id).first()
        if appointment:
            appointment.status = "completed"
    
    db.commit()
    db.refresh(db_consultation)
    
    return db_consultation

@router.put("/{consultation_id}", response_model=ConsultationResponse)
def update_consultation(
    consultation_id: int,
    consultation_update: ConsultationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Atualiza uma consulta existente
    """
    db_consultation = db.query(Consultation).filter(Consultation.id == consultation_id).first()
    if not db_consultation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Consultation not found"
        )
    
    # Atualizar campos
    update_data = consultation_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_consultation, field, value)
    
    db.commit()
    db.refresh(db_consultation)
    
    return db_consultation

@router.delete("/{consultation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_consultation(
    consultation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Deleta uma consulta
    """
    db_consultation = db.query(Consultation).filter(Consultation.id == consultation_id).first()
    if not db_consultation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Consultation not found"
        )
    
    db.delete(db_consultation)
    db.commit()
    
    return None

@router.get("/patient/{patient_id}", response_model=List[ConsultationResponse])
def get_consultations_by_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Lista todas as consultas de um paciente específico (histórico médico)
    """
    # Verificar se o paciente existe
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    consultations = db.query(Consultation).filter(
        Consultation.patient_id == patient_id
    ).order_by(Consultation.date.desc(), Consultation.created_at.desc()).all()
    
    return consultations

@router.get("/date/{date}", response_model=List[ConsultationResponse])
def get_consultations_by_date(
    date: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Lista todas as consultas de uma data específica
    """
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid date format. Use YYYY-MM-DD"
        )
    
    consultations = db.query(Consultation).filter(
        Consultation.date == date
    ).order_by(Consultation.created_at.desc()).all()
    
    return consultations

