import React from "react";
import { useDispatch } from "react-redux";
import { selectComplaint, loadComplaintDetail } from "../store/complaintsSlice";
import RiskBadge from "./RiskBadge";

const STATUS_LABELS = {
  new: "New",
  under_review: "Under Review",
  ai_analyzed: "AI Analyzed",
  capa_assigned: "CAPA Assigned",
  closed: "Closed",
};

function timeAgo(iso) {
  const diffMs = Date.now() - new Date(iso).getTime();
  const hours = Math.floor(diffMs / (1000 * 60 * 60));
  if (hours < 1) return "just now";
  if (hours < 24) return `${hours}h ago`;
  return `${Math.floor(hours / 24)}d ago`;
}

export default function ComplaintList({ items }) {
  const dispatch = useDispatch();

  if (!items.length) {
    return (
      <div className="empty-state">
        No complaints logged yet. Click "New Complaint" to record the first one.
      </div>
    );
  }

  const handleOpen = (id) => {
    dispatch(selectComplaint(id));
    dispatch(loadComplaintDetail(id));
  };

  return (
    <div className="record-list">
      {items.map((c) => (
        <div key={c.id} className="record-card" onClick={() => handleOpen(c.id)}>
          <div className={`record-stripe ${c.risk_level || "unclassified"}`} />
          <div className="record-body">
            <div>
              <div className="record-ref">{c.reference_no}</div>
              <div className="record-product">{c.product_name || "Product not specified"}</div>
              <div className="record-desc">{c.description}</div>
            </div>
            <div className="record-meta">
              <RiskBadge level={c.risk_level} />
              <span className="status-pill">{STATUS_LABELS[c.status] || c.status}</span>
              <span className="status-pill">{timeAgo(c.created_at)}</span>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
