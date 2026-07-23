import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    Column, String, Text, DateTime, Enum, ForeignKey, JSON, Boolean
)
from sqlalchemy.orm import relationship

from app.database import Base


def gen_id():
    return str(uuid.uuid4())


class ComplaintStatus(str, enum.Enum):
    NEW = "new"
    UNDER_REVIEW = "under_review"
    AI_ANALYZED = "ai_analyzed"
    CAPA_ASSIGNED = "capa_assigned"
    CLOSED = "closed"


class RiskLevel(str, enum.Enum):
    CRITICAL = "critical"
    MAJOR = "major"
    MINOR = "minor"
    UNCLASSIFIED = "unclassified"


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(String(36), primary_key=True, default=gen_id)
    reference_no = Column(String(32), unique=True, index=True)

    product_name = Column(String(255), nullable=True)
    batch_lot_no = Column(String(100), nullable=True)
    reporter_name = Column(String(255), nullable=True)
    reporter_contact = Column(String(255), nullable=True)
    source_channel = Column(String(50), default="manual")  # email, portal, manual, upload

    description = Column(Text, nullable=False)
    attachment_name = Column(String(255), nullable=True)

    status = Column(Enum(ComplaintStatus), default=ComplaintStatus.NEW)
    risk_level = Column(Enum(RiskLevel), default=RiskLevel.UNCLASSIFIED)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    analyses = relationship("ComplaintAnalysis", back_populates="complaint", cascade="all, delete-orphan")


class ComplaintAnalysis(Base):
    """Stores the output of a single LangGraph run for a complaint."""
    __tablename__ = "complaint_analyses"

    id = Column(String(36), primary_key=True, default=gen_id)
    complaint_id = Column(String(36), ForeignKey("complaints.id"), nullable=False)

    completeness_result = Column(JSON, nullable=True)
    summary = Column(Text, nullable=True)
    risk_result = Column(JSON, nullable=True)
    duplicate_result = Column(JSON, nullable=True)
    root_cause_result = Column(JSON, nullable=True)
    capa_result = Column(JSON, nullable=True)

    is_complete_enough = Column(Boolean, default=False)
    model_used = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    complaint = relationship("Complaint", back_populates="analyses")
