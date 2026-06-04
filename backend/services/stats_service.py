from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.models.complaint import Complaint
from backend.models.category import Category
from backend.utils.enums import ComplaintStatus

def get_dashboard_stats(db: Session):
    """Calculates general aggregate metrics."""
    total = db.query(Complaint).count()
    
    # Active/Pending stages
    pending = db.query(Complaint).filter(Complaint.status.in_([
        ComplaintStatus.SUBMITTED, 
        ComplaintStatus.UNDER_REVIEW, 
        ComplaintStatus.ASSIGNED, 
        ComplaintStatus.IN_PROGRESS
    ])).count()
    
    resolved = db.query(Complaint).filter(Complaint.status == ComplaintStatus.RESOLVED).count()
    rejected = db.query(Complaint).filter(Complaint.status == ComplaintStatus.REJECTED).count()
    
    return {
        "total": total,
        "pending": pending,
        "resolved": resolved,
        "rejected": rejected
    }

def get_stats_by_category(db: Session):
    """Counts complaints grouped by their respective categories."""
    results = db.query(
        Category.name, 
        func.count(Complaint.id)
    ).outerjoin(Complaint, Complaint.category_id == Category.id).group_by(Category.name).all()
    
    return [{"category": r[0], "count": r[1]} for r in results]

def get_stats_by_status(db: Session):
    """Counts complaints grouped by their lifecycle status."""
    results = db.query(
        Complaint.status, 
        func.count(Complaint.id)
    ).group_by(Complaint.status).all()
    
    return [{"status": r[0].value if hasattr(r[0], "value") else str(r[0]), "count": r[1]} for r in results]

def get_recent_complaints(db: Session, limit: int = 10):
    """Retrieves the latest complaints ordered chronologically."""
    return db.query(Complaint).order_by(Complaint.created_at.desc()).limit(limit).all()
