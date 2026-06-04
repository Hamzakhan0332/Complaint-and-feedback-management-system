from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.models.complaint import Complaint
from backend.models.category import Category
from backend.schemas.complaint import ComplaintOut
from backend.schemas.user import UserOut, UserRoleUpdate
from backend.schemas.category import CategoryCreate, CategoryOut
from backend.utils.dependencies import require_admin, get_current_active_user
from backend.utils.enums import UserRole, ComplaintStatus
from backend.services.complaint_service import log_status_change

router = APIRouter(prefix="/api/admin", tags=["Admin Actions"])

@router.get("/complaints", response_model=list[ComplaintOut])
def get_all_complaints(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Retrieves all complaints in the database (Admin only)."""
    return db.query(Complaint).order_by(Complaint.created_at.desc()).all()

@router.put("/complaints/{id}/assign", response_model=ComplaintOut)
def assign_complaint(
    id: int,
    assignment: dict,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Assigns a complaint ticket to a staff responder, auto-updating ticket state to 'assigned'."""
    complaint = db.query(Complaint).filter(Complaint.id == id).first()
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Complaint ticket not found."
        )
        
    staff_id = assignment.get("assigned_to")
    if not staff_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Missing required field 'assigned_to'."
        )
        
    staff_user = db.query(User).filter(User.id == staff_id).first()
    if not staff_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Staff user with this ID does not exist."
        )
    if staff_user.role != UserRole.STAFF:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Designated assignee is not a Staff member."
        )
        
    old_status = complaint.status.value if complaint.status else None
    complaint.assigned_to = staff_id
    complaint.status = ComplaintStatus.ASSIGNED
    db.commit()
    db.refresh(complaint)
    
    # Audit log this action
    log_status_change(db, complaint.id, old_status, ComplaintStatus.ASSIGNED.value, current_user.id)
    
    return complaint

@router.get("/users", response_model=list[UserOut])
def list_users(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Lists all users in the system sorted by role and name (Admin only)."""
    return db.query(User).order_by(User.role.asc(), User.name.asc()).all()

@router.put("/users/{id}/role", response_model=UserOut)
def update_user_role(
    id: int,
    role_update: UserRoleUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Modifies a user's system role (Admin only)."""
    user = db.query(User).filter(User.id == id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="User not found."
        )
        
    # Prevent admin from changing their own role to avoid lockouts
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Safety lock: Admins cannot modify their own system role."
        )
        
    user.role = role_update.role
    db.commit()
    db.refresh(user)
    return user

@router.put("/users/{id}/status", response_model=UserOut)
def toggle_user_active(
    id: int,
    status_update: dict,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Enables/Disables a user's account to control access (Admin only)."""
    user = db.query(User).filter(User.id == id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="User not found."
        )
        
    is_active = status_update.get("is_active")
    if is_active is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Missing required boolean field 'is_active'."
        )
        
    # Prevent self-deactivation
    if user.id == current_user.id and not is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Safety lock: You cannot deactivate your own active admin session."
        )
        
    user.is_active = bool(is_active)
    db.commit()
    db.refresh(user)
    return user

@router.get("/categories", response_model=list[CategoryOut])
def get_categories(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Lists all available ticket categories."""
    return db.query(Category).order_by(Category.name.asc()).all()

@router.post("/categories", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category(
    category_in: CategoryCreate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Creates a new category for classification (Admin only)."""
    existing = db.query(Category).filter(Category.name == category_in.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Category with this name already exists."
        )
        
    category = Category(
        name=category_in.name,
        description=category_in.description
    )
    db.add(category)
    db.commit()
    db.refresh(category)
    return category
