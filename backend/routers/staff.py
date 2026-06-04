from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.models.complaint import Complaint
from backend.schemas.complaint import ComplaintOut
from backend.utils.dependencies import require_staff

router = APIRouter(prefix="/api/staff", tags=["Staff Actions"])

@router.get("/complaints", response_model=list[ComplaintOut])
def get_assigned_complaints(
    current_user: User = Depends(require_staff),
    db: Session = Depends(get_db)
):
    """Retrieves all complaints assigned specifically to the logged-in staff member."""
    return db.query(Complaint).filter(Complaint.assigned_to == current_user.id).order_by(Complaint.created_at.desc()).all()
