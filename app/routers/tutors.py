from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import Tutor
from app.schemas import TutorCreate, TutorUpdate, TutorResponse
from app.auth import get_current_active_user, User

router = APIRouter(prefix="/tutors", tags=["tutors"])

@router.get("/", response_model=List[TutorResponse])
def get_tutors(
    skip: int = Query(0, ge=0, description="Número de registros para pular"),
    limit: int = Query(100, ge=1, le=100, description="Número máximo de registros"),
    search: Optional[str] = Query(None, description="Buscar por nome, CPF ou email"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Lista todos os tutores com paginação e busca opcional
    """
    query = db.query(Tutor)
    
    # Busca opcional
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (Tutor.name.ilike(search_term)) |
            (Tutor.cpf.ilike(search_term)) |
            (Tutor.email.ilike(search_term))
        )
    
    tutors = query.offset(skip).limit(limit).all()
    return tutors

@router.get("/{tutor_id}", response_model=TutorResponse)
def get_tutor(
    tutor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Busca um tutor específico por ID
    """
    tutor = db.query(Tutor).filter(Tutor.id == tutor_id).first()
    if not tutor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tutor not found"
        )
    return tutor

@router.post("/", response_model=TutorResponse, status_code=status.HTTP_201_CREATED)
def create_tutor(
    tutor: TutorCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Cria um novo tutor
    """
    # Verificar se CPF já existe
    existing_tutor = db.query(Tutor).filter(Tutor.cpf == tutor.cpf).first()
    if existing_tutor:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="CPF already registered"
        )
    
    # Verificar se email já existe
    existing_email = db.query(Tutor).filter(Tutor.email == tutor.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Criar novo tutor
    db_tutor = Tutor(
        name=tutor.name,
        cpf=tutor.cpf,
        phone=tutor.phone,
        email=tutor.email,
        address=tutor.address
    )
    
    try:
        db.add(db_tutor)
        db.flush()
        db.commit()
        db.refresh(db_tutor)
        return db_tutor
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating tutor: {str(e)}"
        )

@router.put("/{tutor_id}", response_model=TutorResponse)
def update_tutor(
    tutor_id: int,
    tutor_update: TutorUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Atualiza um tutor existente
    """
    db_tutor = db.query(Tutor).filter(Tutor.id == tutor_id).first()
    if not db_tutor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tutor not found"
        )
    
    # Verificar se CPF está sendo alterado e se já existe
    if tutor_update.cpf and tutor_update.cpf != db_tutor.cpf:
        existing_tutor = db.query(Tutor).filter(Tutor.cpf == tutor_update.cpf).first()
        if existing_tutor:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="CPF already registered"
            )
        db_tutor.cpf = tutor_update.cpf
    
    # Verificar se email está sendo alterado e se já existe
    if tutor_update.email and tutor_update.email != db_tutor.email:
        existing_email = db.query(Tutor).filter(Tutor.email == tutor_update.email).first()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        db_tutor.email = tutor_update.email
    
    # Atualizar outros campos
    update_data = tutor_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        if field not in ['cpf', 'email']:  # Já tratados acima
            setattr(db_tutor, field, value)
    
    db.commit()
    db.refresh(db_tutor)
    
    return db_tutor

@router.delete("/{tutor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tutor(
    tutor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Deleta um tutor
    """
    db_tutor = db.query(Tutor).filter(Tutor.id == tutor_id).first()
    if not db_tutor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tutor not found"
        )
    
    # Verificar se o tutor tem pacientes associados
    if db_tutor.patients:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete tutor with associated patients. Please remove patients first."
        )
    
    db.delete(db_tutor)
    db.commit()
    
    return None


