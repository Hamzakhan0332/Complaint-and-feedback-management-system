from pydantic import BaseModel, Field
from datetime import datetime
from backend.utils.enums import ComplaintStatus
from backend.schemas.user import UserOut
from backend.schemas.category import CategoryOut
from backend.schemas.comment import CommentOut
from backend.schemas.attachment import AttachmentOut
from backend.schemas.status_log import StatusLogOut

class ComplaintBase(BaseModel):
    title: str = Field(..., max_length=200)
    description: str
    category_id: int

class ComplaintCreate(ComplaintBase):
    pass

class ComplaintStatusUpdate(BaseModel):
    status: ComplaintStatus

class ComplaintAssign(BaseModel):
    assigned_to: int

class ComplaintOut(ComplaintBase):
    id: int
    status: ComplaintStatus
    citizen_id: int
    assigned_to: int | None = None
    created_at: datetime
    updated_at: datetime
    
    category: CategoryOut | None = None
    citizen: UserOut | None = None
    assignee: UserOut | None = None

    class Config:
        orm_mode = True
        from_attributes = True

class ComplaintDetailOut(ComplaintOut):
    comments: list[CommentOut] = []
    attachments: list[AttachmentOut] = []
    status_logs: list[StatusLogOut] = []
