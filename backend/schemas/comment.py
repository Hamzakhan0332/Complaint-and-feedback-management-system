from pydantic import BaseModel
from datetime import datetime
from backend.schemas.user import UserOut

class CommentBase(BaseModel):
    message: str

class CommentCreate(CommentBase):
    pass

class CommentOut(CommentBase):
    id: int
    complaint_id: int
    user_id: int
    created_at: datetime
    user: UserOut

    class Config:
        orm_mode = True
        from_attributes = True
