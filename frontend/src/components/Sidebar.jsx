import React from "react";

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-mark">AIVOA</div>
        <div className="brand-sub">Complaint Intelligence</div>
      </div>

      <div className="nav-group">
        <div className="nav-label">Workspace</div>
        <button className="nav-item active">Complaint Register</button>
        <button className="nav-item">CAPA Tracker</button>
        <button className="nav-item">Analytics</button>
      </div>

      <div className="nav-group">
        <div className="nav-label">Reference</div>
        <button className="nav-item">Product Master</button>
        <button className="nav-item">Batch Records</button>
      </div>

      <div className="risk-legend">
        <div className="legend-row">
          <span className="legend-dot" style={{ background: "var(--critical)" }} />
          Critical — patient safety signal
        </div>
        <div className="legend-row">
          <span className="legend-dot" style={{ background: "var(--major)" }} />
          Major — quality / compliance impact
        </div>
        <div className="legend-row">
          <span className="legend-dot" style={{ background: "var(--minor)" }} />
          Minor — cosmetic / packaging
        </div>
      </div>
    </aside>
  );
}
