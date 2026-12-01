from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.dependencies import get_db

router = APIRouter(
    prefix="/health",
    tags=["Health"]
)


@router.get("/health")
async def health_check():
    return {"status": "healthy"}

@router.get("/health/database")
def health_check_db(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"database": "connected"}