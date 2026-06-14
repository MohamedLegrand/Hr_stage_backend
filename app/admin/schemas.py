from pydantic import BaseModel
from uuid import UUID
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal
from app.models.document import DocumentStatut
from app.models.paiement import PaiementStatut

class DashboardOut(BaseModel):
    total_stagiaires: int
    dossiers_en_attente: int
    dossiers_valides: int
    dossiers_rejetes: int
    total_paiements_valides: int
    total_paiements_en_attente: int

class DocumentDossierOut(BaseModel):
    id: UUID
    type: str
    statut: DocumentStatut
    nom_fichier: str
    url_fichier: str
    commentaire: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class PaiementDossierOut(BaseModel):
    id: UUID
    montant: Decimal
    reference_interne: str
    operateur: Optional[str] = None
    telephone: Optional[str] = None
    statut: PaiementStatut
    paye_le: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True

class DossierDetailOut(BaseModel):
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
    documents: List[DocumentDossierOut] = []
    paiement: Optional[PaiementDossierOut] = None

    class Config:
        from_attributes = True

class DossierListOut(BaseModel):
    user_id: UUID
    nom: str
    prenom: str
    email: str
    etablissement: str
    filiere: str
    documents_total: int
    documents_valides: int
    paiement_statut: Optional[str] = None
    is_active: bool

class CommentaireRequest(BaseModel):
    commentaire: Optional[str] = None

class DashboardOut(BaseModel):
    total_stagiaires: int
    dossiers_en_attente: int
    dossiers_valides: int
    dossiers_rejetes: int
    total_paiements_valides: int
    total_paiements_en_attente: int
    total_preinscriptions_valides: int
    total_preinscriptions_en_attente: int