from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.core.database import get_db
from app.auth.dependencies import get_current_user, get_current_admin
from app.models.document import DocumentType
from app.models.user import User
from app.documents.schemas import DocumentOut, UpdateDocumentStatut
from app.documents import service

router = APIRouter()

@router.post("/upload", response_model=DocumentOut)
def upload_document(
    type: DocumentType = Form(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return service.upload_document(current_user.id, type, file, db)


@router.get("/mes-documents", response_model=List[DocumentOut])
def mes_documents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return service.get_mes_documents(current_user.id, db)


@router.delete("/{document_id}")
def delete_document(
    document_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return service.delete_document(str(document_id), str(current_user.id), db)


@router.get("/stagiaire/{user_id}", response_model=List[DocumentOut])
def documents_stagiaire(
    user_id: UUID,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.get_documents_stagiaire(str(user_id), db)


@router.put("/{document_id}/statut", response_model=DocumentOut)
def update_statut(
    document_id: UUID,
    request: UpdateDocumentStatut,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return service.update_statut_document(
        str(document_id),
        request.statut,
        request.commentaire,
        db
    )