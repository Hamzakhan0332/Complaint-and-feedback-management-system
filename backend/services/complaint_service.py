import os
import shutil
from datetime import datetime
from fastapi import UploadFile
from sqlalchemy.orm import Session
from backend.models.complaint import Complaint
from backend.models.status_log import StatusLog
from backend.models.attachment import Attachment
from backend.models.comment import Comment
from backend.utils.enums import ComplaintStatus

def log_status_change(db: Session, complaint_id: int, old_status: str | None, new_status: str, changed_by: int):
    """Saves a status change transaction into the audit log for visual timelines."""
    status_log = StatusLog(
        complaint_id=complaint_id,
        old_status=old_status,
        new_status=new_status,
        changed_by=changed_by
    )
    db.add(status_log)
    db.commit()

def save_attachment(db: Session, complaint_id: int, file: UploadFile) -> Attachment:
    """Safely saves binary stream uploads to a local uploads/ folder and logs the file reference."""
    # Ensure local directory exists in backend workspace
    upload_dir = "uploads"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
        
    file_name = file.filename
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    # Prefix filename to prevent storage collisions
    unique_filename = f"{timestamp}_{file_name}"
    file_path = os.path.join(upload_dir, unique_filename)
    
    # Copy file stream
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    attachment = Attachment(
        complaint_id=complaint_id,
        file_path=file_path,
        file_name=file_name
    )
    db.add(attachment)
    db.commit()
    db.refresh(attachment)
    return attachment
