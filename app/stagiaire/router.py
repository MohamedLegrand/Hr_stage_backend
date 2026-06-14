from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.core.database import get_db
from app.auth.dependencies import get_current_user, get_current_admin
from app.models.user import User
from app.stagiaire.schemas import StagiaireOut, StagiaireUpdate, StagiaireListOut
from app.stagiaire import service

router = APIRouter()

@router.get("/profil", response_model=StagiaireOut)
def get_profil(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return service.get_profil(current_user, db)

@router.put("/profil", response_model=StagiaireOut)
def update_profil(
    request: StagiaireUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return service.update_profil(current_user, request.model_dump(exclude_none=True), db)

@router.get("/liste", response_model=List[StagiaireListOut])
def liste_stagiaires(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.get_liste_stagiaires(db)

@router.get("/{stagiaire_id}", response_model=StagiaireOut)
def get_stagiaire(
    stagiaire_id: UUID,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.get_stagiaire_by_id(str(stagiaire_id), db)

@router.delete("/{stagiaire_id}")
def delete_stagiaire(
    stagiaire_id: UUID,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.delete_stagiaire(str(stagiaire_id), db)