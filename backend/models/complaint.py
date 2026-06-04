from sqlalchemy import Column, Integer, String, Text, ForeignKey, Enum as SQLEnum, DateTime, func
from sqlalchemy.orm import relationship
from backend.database import Base
from backend.utils.enums import ComplaintStatus

class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    status = Column(SQLEnum(ComplaintStatus, values_callable=lambda x: [e.value for e in x]), default=ComplaintStatus.SUBMITTED, nullable=False)
    citizen_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    citizen = relationship("User", foreign_keys=[citizen_id], back_populates="complaints_submitted")
    assignee = relationship("User", foreign_keys=[assigned_to], back_populates="complaints_assigned")
    category = relationship("Category", back_populates="complaints")
    comments = relationship("Comment", back_populates="complaint", cascade="all, delete-orphan")
    attachments = relationship("Attachment", back_populates="complaint", cascade="all, delete-orphan")
    status_logs = relationship("StatusLog", back_populates="complaint", cascade="all, delete-orphan")
