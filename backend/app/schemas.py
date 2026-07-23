from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel


class ComplaintCreate(BaseModel):
    product_name: Optional[str] = None
    batch_lot_no: Optional[str] = None
    reporter_name: Optional[str] = None
    reporter_contact: Optional[str] = None
    source_channel: str = "manual"
    description: str
    attachment_name: Optional[str] = None


class ComplaintOut(BaseModel):
    id: str
    reference_no: str
    product_name: Optional[str]
    batch_lot_no: Optional[str]
    reporter_name: Optional[str]
    reporter_contact: Optional[str]
    source_channel: str
    description: str
    attachment_name: Optional[str]
    status: str
    risk_level: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AnalysisOut(BaseModel):
    model_config = {"protected_namespaces": (), "from_attributes": True}

    id: str
    complaint_id: str
    completeness_result: Optional[Any]
    summary: Optional[str]
    risk_result: Optional[Any]
    duplicate_result: Optional[Any]
    root_cause_result: Optional[Any]
    capa_result: Optional[Any]
    is_complete_enough: bool
    model_used: Optional[str]
    created_at: datetime


class ComplaintWithAnalysis(ComplaintOut):
    analyses: list[AnalysisOut] = []
