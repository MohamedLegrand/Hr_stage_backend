from pydantic import BaseModel, EmailStr
from uuid import UUID
from typing import Optional
from datetime import date
from app.models.user import UserRole

class RegisterRequest(BaseModel):
    nom: str
    prenom: str
    email: EmailStr
    password: str
    etablissement: str
    filiere: str
    niveau: str
    telephone: str
    date_naissance: date
    sexe: str
    date_debut: Optional[date] = None
    date_fin: Optional[date] = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserOut(BaseModel):
    id: UUID
    nom: str
    prenom: str
    email: EmailStr
    role: UserRole
    is_active: bool

    class Config:
        from_attributes = True

class UpdateProfileRequest(BaseModel):
    nom: Optional[str] = None
    prenom: Optional[str] = None
    email: Optional[EmailStr] = None
    old_password: Optional[str] = None
    new_password: Optional[str] = None