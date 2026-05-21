import os
import tempfile
import docx2txt
import fitz  # PyMuPDF for PDFs
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from prisma import Prisma
from app.auth import get_current_user

router = APIRouter()
db = Prisma()


@router.on_event("startup")
async def connect_db():
    if not db.is_connected():
        await db.connect()


@router.on_event("shutdown")
async def disconnect_db():
    if db.is_connected():
        await db.disconnect()


@router.post("/resume/upload")
async def upload_resume(file: UploadFile = File(...), current_user=Depends(get_current_user)):
    try:
        # Save file temporarily
        suffix = os.path.splitext(file.filename)[-1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name

        # Extract text based on file type
        text = ""
        if suffix.lower() == ".pdf":
            doc = fitz.open(tmp_path)
            for page in doc:
                text += page.get_text()
        elif suffix.lower() in [".docx", ".doc"]:
            text = docx2txt.process(tmp_path)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format. Upload PDF or DOCX.")

        os.remove(tmp_path)

        # Save extracted resume in DB
        resume = await db.resume.create(
            data={
                "filename": file.filename,
                "content": text,
                "userId": current_user.id,
            }
        )

        return {
            "message": "Resume uploaded and saved successfully",
            "resume_id": resume.id,
            "preview_text": text[:2000],
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
