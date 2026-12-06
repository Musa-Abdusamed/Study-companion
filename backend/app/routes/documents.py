
import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
)
from sqlalchemy.orm import Session

from backend.app.config import settings
from backend.app.database import get_db
from backend.app.dependencies import (
    get_current_user,
    admin_required,
)
from backend.app.models.course import Course
from backend.app.models.document import Document
from backend.app.rag.engine import (
    ingest_document,
    delete_document_vectors,
)


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


# --------------------------------------------------
# UPLOAD AND INDEX DOCUMENT
# --------------------------------------------------

@router.post("/upload")
def upload_document(
    course_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(admin_required)
):
    original_filename = Path(file.filename or "").name

    if not original_filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename."
        )

    extension = Path(original_filename).suffix.lower()

    if extension not in [".pdf", ".txt"]:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported."
        )

    course = db.query(Course).filter(
        Course.id == course_id
    ).first()

    if not course:
        raise HTTPException(
            status_code=404,
            detail="Course not found."
        )

    unique_filename = f"{uuid4().hex}{extension}"
    file_path = settings.UPLOAD_DIR / unique_filename

    document_id = None

    try:
        # Save uploaded file
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Save document metadata
        document = Document(
            filename=original_filename,
            file_path=str(file_path),
            file_type=extension.replace(".", ""),
            course_id=course_id,
            uploaded_by=current_user.id
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        document_id = document.id

        # Extract, chunk, embed and index
        chunk_count = ingest_document(
            file_path=str(file_path),
            document_id=document_id,
            course_id=course_id,
            filename=original_filename
        )

        return {
            "message": "Document uploaded and indexed successfully.",
            "document_id": document_id,
            "filename": original_filename,
            "course_id": course_id,
            "chunks_created": chunk_count
        }

    except Exception as error:
        db.rollback()

        # Remove any partially indexed vectors
        if document_id is not None:
            try:
                delete_document_vectors(document_id)
            except Exception:
                pass

            # Remove document database record
            try:
                db.query(Document).filter(
                    Document.id == document_id
                ).delete(synchronize_session=False)
                db.commit()
            except Exception:
                db.rollback()

        # Remove uploaded file
        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(error)}"
        )

    finally:
        file.file.close()


# --------------------------------------------------
# LIST DOCUMENTS FOR A COURSE
# --------------------------------------------------

@router.get("/course/{course_id}")
def get_course_documents(
    course_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    course = db.query(Course).filter(
        Course.id == course_id
    ).first()

    if not course:
        raise HTTPException(
            status_code=404,
            detail="Course not found."
        )

    documents = db.query(Document).filter(
        Document.course_id == course_id
    ).all()

    return documents


# --------------------------------------------------
# DELETE DOCUMENT AND ITS VECTORS
# --------------------------------------------------

@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(admin_required)
):
    document = db.query(Document).filter(
        Document.id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    try:
        # Delete ChromaDB vectors
        delete_document_vectors(document.id)

        # Delete physical file
        file_path = Path(document.file_path)

        if file_path.exists():
            file_path.unlink()

        # Delete database record
        db.delete(document)
        db.commit()

        return {
            "message": "Document and its indexed content deleted successfully."
        }

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Could not delete document: {str(error)}"
        )
