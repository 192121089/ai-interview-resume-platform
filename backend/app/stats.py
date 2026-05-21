# backend/app/stats.py
from fastapi import APIRouter, Depends
from prisma import Prisma
from app.auth import get_current_user, UserOut

router = APIRouter()
db = Prisma()

@router.get("/stats")
async def stats(current_user: UserOut = Depends(get_current_user)):
    # Connect to DB
    await db.connect()
    
    total_users = await db.user.count()
    total_questions = await db.question.count()  # make sure you have a Question model
    
    await db.disconnect()
    
    return {
        "total_users": total_users,
        "total_questions": total_questions
    }
