from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.core.database import get_db
from app.auth.dependencies import get_current_admin
from app.models.user import User
from app.admin.schemas import (
    DashboardOut,
    DossierListOut,
    DossierDetailOut,
    DocumentDossierOut,
    PaiementDossierOut,
    CommentaireRequest
)
from app.admin import service

router = APIRouter()

@router.get("/dashboard", response_model=DashboardOut)
def dashboard(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.get_dashboard(db)


@router.get("/dossiers", response_model=List[DossierListOut])
def liste_dossiers(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.get_dossiers(db)


@router.get("/dossiers/{user_id}", response_model=DossierDetailOut)
def dossier_detail(
    user_id: UUID,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.get_dossier_detail(str(user_id), db)


@router.put("/documents/{document_id}/valider", response_model=DocumentDossierOut)
def valider_document(
    document_id: UUID,
    request: CommentaireRequest,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.valider_document(str(document_id), request.commentaire, db)


@router.put("/documents/{document_id}/rejeter", response_model=DocumentDossierOut)
def rejeter_document(
    document_id: UUID,
    request: CommentaireRequest,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.rejeter_document(str(document_id), request.commentaire, db)


@router.get("/paiements", response_model=List[PaiementDossierOut])
def liste_paiements(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.get_paiements(db)


@router.put("/paiements/{paiement_id}/valider", response_model=PaiementDossierOut)
def valider_paiement(
    paiement_id: UUID,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.valider_paiement(str(paiement_id), db)


@router.put("/paiements/{paiement_id}/rejeter", response_model=PaiementDossierOut)
def rejeter_paiement(
    paiement_id: UUID,
    request: CommentaireRequest,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.rejeter_paiement(str(paiement_id), request.commentaire, db)


@router.put("/stagiaires/{user_id}/activer")
def toggle_activer(
    user_id: UUID,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.toggle_activer_stagiaire(str(user_id), db)


@router.delete("/stagiaires/{user_id}")
def delete_stagiaire(
    user_id: UUID,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.delete_stagiaire(str(user_id), db)