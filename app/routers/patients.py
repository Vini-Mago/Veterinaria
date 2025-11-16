from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import Patient, Tutor
from app.schemas import PatientCreate, PatientUpdate, PatientResponse
from app.auth import get_current_active_user, User

router = APIRouter(prefix="/patients", tags=["patients"])

@router.get("/", response_model=List[PatientResponse])
def get_patients(
    skip: int = Query(0, ge=0, description="Número de registros para pular"),
    limit: int = Query(100, ge=1, le=100, description="Número máximo de registros"),
    search: Optional[str] = Query(None, description="Buscar por nome do paciente"),
    tutor_id: Optional[int] = Query(None, description="Filtrar por tutor"),
    species: Optional[str] = Query(None, description="Filtrar por espécie"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Lista todos os pacientes com paginação e filtros opcionais
    """
    query = db.query(Patient)
    
    # Busca por nome
    if search:
        search_term = f"%{search}%"
        query = query.filter(Patient.name.ilike(search_term))
    
    # Filtro por tutor
    if tutor_id:
        query = query.filter(Patient.tutor_id == tutor_id)
    
    # Filtro por espécie
    if species:
        query = query.filter(Patient.species.ilike(f"%{species}%"))
    
    patients = query.offset(skip).limit(limit).all()
    return patients

@router.get("/{patient_id}", response_model=PatientResponse)
def get_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Busca um paciente específico por ID
    """
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    return patient

@router.post("/", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
def create_patient(
    patient: PatientCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Cria um novo paciente
    """
    # Verificar se o tutor existe
    tutor = db.query(Tutor).filter(Tutor.id == patient.tutor_id).first()
    if not tutor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tutor not found"
        )
    
    # Criar novo paciente
    db_patient = Patient(
        name=patient.name,
        species=patient.species,
        breed=patient.breed,
        age=patient.age,
        weight=patient.weight,
        tutor_id=patient.tutor_id
    )
    
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    
    return db_patient

@router.put("/{patient_id}", response_model=PatientResponse)
def update_patient(
    patient_id: int,
    patient_update: PatientUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Atualiza um paciente existente
    """
    db_patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not db_patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    # Verificar se o tutor está sendo alterado e se existe
    if patient_update.tutor_id and patient_update.tutor_id != db_patient.tutor_id:
        tutor = db.query(Tutor).filter(Tutor.id == patient_update.tutor_id).first()
        if not tutor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tutor not found"
            )
        db_patient.tutor_id = patient_update.tutor_id
    
    # Atualizar outros campos
    update_data = patient_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        if field != 'tutor_id':  # Já tratado acima
            setattr(db_patient, field, value)
    
    db.commit()
    db.refresh(db_patient)
    
    return db_patient

@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Deleta um paciente
    """
    db_patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not db_patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    # Verificar se o paciente tem agendamentos ou consultas associadas
    if db_patient.appointments:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete patient with associated appointments. Please remove appointments first."
        )
    
    if db_patient.consultations:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete patient with associated consultations. Please remove consultations first."
        )
    
    db.delete(db_patient)
    db.commit()
    
    return None

@router.get("/tutor/{tutor_id}", response_model=List[PatientResponse])
def get_patients_by_tutor(
    tutor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Lista todos os pacientes de um tutor específico
    """
    # Verificar se o tutor existe
    tutor = db.query(Tutor).filter(Tutor.id == tutor_id).first()
    if not tutor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tutor not found"
        )
    
    patients = db.query(Patient).filter(Patient.tutor_id == tutor_id).all()
    return patients

