from pydantic import BaseModel
from uuid import UUID
from typing import Optional
from datetime import datetime
from app.models.document import DocumentType, DocumentStatut

class DocumentOut(BaseModel):
    id: UUID
    user_id: UUID
    type: DocumentType
    nom_fichier: str
    url_fichier: str
    statut: DocumentStatut
    commentaire: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class UpdateDocumentStatut(BaseModel):
    statut: DocumentStatut
    commentaire: Optional[str] = None