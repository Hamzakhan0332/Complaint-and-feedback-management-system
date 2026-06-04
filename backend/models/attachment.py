from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship
from backend.database import Base

class Attachment(Base):
    __tablename__ = "attachments"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False)
    file_path = Column(String(255), nullable=False)
    file_name = Column(String(100), nullable=False)
    uploaded_at = Column(DateTime, default=func.now(), nullable=False)

    # Relationships
    complaint = relationship("Complaint", back_populates="attachments")
