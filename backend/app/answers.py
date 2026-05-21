'''from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from datetime import datetime
from prisma import Prisma
from app.auth import get_current_user
from app.ai_evaluator import evaluate_answer

# Create router and Prisma instance
router = APIRouter()
db = Prisma()

# -------- Pydantic models --------
class AnswerCreate(BaseModel):
    questionId: int
    answerText: str

class AnswerOut(BaseModel):
    id: int
    userId: int
    questionId: int
    answerText: str
    score: int | None = None
    createdAt: datetime

# -------- Endpoints --------
@router.post("/", response_model=AnswerOut)
async def submit_answer(payload: AnswerCreate, current_user=Depends(get_current_user)):
    await db.connect()
    
    # Fetch question
    question = await db.question.find_unique(where={"id": payload.questionId})
    if not question:
        await db.disconnect()
        raise HTTPException(404, detail="Question not found")
    
    # Evaluate answer using AI
    score = await evaluate_answer(question.description, payload.answerText)
    
    # Save answer in DB
    a = await db.answer.create(
        data={
            "userId": current_user.id,
            "questionId": payload.questionId,
            "answerText": payload.answerText,
            "score": score,
        }
    )
    
    await db.disconnect()
    
    return AnswerOut(
        id=a.id,
        userId=a.userId,
        questionId=a.questionId,
        answerText=a.answerText,
        score=a.score,
         createdAt=a.createdAt,
    ) '''
# backend/app/answers.py
# backend/app/answers.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from datetime import datetime
from prisma import Prisma
from app.auth import get_current_user
from app.ai_evaluator import evaluate_answer

router = APIRouter()
db = Prisma()

# -------- Pydantic models --------
class AnswerCreate(BaseModel):
    questionId: int
    answerText: str

class AnswerOut(BaseModel):
    id: int
    userId: int
    questionId: int
    answerText: str
    score: int | None = None
    createdAt: datetime

# -------- Endpoints --------
@router.post("/", response_model=AnswerOut)
async def submit_answer(payload: AnswerCreate, current_user=Depends(get_current_user)):
    # ✅ No db.connect() / disconnect() needed here
    question = await db.question.find_unique(where={"id": payload.questionId})
    if not question:
        raise HTTPException(404, detail="Question not found")

    # Evaluate answer using AI
    score = await evaluate_answer(question.description, payload.answerText)

    # Save answer in DB
    a = await db.answer.create(
        data={
            "userId": current_user.id,
            "questionId": payload.questionId,
            "answerText": payload.answerText,
            "score": score,
        }
    )

    return AnswerOut(
        id=a.id,
        userId=a.userId,
        questionId=a.questionId,
        answerText=a.answerText,
        score=a.score,
        createdAt=a.createdAt,
    )
