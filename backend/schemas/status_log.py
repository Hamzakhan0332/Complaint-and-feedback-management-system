from pydantic import BaseModel
from datetime import datetime
from backend.schemas.user import UserOut

class StatusLogOut(BaseModel):
    id: int
    complaint_id: int
    old_status: str | None = None
    new_status: str
    changed_by: int
    changed_at: datetime
    changer: UserOut

    class Config:
        orm_mode = True
        from_attributes = True
