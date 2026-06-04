from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.schemas.complaint import ComplaintOut
from backend.utils.dependencies import require_staff_or_admin
from backend.services.stats_service import (
    get_dashboard_stats, 
    get_stats_by_category, 
    get_stats_by_status, 
    get_recent_complaints
)

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard / Stats"])

@router.get("/stats")
def read_stats(
    current_user: User = Depends(require_staff_or_admin),
    db: Session = Depends(get_db)
):
    """Retrieves general aggregates of total, pending, resolved, and rejected tickets."""
    return get_dashboard_stats(db)

@router.get("/by-category")
def read_by_category(
    current_user: User = Depends(require_staff_or_admin),
    db: Session = Depends(get_db)
):
    """Retrieves counts grouped by categories to plot category share charts."""
    return get_stats_by_category(db)

@router.get("/by-status")
def read_by_status(
    current_user: User = Depends(require_staff_or_admin),
    db: Session = Depends(get_db)
):
    """Retrieves counts grouped by statuses to plot volume lifecycle charts."""
    return get_stats_by_status(db)

@router.get("/recent", response_model=list[ComplaintOut])
def read_recent(
    current_user: User = Depends(require_staff_or_admin),
    db: Session = Depends(get_db)
):
    """Retrieves the 10 most recent complaints submitted to the system."""
    return get_recent_complaints(db)
