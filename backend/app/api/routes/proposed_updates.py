from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.proposed_update import ProposedUpdateRead
from app.services import proposed_update

from app.utils.http import raise_not_found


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

@router.post(
    "/{proposal_id}/approve",
    response_model=ProposedUpdateRead
)
# POST as this action causes an ApplicationEvent to be created 
def approve_proposed_update(
    proposal_id: UUID,
    db: Session = Depends(get_db)
):
    proposal = proposed_update.approve_proposal(
        db=db,
        proposal_id=proposal_id
    )

    if proposal is None:
        raise_not_found("Proposed update not found")

    return proposal

@router.patch(
    "/{proposal_id}/dismiss",
    response_model=ProposedUpdateRead
)
def dismiss_proposed_update(
    proposal_id: UUID,
    db: Session = Depends(get_db)
):
    proposal = proposed_update.dismiss_proposal(
        db=db,
        proposal_id=proposal_id
    )

    if proposal is None:
        raise_not_found("Proposed update not found")

    return proposal