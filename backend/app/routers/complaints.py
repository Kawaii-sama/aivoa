import random
import string
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app import models, schemas
from app.langgraph_workflow import run_complaint_analysis

router = APIRouter(prefix="/api/complaints", tags=["complaints"])


def _gen_reference_no() -> str:
    stamp = datetime.utcnow().strftime("%Y%m")
    suffix = "".join(random.choices(string.digits, k=4))
    return f"CC-{stamp}-{suffix}"


@router.get("", response_model=list[schemas.ComplaintOut])
def list_complaints(db: Session = Depends(get_db)):
    return db.query(models.Complaint).order_by(desc(models.Complaint.created_at)).all()


@router.post("", response_model=schemas.ComplaintOut)
def create_complaint(payload: schemas.ComplaintCreate, db: Session = Depends(get_db)):
    complaint = models.Complaint(
        reference_no=_gen_reference_no(),
        product_name=payload.product_name,
        batch_lot_no=payload.batch_lot_no,
        reporter_name=payload.reporter_name,
        reporter_contact=payload.reporter_contact,
        source_channel=payload.source_channel,
        description=payload.description,
        attachment_name=payload.attachment_name,
        status=models.ComplaintStatus.NEW,
    )
    db.add(complaint)
    db.commit()
    db.refresh(complaint)
    return complaint


@router.get("/{complaint_id}", response_model=schemas.ComplaintWithAnalysis)
def get_complaint(complaint_id: str, db: Session = Depends(get_db)):
    complaint = db.query(models.Complaint).filter(models.Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return complaint


@router.post("/{complaint_id}/analyze", response_model=schemas.AnalysisOut)
def analyze_complaint(complaint_id: str, db: Session = Depends(get_db)):
    complaint = db.query(models.Complaint).filter(models.Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    existing = (
        db.query(models.Complaint)
        .filter(models.Complaint.id != complaint_id)
        .order_by(desc(models.Complaint.created_at))
        .limit(50)
        .all()
    )
    existing_payload = [
        {"id": c.id, "product_name": c.product_name, "description": c.description}
        for c in existing
    ]

    result = run_complaint_analysis(
        complaint_id=complaint.id,
        product_name=complaint.product_name or "",
        batch_lot_no=complaint.batch_lot_no or "",
        reporter_name=complaint.reporter_name or "",
        reporter_contact=complaint.reporter_contact or "",
        description=complaint.description,
        existing_complaints=existing_payload,
    )

    analysis = models.ComplaintAnalysis(
        complaint_id=complaint.id,
        completeness_result=result.get("completeness_result"),
        summary=result.get("summary"),
        risk_result=result.get("risk_result"),
        duplicate_result=result.get("duplicate_result"),
        root_cause_result=result.get("root_cause_result"),
        capa_result=result.get("capa_result"),
        is_complete_enough=result.get("is_complete_enough", False),
        model_used=result.get("model_used"),
    )
    db.add(analysis)

    if not result.get("is_complete_enough"):
        complaint.status = models.ComplaintStatus.UNDER_REVIEW
    else:
        complaint.status = models.ComplaintStatus.AI_ANALYZED
        risk = (result.get("risk_result") or {}).get("risk_level", "unclassified")
        if risk in ("critical", "major", "minor"):
            complaint.risk_level = models.RiskLevel(risk)

    db.commit()
    db.refresh(analysis)
    return analysis