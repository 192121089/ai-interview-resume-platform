from fastapi import APIRouter, Depends
from prisma import Prisma
from app.auth import get_current_user

router = APIRouter()
db = Prisma()

# -------- Startup & Shutdown --------
@router.on_event("startup")
async def connect_db():
    await db.connect()

@router.on_event("shutdown")
async def disconnect_db():
    await db.disconnect()

# -------- Add QA History --------
@router.post("/add")
async def add_qa_history(question: str, answer: str, score: int, current_user=Depends(get_current_user)):
    history = await db.qahistory.create(
        data={
            "question": question,
            "answer": answer,
            "score": score,
            "userId": current_user.id
        }
    )
    return history

# -------- Get QA History --------
@router.get("/")
async def get_qa_history(current_user=Depends(get_current_user)):
    return await db.qahistory.find_many(where={"userId": current_user.id})
