from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# Schemas para User
class UserBase(BaseModel):
    name: str
    email: EmailStr
    role: str

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    role: Optional[str] = None
    active: Optional[bool] = None

class UserResponse(UserBase):
    id: int
    active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

# Schemas para Tutor
class TutorBase(BaseModel):
    name: str
    cpf: str
    phone: str
    email: EmailStr
    address: str

class TutorCreate(TutorBase):
    pass

class TutorUpdate(BaseModel):
    name: Optional[str] = None
    cpf: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    address: Optional[str] = None

class TutorResponse(TutorBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Schemas para Patient
class PatientBase(BaseModel):
    name: str
    species: str
    breed: str
    age: float
    weight: float
    tutor_id: int

class PatientCreate(PatientBase):
    pass

class PatientUpdate(BaseModel):
    name: Optional[str] = None
    species: Optional[str] = None
    breed: Optional[str] = None
    age: Optional[float] = None
    weight: Optional[float] = None
    tutor_id: Optional[int] = None

class PatientResponse(PatientBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    tutor: Optional[TutorResponse] = None
    
    class Config:
        from_attributes = True

# Schemas para Appointment
class AppointmentBase(BaseModel):
    patient_id: int
    veterinarian_id: int
    date: str
    time: str
    notes: Optional[str] = None

class AppointmentCreate(AppointmentBase):
    pass

class AppointmentUpdate(BaseModel):
    patient_id: Optional[int] = None
    veterinarian_id: Optional[int] = None
    date: Optional[str] = None
    time: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None

class AppointmentResponse(AppointmentBase):
    id: int
    tutor_id: int
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    patient: Optional[PatientResponse] = None
    tutor: Optional[TutorResponse] = None
    veterinarian: Optional[UserResponse] = None
    
    class Config:
        from_attributes = True

# Schemas para Consultation
class ConsultationBase(BaseModel):
    patient_id: int
    veterinarian_id: int
    date: str
    diagnosis: str
    treatment: Optional[str] = None
    exams: Optional[str] = None
    observations: Optional[str] = None
    medications: Optional[str] = None

class ConsultationCreate(ConsultationBase):
    appointment_id: Optional[int] = None

class ConsultationUpdate(BaseModel):
    diagnosis: Optional[str] = None
    treatment: Optional[str] = None
    exams: Optional[str] = None
    observations: Optional[str] = None
    medications: Optional[str] = None

class ConsultationResponse(ConsultationBase):
    id: int
    appointment_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    patient: Optional[PatientResponse] = None
    veterinarian: Optional[UserResponse] = None
    
    class Config:
        from_attributes = True



