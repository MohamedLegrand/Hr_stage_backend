from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.stagiaire import Stagiaire
from app.models.document import Document, DocumentStatut
from app.models.paiement import Paiement, PaiementStatut
from datetime import datetime, timezone

from app.models.preinscription import Preinscription

def get_dashboard(db: Session) -> dict:
    total_stagiaires = db.query(Stagiaire).count()

    tous_stagiaires = db.query(Stagiaire).all()
    en_attente = 0
    valides = 0
    rejetes = 0

    for s in tous_stagiaires:
        docs = db.query(Document).filter(Document.user_id == s.user_id).all()
        paiement = db.query(Paiement).filter(Paiement.user_id == s.user_id).first()

        docs_valides = all(d.statut == DocumentStatut.valide for d in docs) if docs else False
        paiement_valide = paiement and paiement.statut == PaiementStatut.valide

        if docs_valides and paiement_valide:
            valides += 1
        elif any(d.statut == DocumentStatut.rejete for d in docs) or (paiement and paiement.statut == PaiementStatut.echoue):
            rejetes += 1
        else:
            en_attente += 1

    total_paiements_valides = db.query(Paiement).filter(
        Paiement.statut == PaiementStatut.valide
    ).count()

    total_paiements_en_attente = db.query(Paiement).filter(
        Paiement.statut == PaiementStatut.en_attente
    ).count()

    total_preinscriptions_valides = db.query(Preinscription).filter(
        Preinscription.statut == PaiementStatut.valide
    ).count()

    total_preinscriptions_en_attente = db.query(Preinscription).filter(
        Preinscription.statut == PaiementStatut.en_attente
    ).count()

    return {
        "total_stagiaires": total_stagiaires,
        "dossiers_en_attente": en_attente,
        "dossiers_valides": valides,
        "dossiers_rejetes": rejetes,
        "total_paiements_valides": total_paiements_valides,
        "total_paiements_en_attente": total_paiements_en_attente,
        "total_preinscriptions_valides": total_preinscriptions_valides,
        "total_preinscriptions_en_attente": total_preinscriptions_en_attente
    }

def get_dossiers(db: Session) -> list:
    stagiaires = db.query(Stagiaire).all()
    result = []

    for s in stagiaires:
        user = db.query(User).filter(User.id == s.user_id).first()
        docs = db.query(Document).filter(Document.user_id == s.user_id).all()
        paiement = db.query(Paiement).filter(Paiement.user_id == s.user_id).first()

        result.append({
            "user_id": user.id,
            "nom": user.nom,
            "prenom": user.prenom,
            "email": user.email,
            "etablissement": s.etablissement,
            "filiere": s.filiere,
            "documents_total": len(docs),
            "documents_valides": sum(1 for d in docs if d.statut == DocumentStatut.valide),
            "paiement_statut": paiement.statut if paiement else None,
            "is_active": user.is_active
        })

    return result


def get_dossier_detail(user_id: str, db: Session) -> dict:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Utilisateur introuvable"
        )

    stagiaire = db.query(Stagiaire).filter(Stagiaire.user_id == user_id).first()
    if not stagiaire:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profil stagiaire introuvable"
        )

    documents = db.query(Document).filter(Document.user_id == user_id).all()
    paiement = db.query(Paiement).filter(Paiement.user_id == user_id).first()

    return {
        "id": stagiaire.id,
        "nom": user.nom,
        "prenom": user.prenom,
        "email": user.email,
        "etablissement": stagiaire.etablissement,
        "filiere": stagiaire.filiere,
        "niveau": stagiaire.niveau,
        "telephone": stagiaire.telephone,
        "date_naissance": stagiaire.date_naissance,
        "sexe": stagiaire.sexe,
        "date_debut": stagiaire.date_debut,
        "date_fin": stagiaire.date_fin,
        "documents": documents,
        "paiement": paiement
    }


def valider_document(document_id: str, commentaire: str, db: Session) -> Document:
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document introuvable"
        )

    document.statut = DocumentStatut.valide
    document.commentaire = commentaire
    db.commit()
    db.refresh(document)
    return document


def rejeter_document(document_id: str, commentaire: str, db: Session) -> Document:
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document introuvable"
        )

    if not commentaire:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Un commentaire est obligatoire pour rejeter un document"
        )

    document.statut = DocumentStatut.rejete
    document.commentaire = commentaire
    db.commit()
    db.refresh(document)
    return document


def get_paiements(db: Session) -> list:
    return db.query(Paiement).all()


def valider_paiement(paiement_id: str, db: Session) -> Paiement:
    paiement = db.query(Paiement).filter(Paiement.id == paiement_id).first()
    if not paiement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paiement introuvable"
        )

    paiement.statut = PaiementStatut.valide
    paiement.paye_le = datetime.now(timezone.utc)
    db.commit()
    db.refresh(paiement)
    return paiement


def rejeter_paiement(paiement_id: str, commentaire: str, db: Session) -> Paiement:
    paiement = db.query(Paiement).filter(Paiement.id == paiement_id).first()
    if not paiement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paiement introuvable"
        )

    if not commentaire:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Un commentaire est obligatoire pour rejeter un paiement"
        )

    paiement.statut = PaiementStatut.echoue
    db.commit()
    db.refresh(paiement)
    return paiement


def toggle_activer_stagiaire(user_id: str, db: Session) -> dict:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Utilisateur introuvable"
        )

    user.is_active = not user.is_active
    db.commit()
    db.refresh(user)

    etat = "activé" if user.is_active else "désactivé"
    return {"message": f"Compte {etat} avec succès", "is_active": user.is_active}


def delete_stagiaire(user_id: str, db: Session) -> dict:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Utilisateur introuvable"
        )

    db.delete(user)
    db.commit()
    return {"message": "Stagiaire supprimé définitivement"}