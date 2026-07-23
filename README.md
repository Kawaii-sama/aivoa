# AIVOA — AI-Powered Customer Complaint Management System

An AI-powered Customer Complaint Management module for the pharmaceutical
manufacturing industry (API & FDF), built as a QMS-style complaint register
with a LangGraph-orchestrated AI pipeline running on Groq.

## Stack

| Layer      | Technology |
|------------|------------|
| Frontend   | React + Redux Toolkit, Vite, Google Inter |
| Backend    | Python, FastAPI |
| AI Agents  | LangGraph |
| LLMs       | Groq — `gemma2-9b-it` (primary), `llama-3.3-70b-versatile` (root cause / CAPA reasoning) |
| Database   | PostgreSQL (MySQL also supported — see below) |

## What it does

A customer complaint (email, portal submission, or manual entry) is logged into
a central register. Each complaint can be run through an AI analysis pipeline
built as a LangGraph state machine, made up of six agent steps:

1. **Completeness Checker** — flags whether the complaint has enough
   information (product, batch/lot, description) to investigate. If not,
   the graph short-circuits and the complaint is routed to manual follow-up
   instead of continuing.
2. **Complaint Summary** — a concise, factual restatement for reviewers.
3. **AI Risk Classification** — critical / major / minor, using pharma QMS
   severity conventions (patient safety signal vs. quality/compliance impact
   vs. cosmetic/packaging).
4. **Duplicate Complaint Detection** — compares the new complaint against
   recent complaints in the register to flag likely repeats of the same
   batch/product issue.
5. **Root Cause Recommendation** — ranks likely root cause categories
   (manufacturing deviation, raw material/supplier, packaging, labeling,
   cold-chain/distribution, analytical error, customer handling).
6. **CAPA Recommendation** — drafts an immediate correction, corrective
   action, preventive action, and verification method.

See `backend/app/langgraph_workflow.py` for the graph definition — it's the
core of the "AI agent" part of the system.

## Project structure

```
aivoa/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI app + CORS
│   │   ├── config.py               # env-based settings
│   │   ├── database.py             # SQLAlchemy engine/session
│   │   ├── models.py                # Complaint, ComplaintAnalysis ORM models
│   │   ├── schemas.py                # Pydantic request/response models
│   │   ├── groq_client.py            # Groq API wrapper (JSON + text modes)
│   │   ├── langgraph_workflow.py      # The LangGraph state machine
│   │   └── routers/complaints.py       # REST endpoints
│   ├── seed_data.py                     # sample pharma complaints for demo
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── store/                  # Redux slice + store
│   │   ├── api/client.js            # Axios client
│   │   ├── components/              # Sidebar, ComplaintList, Detail drawer, AI panel, New Complaint form
│   │   └── data/sampleComplaints.js  # offline fallback demo data
│   └── package.json
└── docker-compose.yml               # Postgres + backend
```

## Setup

### 1. Database

**Option A — Docker (Postgres, recommended):**
```bash
docker compose up -d db
```
This starts Postgres on `localhost:5432` with user/db `aivoa`/`aivoa`.

**Option B — MySQL instead:** install `PyMySQL` (`pip install pymysql`) and set
`DATABASE_URL=mysql+pymysql://user:pass@localhost:3306/aivoa` in `.env`. The
SQLAlchemy models are database-agnostic and require no code changes.

**Option C — quick local demo (SQLite):** set
`DATABASE_URL=sqlite:///./aivoa.db` in `.env` — no server needed. (This is
what we used to smoke-test the API while building this.)

### 2. Backend

```bash
cd backend
python -m venv venv && source venv/bin/activate   # or venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env
# edit .env: add your GROQ_API_KEY (create one at https://console.groq.com)
python seed_data.py     # optional: populate sample pharma complaints
uvicorn app.main:app --reload
```
API is live at `http://localhost:8000` (interactive docs at `/docs`).

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```
App is live at `http://localhost:5173` and proxies `/api` to the backend.

> If the backend isn't running, the UI still loads with bundled sample
> complaints (`src/data/sampleComplaints.js`) so the register is reviewable
> standalone — the AI Analysis actions just won't have a live backend to hit.

## Using it

1. Click **+ New Complaint** to log one (or use the seeded sample data).
2. Click a complaint card to open its record.
3. Click **Run AI Analysis** to execute the LangGraph pipeline. Each agent
   step's output renders as its own section — completeness, summary, risk,
   duplicates, root cause, CAPA.
4. If the completeness checker flags the complaint as incomplete, the graph
   stops there — no further steps run until it has enough information.

## Design notes

- Reference numbers and batch/lot codes are rendered in monospace to read
  like a QMS document-control stamp, since this is meant to sit inside a
  regulated pharma workflow, not a generic support-ticket UI.
- Risk level is shown as a left-edge color stripe on each record — critical
  (red), major (amber), minor (sage) — so risk triage is scannable at a
  glance across the whole register.
- `gemma2-9b-it` is used for the cheaper structured tasks (completeness,
  summary, risk, duplicates); `llama-3.3-70b-versatile` is used for root
  cause and CAPA, which benefit from broader reasoning.

## What's not implemented (out of scope per the brief)

- Production-grade OCR/document parsing for uploaded complaint PDFs/emails —
  the brief explicitly says this isn't required. `attachment_name` is stored
  as a reference field only.
- Authentication/RBAC — not requested in the brief; would be a natural next
  step (reviewer vs. QA approver vs. read-only roles) for a production QMS.
- A real embeddings-based duplicate detector — duplicate detection currently
  asks the LLM to compare against recent complaints directly, which works
  well at demo scale but would want a vector index (e.g. pgvector) for a
  larger complaint history.
