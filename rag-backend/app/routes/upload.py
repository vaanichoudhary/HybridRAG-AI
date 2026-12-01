import logging
import os
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.config import MAX_UPLOAD_MB
from app.db import get_db
from app.db_models import Document, User
from app.rate_limit import limiter
from app.services.rag_service import process_file

logger = logging.getLogger(__name__)

router = APIRouter()

UPLOAD_DIR = "data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {".txt", ".pdf", ".csv"}
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024


def _safe_extension(filename: str) -> str:
    _, ext = os.path.splitext(filename)
    ext = ext.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported file type. Use .txt, .pdf, or .csv")
    return ext


@router.post("/upload")
@limiter.limit("10/minute")
async def upload_file(
    request: Request,
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Extension allowlist only validates the filename, not the actual file content.
    # Good enough for a trusted demo; a hardened production system would also
    # sniff magic bytes before handing the file to the PDF/CSV parsers.
    ext = _safe_extension(file.filename or "")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file")
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail=f"File exceeds {MAX_UPLOAD_MB}MB limit")

    user_dir = os.path.join(UPLOAD_DIR, str(user.id))
    os.makedirs(user_dir, exist_ok=True)

    # Never trust the client-supplied filename for the on-disk path (path traversal).
    safe_name = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(user_dir, safe_name)

    with open(file_path, "wb") as f:
        f.write(content)

    try:
        process_file(user.id, file_path)
    except Exception:
        logger.exception("Failed to ingest upload for user_id=%s", user.id)
        raise HTTPException(status_code=500, detail="Failed to process file") from None
    finally:
        try:
            os.remove(file_path)
        except OSError:
            pass

    doc = Document(
        user_id=user.id,
        filename=(file.filename or safe_name)[:255],
        file_type=ext.lstrip("."),
    )
    db.add(doc)
    db.commit()

    return {"message": "File uploaded & ingested successfully"}
