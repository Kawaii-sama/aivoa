import React, { useState } from "react";
import { useDispatch } from "react-redux";
import { closeModal, submitComplaint } from "../store/complaintsSlice";

const initial = {
  product_name: "",
  batch_lot_no: "",
  reporter_name: "",
  reporter_contact: "",
  source_channel: "manual",
  description: "",
};

export default function NewComplaintModal() {
  const dispatch = useDispatch();
  const [form, setForm] = useState(initial);
  const [submitting, setSubmitting] = useState(false);

  const update = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.description.trim()) return;
    setSubmitting(true);
    await dispatch(submitComplaint(form));
    setSubmitting(false);
  };

  return (
    <div className="overlay" onClick={() => dispatch(closeModal())}>
      <div
        className="drawer"
        style={{ width: 560 }}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="drawer-header">
          <div>
            <div className="page-title" style={{ fontSize: 19 }}>
              Log New Complaint
            </div>
            <div className="page-subtitle">
              Capture the details as reported. AI analysis runs after submission.
            </div>
          </div>
          <button className="close-btn" onClick={() => dispatch(closeModal())}>
            ×
          </button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="form-grid">
            <div className="form-field">
              <label>Product Name</label>
              <input
                value={form.product_name}
                onChange={update("product_name")}
                placeholder="e.g. Metformin HCl 500mg Tablets"
              />
            </div>
            <div className="form-field">
              <label>Batch / Lot No.</label>
              <input
                value={form.batch_lot_no}
                onChange={update("batch_lot_no")}
                placeholder="e.g. MET-2026-0114"
              />
            </div>
            <div className="form-field">
              <label>Reporter Name</label>
              <input value={form.reporter_name} onChange={update("reporter_name")} />
            </div>
            <div className="form-field">
              <label>Reporter Contact</label>
              <input
                value={form.reporter_contact}
                onChange={update("reporter_contact")}
                placeholder="email or phone"
              />
            </div>
            <div className="form-field">
              <label>Source Channel</label>
              <select value={form.source_channel} onChange={update("source_channel")}>
                <option value="manual">Manual Entry</option>
                <option value="email">Email</option>
                <option value="portal">Customer Portal</option>
                <option value="upload">Document Upload</option>
              </select>
            </div>
            <div className="form-field full">
              <label>Complaint Description</label>
              <textarea
                value={form.description}
                onChange={update("description")}
                placeholder="Describe the reported issue in full detail — the more context, the better the AI completeness check and downstream analysis."
                required
              />
            </div>
          </div>

          <div className="modal-actions">
            <button
              type="button"
              className="btn-secondary"
              onClick={() => dispatch(closeModal())}
            >
              Cancel
            </button>
            <button type="submit" className="btn-primary" disabled={submitting}>
              {submitting ? "Submitting…" : "Submit Complaint"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
