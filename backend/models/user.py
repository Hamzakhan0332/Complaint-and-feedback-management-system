from sqlalchemy import Column, Integer, String, Enum as SQLEnum, Boolean, DateTime, func
from sqlalchemy.orm import relationship
from backend.database import Base
from backend.utils.enums import UserRole

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(SQLEnum(UserRole, values_callable=lambda x: [e.value for e in x]), default=UserRole.CITIZEN, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=func.now(), nullable=False)

    # Relationships
    complaints_submitted = relationship(
        "Complaint", 
        foreign_keys="[Complaint.citizen_id]", 
        back_populates="citizen",
        cascade="all, delete-orphan"
    )
    complaints_assigned = relationship(
        "Complaint", 
        foreign_keys="[Complaint.assigned_to]", 
        back_populates="assignee"
    )
    comments = relationship("Comment", back_populates="user", cascade="all, delete-orphan")
    status_logs = relationship("StatusLog", back_populates="changer")
