from pydantic import BaseModel
from uuid import UUID
from typing import Optional
from datetime import datetime
from decimal import Decimal
from app.models.paiement import PaiementStatut

class InitierPreinscriptionRequest(BaseModel):
    telephone: str
    operateur: str

class PreinscriptionOut(BaseModel):
    id: UUID
    user_id: UUID
    montant: Decimal
    reference_interne: str
    transaction_id: Optional[str] = None
    operateur: Optional[str] = None
    telephone: Optional[str] = None
    statut: PaiementStatut
    paye_le: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True

class InitierPreinscriptionResponse(BaseModel):
    message: str
    reference_interne: str
    transaction_id: Optional[str] = None
    statut: str
    montant: int