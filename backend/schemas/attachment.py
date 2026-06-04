from pydantic import BaseModel
from datetime import datetime

class AttachmentBase(BaseModel):
    file_name: str
    file_path: str

class AttachmentOut(AttachmentBase):
    id: int
    complaint_id: int
    uploaded_at: datetime

    class Config:
        orm_mode = True
        from_attributes = True
