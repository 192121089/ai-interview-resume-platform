import os
import tempfile
import docx2txt
import fitz  # PyMuPDF for PDFs
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from prisma import Prisma
from app.auth import get_current_user

router = APIRouter()
db = Prisma()

# -------- Upload Resume Endpoint --------
@router.post("/upload")
async def upload_resume(file: UploadFile = File(...), current_user=Depends(get_current_user)):
    try:
        # Save file temporarily
        suffix = os.path.splitext(file.filename)[-1].lower()
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name

        # Extract text
        text = ""
        if suffix == ".pdf":
            with fitz.open(tmp_path) as doc:
                for page in doc:
                    text += page.get_text()
        elif suffix in [".docx", ".doc"]:
            text = docx2txt.process(tmp_path)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format. Upload PDF or DOCX.")

        # Clean up
        os.remove(tmp_path)

        # Save resume in DB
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
            "preview_text": text[:2000],  # Show only first 2000 chars
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing resume: {str(e)}")
