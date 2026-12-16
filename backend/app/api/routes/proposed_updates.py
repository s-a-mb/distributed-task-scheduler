from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.proposed_update import ProposedUpdateRead
from app.services import proposed_update


router = APIRouter(
    prefix="/proposed-updates",
    tags=["Proposed Updates"]
)

@router.get(
    "",
    response_model=list[ProposedUpdateRead]
)
def get_proposed_updates(
    db: Session = Depends(get_db),
    review_status: str | None = Query(
        default=None,
        pattern="^(pending|approved|dismissed)$"
        ),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100)
):
    return proposed_update.get_proposed_updates(
        db=db,
        review_status=review_status,
        skip=skip,
        limit=limit
    )