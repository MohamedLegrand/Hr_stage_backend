from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.message import Message
from app.models.user import User, UserRole

def envoyer_message(expediteur_id: str, destinataire: str, sujet: str, contenu: str, db: Session) -> Message:
    destinataire_id = None

    if destinataire != "all":
        user = db.query(User).filter(User.id == destinataire).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Destinataire introuvable"
            )
        destinataire_id = user.id

    message = Message(
        expediteur_id=expediteur_id,
        destinataire_id=destinataire_id,
        sujet=sujet,
        contenu=contenu,
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


def get_messages_envoyes(expediteur_id: str, db: Session) -> list:
    return (
        db.query(Message)
        .filter(Message.expediteur_id == expediteur_id)
        .order_by(Message.date_envoi.desc())
        .all()
    )


def get_mes_messages(user_id: str, db: Session) -> list:
    return (
        db.query(Message)
        .filter(
            (Message.destinataire_id == user_id) | (Message.destinataire_id == None)
        )
        .order_by(Message.date_envoi.desc())
        .all()
    )
