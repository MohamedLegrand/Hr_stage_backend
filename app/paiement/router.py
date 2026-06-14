from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.auth.dependencies import get_current_user, get_current_admin
from app.models.user import User
from app.paiement.schemas import (
    InitierPaiementRequest,
    PaiementOut,
    InitierPaiementResponse
)
from app.paiement import service

router = APIRouter()

@router.post("/initier", response_model=InitierPaiementResponse)
async def initier_paiement(
    request: InitierPaiementRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return await service.initier_paiement(
        str(current_user.id),
        current_user.email,
        current_user.nom,
        current_user.prenom,
        request.telephone,
        request.operateur,
        db
    )

@router.get("/statut", response_model=PaiementOut)
def statut_paiement(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return service.get_statut_paiement(str(current_user.id), db)

@router.post("/webhook")
async def webhook(request: Request, db: Session = Depends(get_db)):
    raw_body = await request.body()
    signature = request.headers.get("X-Hub-Signature", "")
    data = await request.json()
    return service.traiter_webhook(raw_body, signature, data, db)

@router.get("/liste", response_model=List[PaiementOut])
def liste_paiements(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.get_liste_paiements(db)