from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.models.complaint import Complaint
from backend.models.category import Category
from backend.models.comment import Comment
from backend.schemas.complaint import ComplaintOut, ComplaintDetailOut
from backend.schemas.comment import CommentCreate, CommentOut
from backend.services.complaint_service import log_status_change, save_attachment
from backend.utils.dependencies import get_current_user, require_citizen, get_current_active_user, require_admin
from backend.utils.enums import ComplaintStatus, UserRole

router = APIRouter(prefix="/api/complaints", tags=["Complaints"])

@router.post("/", response_model=ComplaintOut, status_code=status.HTTP_201_CREATED)
def create_complaint(
    title: str = Form(...),
    description: str = Form(...),
    category_id: int = Form(...),
    file: UploadFile | None = File(None),
    current_user: User = Depends(require_citizen),
    db: Session = Depends(get_db)
):
    """Enables citizens to submit a new complaint. Supports optional multipart evidence uploads."""
    cat = db.query(Category).filter(Category.id == category_id).first()
    if not cat:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Specified category does not exist."
        )
        
    complaint = Complaint(
        title=title,
        description=description,
        category_id=category_id,
        citizen_id=current_user.id,
        status=ComplaintStatus.SUBMITTED
    )
    db.add(complaint)
    db.commit()
    db.refresh(complaint)
    
    # Audit log the initiation
    log_status_change(db, complaint.id, None, ComplaintStatus.SUBMITTED.value, current_user.id)
    
    # Save evidence attachment if present
    if file and file.filename:
        save_attachment(db, complaint.id, file)
        
    # Re-query to load relationships (category, attachments, etc.)
    return db.query(Complaint).filter(Complaint.id == complaint.id).first()

@router.get("/", response_model=list[ComplaintOut])
def list_complaints(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Lists complaints. Filters dynamically by role (Citizens see own, Staff see assigned, Admins see all)."""
    if current_user.role == UserRole.CITIZEN:
        return db.query(Complaint).filter(Complaint.citizen_id == current_user.id).order_by(Complaint.created_at.desc()).all()
    elif current_user.role == UserRole.STAFF:
        return db.query(Complaint).filter(Complaint.assigned_to == current_user.id).order_by(Complaint.created_at.desc()).all()
    else:
        # Admin
        return db.query(Complaint).order_by(Complaint.created_at.desc()).all()

@router.get("/{id}", response_model=ComplaintDetailOut)
def get_complaint_detail(
    id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Retrieves deep relational detail of a single complaint, including audits, comments, and attachments."""
    complaint = db.query(Complaint).filter(Complaint.id == id).first()
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Complaint ticket not found."
        )
        
    # Authorization checks
    if current_user.role == UserRole.CITIZEN and complaint.citizen_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Unauthorized. You do not own this complaint."
        )
    if current_user.role == UserRole.STAFF and complaint.assigned_to != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Unauthorized. This complaint is not assigned to you."
        )
        
    return complaint

@router.put("/{id}/status", response_model=ComplaintOut)
def update_complaint_status(
    id: int,
    status_update: dict,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Updates complaint lifecycle stage (Staff can update assigned tickets, Admins can update any)."""
    if current_user.role not in [UserRole.STAFF, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Action forbidden. Requires Staff or Admin status."
        )
        
    complaint = db.query(Complaint).filter(Complaint.id == id).first()
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Complaint ticket not found."
        )
        
    if current_user.role == UserRole.STAFF and complaint.assigned_to != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="You are only authorized to update complaints assigned specifically to you."
        )
        
    new_status_str = status_update.get("status")
    if not new_status_str:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Missing 'status' property in payload."
        )
        
    try:
        new_status = ComplaintStatus(new_status_str)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=f"Invalid status. Allowed values are: {[s.value for s in ComplaintStatus]}"
        )
        
    old_status = complaint.status.value if complaint.status else None
    complaint.status = new_status
    db.commit()
    db.refresh(complaint)
    
    # Record update to audit trail
    log_status_change(db, complaint.id, old_status, new_status.value, current_user.id)
    
    return complaint

@router.post("/{id}/comment", response_model=CommentOut)
def add_comment(
    id: int,
    comment_in: CommentCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Adds a clarification comment / remark to a complaint ticket."""
    complaint = db.query(Complaint).filter(Complaint.id == id).first()
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Complaint ticket not found."
        )
        
    # Authorization checks
    if current_user.role == UserRole.CITIZEN and complaint.citizen_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Unauthorized. You do not own this complaint."
        )
    if current_user.role == UserRole.STAFF and complaint.assigned_to != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Unauthorized. This complaint is not assigned to you."
        )
        
    comment = Comment(
        complaint_id=id,
        user_id=current_user.id,
        message=comment_in.message
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment

@router.delete("/{id}", status_code=status.HTTP_200_OK)
def delete_complaint(
    id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Deletes a complaint ticket completely (Admin-only)."""
    complaint = db.query(Complaint).filter(Complaint.id == id).first()
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Complaint ticket not found."
        )
        
    db.delete(complaint)
    db.commit()
    return {"detail": f"Complaint #{id} deleted successfully."}
