from pydantic import BaseModel
from uuid import UUID
from typing import Optional, List
from datetime import date, datetime
from app.documents.schemas import DocumentOut
from app.paiement.schemas import PaiementOut

class StagiaireUpdate(BaseModel):
    etablissement: Optional[str] = None
    filiere: Optional[str] = None
    niveau: Optional[str] = None
    telephone: Optional[str] = None
    date_naissance: Optional[date] = None
    sexe: Optional[str] = None
    date_debut: Optional[date] = None
    date_fin: Optional[date] = None

class StagiaireOut(BaseModel):
    id: UUID
    nom: str
    prenom: str
    email: str
    etablissement: str
    filiere: str
    niveau: str
    telephone: str
    date_naissance: date
    sexe: str
    date_debut: Optional[date] = None
    date_fin: Optional[date] = None
    documents: List[DocumentOut] = []
    paiement: Optional[PaiementOut] = None

    class Config:
        from_attributes = True

class StagiaireListOut(BaseModel):
    id: UUID
    nom: str
    prenom: str
    email: str
    etablissement: str
    filiere: str
    niveau: str
    documents_count: int
    paiement_statut: Optional[str] = None

    class Config:
        from_attributes = True