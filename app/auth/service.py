from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.user import User, UserRole
from app.models.stagiaire import Stagiaire
from app.core.security import verify_password, create_access_token, hash_password

def register_stagiaire(data: dict, db: Session) -> dict:
    existing = db.query(User).filter(User.email == data["email"]).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cet email est déjà utilisé"
        )

    if data["sexe"] not in ["M", "F"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sexe invalide. Valeurs acceptées : M ou F"
        )

    user = User(
        nom=data["nom"],
        prenom=data["prenom"],
        email=data["email"],
        hashed_password=hash_password(data["password"]),
        role=UserRole.stagiaire
    )
    db.add(user)
    db.flush()

    stagiaire = Stagiaire(
        user_id=user.id,
        etablissement=data["etablissement"],
        filiere=data["filiere"],
        niveau=data["niveau"],
        telephone=data["telephone"],
        date_naissance=data["date_naissance"],
        sexe=data["sexe"],
        date_debut=data.get("date_debut"),
        date_fin=data.get("date_fin")
    )
    db.add(stagiaire)
    db.commit()
    db.refresh(user)

    token = create_access_token(data={
        "sub": str(user.id),
        "role": user.role.value
    })

    return {"access_token": token, "token_type": "bearer"}


def login_user(email: str, password: str, db: Session) -> dict:
    user = db.query(User).filter(User.email == email).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect"
        )

    if not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Compte désactivé"
        )

    token = create_access_token(data={
        "sub": str(user.id),
        "role": user.role.value
    })

    return {"access_token": token, "token_type": "bearer"}


def update_profile(user: User, data: dict, db: Session) -> User:
    if data.get("nom"):
        user.nom = data["nom"]

    if data.get("prenom"):
        user.prenom = data["prenom"]

    if data.get("email"):
        existing = db.query(User).filter(
            User.email == data["email"],
            User.id != user.id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cet email est déjà utilisé"
            )
        user.email = data["email"]

    if data.get("new_password"):
        if not data.get("old_password"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ancien mot de passe requis"
            )
        if not verify_password(data["old_password"], user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ancien mot de passe incorrect"
            )
        user.hashed_password = hash_password(data["new_password"])

    db.commit()
    db.refresh(user)
    return user