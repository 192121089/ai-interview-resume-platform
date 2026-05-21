from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from prisma import Prisma
from prisma.errors import UniqueViolationError

# ----------------- Routers -----------------
from app.auth import router as auth_router
from app.stats import router as stats_router
from app.questions import router as question_router
from app.interviews import router as interview_router
#from app import job_description

from app import answers
from app import resume
from app import job_description  # ✅ Add job description router

# ----------------- FastAPI app -----------------
app = FastAPI(title="AI Interview Platform Backend 🚀")
db = Prisma()

# -------- Include routers --------
app.include_router(auth_router, prefix="/auth", tags=["Auth"])
app.include_router(stats_router, prefix="/stats", tags=["Stats"])
app.include_router(question_router, prefix="/questions", tags=["Questions"])
app.include_router(interview_router, prefix="/interviews", tags=["Interviews"])
app.include_router(answers.router, prefix="/answers", tags=["Answers"])
app.include_router(resume.router, prefix="/resume", tags=["Resume"])
app.include_router(job_description.router, prefix="/jobs", tags=["Job Descriptions"])  # ✅ Added

# -------- Models for user creation --------
class UserCreate(BaseModel):
    email: str
    name: str | None = None

# -------- Startup & Shutdown events --------
@app.on_event("startup")
async def startup():
    await db.connect()

@app.on_event("shutdown")
async def shutdown():
    await db.disconnect()

# -------- Root endpoint --------
@app.get("/")
async def root():
    return {"message": "AI Interview Platform backend is running 🚀"}

# -------- User endpoints --------
@app.post("/users/")
async def create_user(user_data: UserCreate):
    try:
        user = await db.user.create(
            data={"email": user_data.email, "name": user_data.name}
        )
        return user
    except UniqueViolationError:
        raise HTTPException(
            status_code=400,
            detail=f"User with email {user_data.email} already exists"
        )

@app.get("/users/")
async def get_users():
    return await db.user.find_many()
