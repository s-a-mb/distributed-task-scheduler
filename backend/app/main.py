
from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.dependencies import get_db

app = FastAPI(
    title="Task Runner API",
    description="API for scheduling and executing distributed tasks.",
    version="0.1.0",
)


@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/health/database")
def health_check_db(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"database": "connected"}