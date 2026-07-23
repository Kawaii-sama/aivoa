import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import * as api from "../api/client";
import { SAMPLE_COMPLAINTS } from "../data/sampleComplaints";

export const loadComplaints = createAsyncThunk(
  "complaints/load",
  async (_, { rejectWithValue }) => {
    try {
      return await api.fetchComplaints();
    } catch (err) {
      return rejectWithValue(err.message);
    }
  }
);

export const loadComplaintDetail = createAsyncThunk(
  "complaints/loadDetail",
  async (id, { rejectWithValue }) => {
    try {
      return await api.fetchComplaint(id);
    } catch (err) {
      return rejectWithValue(err.message);
    }
  }
);

export const submitComplaint = createAsyncThunk(
  "complaints/submit",
  async (payload, { rejectWithValue }) => {
    try {
      return await api.createComplaint(payload);
    } catch (err) {
      return rejectWithValue(err.message);
    }
  }
);

export const runAnalysis = createAsyncThunk(
  "complaints/analyze",
  async (id, { rejectWithValue }) => {
    try {
      const analysis = await api.analyzeComplaint(id);
      return { id, analysis };
    } catch (err) {
      return rejectWithValue(err.message);
    }
  }
);

const complaintsSlice = createSlice({
  name: "complaints",
  initialState: {
    items: [],
    selectedId: null,
    selectedDetail: null,
    status: "idle", // idle | loading | succeeded | failed | offline
    analyzeStatus: "idle",
    error: null,
    isModalOpen: false,
  },
  reducers: {
    selectComplaint(state, action) {
      state.selectedId = action.payload;
    },
    clearSelection(state) {
      state.selectedId = null;
      state.selectedDetail = null;
    },
    openModal(state) {
      state.isModalOpen = true;
    },
    closeModal(state) {
      state.isModalOpen = false;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(loadComplaints.pending, (state) => {
        state.status = "loading";
      })
      .addCase(loadComplaints.fulfilled, (state, action) => {
        state.status = "succeeded";
        state.items = action.payload;
      })
      .addCase(loadComplaints.rejected, (state) => {
        // Backend not reachable (e.g. running frontend standalone for review) —
        // fall back to bundled sample data so the UI can still be demoed.
        state.status = "offline";
        state.items = SAMPLE_COMPLAINTS;
      })
      .addCase(loadComplaintDetail.fulfilled, (state, action) => {
        state.selectedDetail = action.payload;
      })
      .addCase(loadComplaintDetail.rejected, (state) => {
        const fallback = state.items.find((c) => c.id === state.selectedId);
        state.selectedDetail = fallback || null;
      })
      .addCase(submitComplaint.fulfilled, (state, action) => {
        state.items.unshift(action.payload);
        state.isModalOpen = false;
      })
      .addCase(runAnalysis.pending, (state) => {
        state.analyzeStatus = "loading";
      })
      .addCase(runAnalysis.fulfilled, (state, action) => {
        state.analyzeStatus = "succeeded";
        if (state.selectedDetail && state.selectedDetail.id === action.payload.id) {
          state.selectedDetail.analyses = [
            action.payload.analysis,
            ...(state.selectedDetail.analyses || []),
          ];
        }
      })
      .addCase(runAnalysis.rejected, (state) => {
        state.analyzeStatus = "failed";
      });
  },
});

export const { selectComplaint, clearSelection, openModal, closeModal } =
  complaintsSlice.actions;

export default complaintsSlice.reducer;
