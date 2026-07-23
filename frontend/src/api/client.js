import axios from "axios";

const client = axios.create({
  baseURL: "/api",
  headers: { "Content-Type": "application/json" },
});

export const fetchComplaints = () => client.get("/complaints").then((r) => r.data);

export const fetchComplaint = (id) => client.get(`/complaints/${id}`).then((r) => r.data);

export const createComplaint = (payload) =>
  client.post("/complaints", payload).then((r) => r.data);

export const analyzeComplaint = (id) =>
  client.post(`/complaints/${id}/analyze`).then((r) => r.data);

export default client;
