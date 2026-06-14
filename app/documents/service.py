import os
import uuid
from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session
from app.models.document import Document, DocumentType, DocumentStatut

UPLOAD_DIR = "uploads/documents"
ALLOWED_TYPES = ["application/pdf", "image/jpeg", "image/png"]
MAX_SIZE = 5 * 1024 * 1024  # 5 Mo

def save_file(file: UploadFile) -> tuple[str, str]:
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Format non accepté. PDF, JPG ou PNG uniquement."
        )

    content = file.file.read()

    if len(content) > MAX_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Fichier trop volumineux. Maximum 5 Mo."
        )

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    ext = file.filename.split(".")[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)

    with open(filepath, "wb") as f:
        f.write(content)

    return filename, filepath


def upload_document(
    user_id: str,
    doc_type: DocumentType,
    file: UploadFile,
    db: Session
) -> Document:
    existing = db.query(Document).filter(
        Document.user_id == user_id,
        Document.type == doc_type,
        Document.statut != DocumentStatut.rejete
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Vous avez déjà soumis ce document. Supprimez-le d'abord."
        )

    filename, filepath = save_file(file)

    document = Document(
        user_id=user_id,
        type=doc_type,
        nom_fichier=filename,
        url_fichier=filepath,
        statut=DocumentStatut.en_attente
    )

    db.add(document)
    db.commit()
    db.refresh(document)
    return document


def get_mes_documents(user_id: str, db: Session) -> list[Document]:
    return db.query(Document).filter(Document.user_id == user_id).all()


def delete_document(document_id: str, user_id: str, db: Session) -> dict:
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == user_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document introuvable"
        )

    if document.statut != DocumentStatut.en_attente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Impossible de supprimer un document déjà traité"
        )

    os.remove(document.url_fichier) if os.path.exists(document.url_fichier) else None
    db.delete(document)
    db.commit()
    return {"message": "Document supprimé avec succès"}


def get_documents_stagiaire(user_id: str, db: Session) -> list[Document]:
    return db.query(Document).filter(Document.user_id == user_id).all()


def update_statut_document(
    document_id: str,
    statut: DocumentStatut,
    commentaire: str,
    db: Session
) -> Document:
    document = db.query(Document).filter(Document.id == document_id).first()

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document introuvable"
        )

    document.statut = statut
    document.commentaire = commentaire
    db.commit()
    db.refresh(document)
    return document