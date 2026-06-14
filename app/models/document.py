import uuid
import enum
from sqlalchemy import Column, String, DateTime, Enum as SAEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class DocumentType(str, enum.Enum):
    lettre_demande_stage = "lettre_demande_stage"
    cv = "cv"
    certificat_scolarite = "certificat_scolarite"
    cni_ou_recepice = "cni_ou_recepice"

class DocumentStatut(str, enum.Enum):
    en_attente = "en_attente"
    valide = "valide"
    rejete = "rejete"

class Document(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    type = Column(SAEnum(DocumentType), nullable=False)
    nom_fichier = Column(String(255), nullable=False)
    url_fichier = Column(String(500), nullable=False)
    statut = Column(SAEnum(DocumentStatut), nullable=False, default=DocumentStatut.en_attente)
    commentaire = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="documents")