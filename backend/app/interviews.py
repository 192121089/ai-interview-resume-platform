from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from datetime import datetime
from app.auth import get_current_user, admin_only
from prisma import Prisma

router = APIRouter()
db = Prisma()

class InterviewCreate(BaseModel):
    title: str
    questionIds: list[int]
    assignedTo: int

class InterviewOut(BaseModel):
    id: int
    title: str
    questions: list[int]
    assignedTo: int
    createdAt: datetime

@router.post("/", response_model=InterviewOut)
async def create_interview(payload: InterviewCreate, current_user = Depends(admin_only)):
    await db.connect()
    interview = await db.interview.create(
        data={
            "title": payload.title,
            "questions": payload.questionIds,
            "assignedTo": payload.assignedTo
        }
    )
    await db.disconnect()
    return InterviewOut(
        id=interview.id,
        title=interview.title,
        questions=interview.questions,
        assignedTo=interview.assignedTo,
        createdAt=interview.createdAt
    )
