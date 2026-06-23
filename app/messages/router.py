from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.auth.dependencies import get_current_user, get_current_admin
from app.models.user import User
from app.messages.schemas import MessageEnvoyerRequest, MessageOut
from app.messages import service

router = APIRouter()

@router.post("/envoyer", response_model=MessageOut)
def envoyer_message(
    body: MessageEnvoyerRequest,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.envoyer_message(
        expediteur_id=str(current_admin.id),
        destinataire=body.destinataire,
        sujet=body.sujet,
        contenu=body.contenu,
        db=db,
    )


@router.get("/envoyes", response_model=List[MessageOut])
def messages_envoyes(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.get_messages_envoyes(str(current_admin.id), db)


@router.get("/mes", response_model=List[MessageOut])
def mes_messages(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return service.get_mes_messages(str(current_user.id), db)
