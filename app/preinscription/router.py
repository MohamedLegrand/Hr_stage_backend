from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.auth.dependencies import get_current_user, get_current_admin
from app.models.user import User
from app.preinscription.schemas import (
    InitierPreinscriptionRequest,
    PreinscriptionOut,
    InitierPreinscriptionResponse
)
from app.preinscription import service

router = APIRouter()

@router.post("/initier", response_model=InitierPreinscriptionResponse)
async def initier_preinscription(
    request: InitierPreinscriptionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return await service.initier_preinscription(
        str(current_user.id),
        current_user.email,
        current_user.nom,
        current_user.prenom,
        request.telephone,
        request.operateur,
        db
    )

@router.get("/statut", response_model=PreinscriptionOut)
def statut_preinscription(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return service.get_statut_preinscription(str(current_user.id), db)

@router.post("/webhook")
async def webhook(request: Request, db: Session = Depends(get_db)):
    raw_body = await request.body()
    signature = request.headers.get("X-Hub-Signature", "")
    data = await request.json()
    return service.traiter_webhook(raw_body, signature, data, db)

@router.get("/liste", response_model=List[PreinscriptionOut])
def liste_preinscriptions(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.get_liste_preinscriptions(db)

@router.put("/{preinscription_id}/valider", response_model=PreinscriptionOut)
def valider_preinscription(
    preinscription_id: str,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.valider_preinscription(preinscription_id, db)

@router.put("/{preinscription_id}/rejeter", response_model=PreinscriptionOut)
def rejeter_preinscription(
    preinscription_id: str,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.rejeter_preinscription(preinscription_id, db)