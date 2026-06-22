import uuid
import hmac
import hashlib
import httpx
from datetime import datetime, timezone
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.paiement import Paiement, PaiementStatut
from app.core.config import settings

OPERATEURS_VALIDES = ["MTN", "ORANGE", "YOOME", "BLUE"]

def generer_reference() -> str:
    return f"STAGE-{uuid.uuid4().hex[:10].upper()}"

def get_headers(idempotency_key: str = None) -> dict:
    headers = {
        "Authorization": f"Bearer {settings.HRSKILLS_PAY_KEY_A}",
        "X-API-Secret": settings.HRSKILLS_PAY_KEY_B,
        "Content-Type": "application/json"
    }
    if idempotency_key:
        headers["Idempotency-Key"] = idempotency_key
    return headers

async def initier_paiement(
    user_id: str,
    user_email: str,
    user_nom: str,
    user_prenom: str,
    telephone: str,
    operateur: str,
    db: Session
) -> dict:

    if operateur not in OPERATEURS_VALIDES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Opérateur invalide. Choisissez parmi : {', '.join(OPERATEURS_VALIDES)}"
        )

    paiement_valide = db.query(Paiement).filter(
        Paiement.user_id == user_id,
        Paiement.statut == PaiementStatut.valide
    ).first()

    if paiement_valide:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vous avez déjà effectué votre paiement"
        )

    paiement = db.query(Paiement).filter(
        Paiement.user_id == user_id
    ).first()

    idempotency_key = str(uuid.uuid4())

    if not paiement:
        reference = generer_reference()
        paiement = Paiement(
            user_id=user_id,
            montant=settings.MONTANT_STAGE,
            reference_interne=reference,
            agregateur=operateur,
            operateur=operateur,
            telephone=telephone,
            statut=PaiementStatut.en_attente
        )
        db.add(paiement)
        db.commit()
        db.refresh(paiement)
    else:
        paiement.operateur = operateur
        paiement.telephone = telephone
        db.commit()

    payload = {
        "amount": settings.MONTANT_STAGE,
        "currency": "XAF",
        "operator": operateur,
        "country": "CM",
        "phone_number": telephone,
        "reference": paiement.reference_interne,
        "description": "Frais de dossier de stage",
        "customer_name": f"{user_prenom} {user_nom}",
        "customer_email": user_email,
        "metadata": {
            "user_id": user_id,
            "notify_url": settings.NOTIFY_URL
        }
    }

    # SIMULATION SANDBOX — à retirer quand api.hrskillspay.com sera accessible
    data = {
        "success": True,
        "transaction_id": f"txn_sim_{uuid.uuid4().hex[:10]}",
        "status": "PENDING"
    }

    # Bloc réel — décommenter quand l'API sera accessible :
    # try:
    #     async with httpx.AsyncClient(timeout=15) as client:
    #         response = await client.post(
    #             f"{settings.HRSKILLS_PAY_BASE_URL}/api/v1/payin/mobile-money",
    #             json=payload,
    #             headers=get_headers(idempotency_key)
    #         )
    #         data = response.json()
    # except (httpx.ConnectError, httpx.TimeoutException):
    #     raise HTTPException(
    #         status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
    #         detail="Service de paiement temporairement indisponible. Réessayez dans quelques instants."
    #     )
    # if not data.get("success"):
    #     raise HTTPException(
    #         status_code=status.HTTP_400_BAD_REQUEST,
    #         detail=f"Erreur HR-Skills Pay : {data.get('message', 'Erreur inconnue')}"
    #     )

    paiement.transaction_id = data.get("transaction_id")
    db.commit()

    return {
        "message": "Demande de paiement envoyée. Confirmez sur votre téléphone.",
        "reference_interne": paiement.reference_interne,
        "transaction_id": data.get("transaction_id"),
        "statut": data.get("status"),
        "montant": settings.MONTANT_STAGE
    }


def verify_webhook_signature(raw_body: bytes, signature_header: str) -> bool:
    expected = "sha256=" + hmac.new(
        settings.HRSKILLS_PAY_WEBHOOK_SECRET.encode(),
        raw_body,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature_header)


def traiter_webhook(raw_body: bytes, signature: str, data: dict, db: Session) -> dict:
    if not verify_webhook_signature(raw_body, signature):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Signature webhook invalide"
        )

    event = data.get("event")
    transaction = data.get("data", {})
    reference = transaction.get("reference")

    paiement = db.query(Paiement).filter(
        Paiement.reference_interne == reference
    ).first()

    if not paiement:
        return {"message": "Paiement introuvable"}

    paiement.webhook_data = data

    if event == "transaction.succeeded":
        paiement.statut = PaiementStatut.valide
        paiement.paye_le = datetime.now(timezone.utc)
    elif event == "transaction.failed":
        paiement.statut = PaiementStatut.echoue
    elif event == "transaction.reversed":
        paiement.statut = PaiementStatut.rembourse

    db.commit()
    return {"message": "Webhook traité avec succès"}


def get_statut_paiement(user_id: str, db: Session) -> Paiement:
    paiement = db.query(Paiement).filter(
        Paiement.user_id == user_id
    ).first()

    if not paiement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucun paiement trouvé"
        )
    return paiement


def get_liste_paiements(db: Session) -> list:
    return db.query(Paiement).all()