import React from "react";
import { useDispatch, useSelector } from "react-redux";
import { clearSelection, runAnalysis } from "../store/complaintsSlice";
import RiskBadge from "./RiskBadge";
import AIAnalysisPanel from "./AIAnalysisPanel";

export default function ComplaintDetail() {
  const dispatch = useDispatch();
  const detail = useSelector((s) => s.complaints.selectedDetail);
  const analyzeStatus = useSelector((s) => s.complaints.analyzeStatus);

  if (!detail) return null;

  const latestAnalysis = detail.analyses?.[0];

  return (
    <div className="overlay" onClick={() => dispatch(clearSelection())}>
      <div className="drawer" onClick={(e) => e.stopPropagation()}>
        <div className="drawer-header">
          <div>
            <div className="page-title" style={{ fontSize: 19 }}>
              {detail.product_name || "Product not specified"}
            </div>
            <div className="page-subtitle">
              Reported via {detail.source_channel} · {new Date(detail.created_at).toLocaleString()}
            </div>
          </div>
          <button className="close-btn" onClick={() => dispatch(clearSelection())}>
            ×
          </button>
        </div>

        <div className="stamp">
          REF {detail.reference_no} &nbsp;|&nbsp; BATCH/LOT {detail.batch_lot_no || "—"} &nbsp;|&nbsp;{" "}
          <RiskBadge level={detail.risk_level} />
        </div>

        <div className="section">
          <div className="section-title">Reported Details</div>
          <div className="section-body">
            <div className="field-row">
              <span className="field-label">Reporter</span>
              <span>{detail.reporter_name || "—"}</span>
            </div>
            <div className="field-row">
              <span className="field-label">Contact</span>
              <span>{detail.reporter_contact || "—"}</span>
            </div>
            <div className="field-row">
              <span className="field-label">Attachment</span>
              <span>{detail.attachment_name || "None"}</span>
            </div>
            <div style={{ marginTop: 10 }}>{detail.description}</div>
          </div>
        </div>

        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", margin: "16px 0" }}>
          <div className="section-title" style={{ margin: 0 }}>
            AI Analysis
          </div>
          <button
            className="btn-primary"
            disabled={analyzeStatus === "loading"}
            onClick={() => dispatch(runAnalysis(detail.id))}
          >
            {analyzeStatus === "loading" ? (
              <span className="loading-dots">Running LangGraph workflow</span>
            ) : latestAnalysis ? (
              "Re-run Analysis"
            ) : (
              "Run AI Analysis"
            )}
          </button>
        </div>

        {latestAnalysis ? (
          <AIAnalysisPanel analysis={latestAnalysis} />
        ) : (
          <div className="empty-state">
            No AI analysis has been run yet for this complaint.
          </div>
        )}
      </div>
    </div>
  );
}
