from pydantic import BaseModel
from uuid import UUID
from typing import Optional
from datetime import datetime

class MessageEnvoyerRequest(BaseModel):
    # "all" pour tous les stagiaires, ou un UUID sous forme de string
    destinataire: str
    sujet: str
    contenu: str

class MessageOut(BaseModel):
    id: UUID
    expediteur_id: UUID
    destinataire_id: Optional[UUID] = None
    sujet: str
    contenu: str
    date_envoi: datetime

    class Config:
        from_attributes = True
