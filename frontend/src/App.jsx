import React, { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import Sidebar from "./components/Sidebar";
import ComplaintList from "./components/ComplaintList";
import NewComplaintModal from "./components/NewComplaintModal";
import ComplaintDetail from "./components/ComplaintDetail";
import { loadComplaints, openModal } from "./store/complaintsSlice";

export default function App() {
  const dispatch = useDispatch();
  const { items, status, isModalOpen, selectedId } = useSelector((s) => s.complaints);

  useEffect(() => {
    dispatch(loadComplaints());
  }, [dispatch]);

  return (
    <div className="app-shell">
      <Sidebar />
      <main className="main">
        <div className="page-header">
          <div>
            <div className="page-title">Complaint Register</div>
            <div className="page-subtitle">
              {status === "offline"
                ? "Showing sample data — backend not reachable at /api"
                : "Customer complaints for pharmaceutical manufacturing (API & FDF)"}
            </div>
          </div>
          <button className="btn-primary" onClick={() => dispatch(openModal())}>
            + New Complaint
          </button>
        </div>

        {status === "loading" ? (
          <div className="empty-state">Loading complaint register…</div>
        ) : (
          <ComplaintList items={items} />
        )}
      </main>

      {isModalOpen && <NewComplaintModal />}
      {selectedId && <ComplaintDetail />}
    </div>
  );
}
