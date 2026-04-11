from fastapi import APIRouter, UploadFile, File
import os
from app.services.rag_service import process_file

router = APIRouter()

UPLOAD_DIR = "data"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    file_path = f"{UPLOAD_DIR}/{file.filename}"

    allowed_extensions = (".txt", ".pdf", ".csv")
    if not file.filename.endswith(allowed_extensions):
        return {"error": "Unsupported file type"}

    with open(file_path, "wb") as f:
        f.write(await file.read())

    process_file(file_path)

    return {"message": "File uploaded & ingested successfully"}