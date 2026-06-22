import uuid
import enum
from sqlalchemy import Column, String, Numeric, DateTime, Enum as SAEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class PaiementStatut(str, enum.Enum):
    en_attente = "en_attente"
    valide = "valide"
    echoue = "echoue"
    rembourse = "rembourse"

class Paiement(Base):
    __tablename__ = "paiements"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    montant = Column(Numeric(10, 2), nullable=False)
    reference_interne = Column(String(100), nullable=False, unique=True)
    transaction_id = Column(String(100), nullable=True)
    operateur = Column(String(50), nullable=True)
    telephone = Column(String(20), nullable=True)
    agregateur = Column(String(50), nullable=False)
    reference_agregateur = Column(String(100), nullable=True)
    statut = Column(SAEnum(PaiementStatut), nullable=False, default=PaiementStatut.en_attente)
    webhook_data = Column(JSONB, nullable=True)
    paye_le = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="paiement")