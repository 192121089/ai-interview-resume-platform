from fastapi import APIRouter, HTTPException
from prisma import Prisma

router = APIRouter()
db = Prisma()

@router.post("/add_job_description")
async def add_job_description(title: str, content: str):
    try:
        await db.connect()
        job = await db.jobdescription.create(
            data={
                "title": title,
                "content": content
            }
        )
        return job
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        await db.disconnect()

@router.get("/job_descriptions")
async def get_job_descriptions():
    try:
        await db.connect()
        jobs = await db.jobdescription.find_many()
        return jobs
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        await db.disconnect()
