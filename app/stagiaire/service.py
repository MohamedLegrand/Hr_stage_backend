from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload
from uuid import UUID
from app.models.user import User
from app.models.stagiaire import Stagiaire
from app.models.document import Document
from app.models.paiement import Paiement

def get_profil(user: User, db: Session) -> dict:
    stagiaire = db.query(Stagiaire).filter(
        Stagiaire.user_id == user.id
    ).first()

    if not stagiaire:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profil stagiaire introuvable"
        )

    documents = db.query(Document).filter(
        Document.user_id == user.id
    ).all()

    paiement = db.query(Paiement).filter(
        Paiement.user_id == user.id
    ).first()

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


def update_profil(user: User, data: dict, db: Session) -> dict:
    stagiaire = db.query(Stagiaire).filter(
        Stagiaire.user_id == user.id
    ).first()

    if not stagiaire:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profil stagiaire introuvable"
        )

    for key, value in data.items():
        if hasattr(stagiaire, key) and value is not None:
            setattr(stagiaire, key, value)

    db.commit()
    db.refresh(stagiaire)
    return get_profil(user, db)


def get_liste_stagiaires(db: Session) -> list:
    stagiaires = db.query(Stagiaire).all()
    result = []

    for s in stagiaires:
        user = db.query(User).filter(User.id == s.user_id).first()
        docs_count = db.query(Document).filter(Document.user_id == s.user_id).count()
        paiement = db.query(Paiement).filter(Paiement.user_id == s.user_id).first()

        result.append({
            "id": s.id,
            "nom": user.nom,
            "prenom": user.prenom,
            "email": user.email,
            "etablissement": s.etablissement,
            "filiere": s.filiere,
            "niveau": s.niveau,
            "documents_count": docs_count,
            "paiement_statut": paiement.statut if paiement else None
        })

    return result


def get_stagiaire_by_id(stagiaire_id: str, db: Session) -> dict:
    stagiaire = db.query(Stagiaire).filter(
        Stagiaire.id == stagiaire_id
    ).first()

    if not stagiaire:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stagiaire introuvable"
        )

    user = db.query(User).filter(User.id == stagiaire.user_id).first()
    documents = db.query(Document).filter(Document.user_id == stagiaire.user_id).all()
    paiement = db.query(Paiement).filter(Paiement.user_id == stagiaire.user_id).first()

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


def delete_stagiaire(stagiaire_id: str, db: Session) -> dict:
    stagiaire = db.query(Stagiaire).filter(
        Stagiaire.id == stagiaire_id
    ).first()

    if not stagiaire:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stagiaire introuvable"
        )

    user = db.query(User).filter(User.id == stagiaire.user_id).first()
    db.delete(user)
    db.commit()
    return {"message": "Stagiaire supprimé avec succès"}