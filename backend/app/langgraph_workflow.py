"""
LangGraph workflow for the AI-Powered Customer Complaint Management System.

Flow:
  START -> completeness_check --(complete)--> summarize -> risk_classify
              |                                              |
              +--(incomplete)--> END (flag for more info)    v
                                                        duplicate_detect
                                                              |
                                                              v
                                                          root_cause
                                                              |
                                                              v
                                                        capa_recommend -> END

Each node calls Groq's gemma2-9b-it (fast, cheap) for structured tasks, and can
fall back to llama-3.3-70b-versatile for anything needing more context/reasoning
(root cause + CAPA, which benefit from broader QMS knowledge).
"""
from typing import TypedDict, Optional, Any, List
from langgraph.graph import StateGraph, END

from app.groq_client import call_json, call_text
from app.config import settings


class ComplaintState(TypedDict, total=False):
    complaint_id: str
    product_name: Optional[str]
    batch_lot_no: Optional[str]
    reporter_name: Optional[str]
    reporter_contact: Optional[str]
    description: str
    existing_complaints: List[dict]  # [{id, product_name, description}, ...] for duplicate check

    completeness_result: dict
    is_complete_enough: bool
    summary: str
    risk_result: dict
    duplicate_result: dict
    root_cause_result: dict
    capa_result: dict
    model_used: str


# ---------------------------------------------------------------------------
# Nodes
# ---------------------------------------------------------------------------

def completeness_check(state: ComplaintState) -> ComplaintState:
    system = (
        "You are a Quality Management System (QMS) assistant for a pharmaceutical "
        "manufacturer, reviewing incoming customer complaints for API/FDF products. "
        "Determine whether the complaint has enough information to proceed with "
        "an investigation. Required fields, when relevant: product name, batch/lot "
        "number, a clear description of the defect/issue, and reporter contact info."
    )
    user = (
        f"Product name: {state.get('product_name') or 'NOT PROVIDED'}\n"
        f"Batch/Lot No: {state.get('batch_lot_no') or 'NOT PROVIDED'}\n"
        f"Reporter name: {state.get('reporter_name') or 'NOT PROVIDED'}\n"
        f"Reporter contact: {state.get('reporter_contact') or 'NOT PROVIDED'}\n"
        f"Complaint description: {state['description']}\n\n"
        'Return JSON: {"is_complete": bool, "missing_fields": [string], '
        '"reasoning": string}'
    )
    result = call_json(system, user)
    state["completeness_result"] = result
    state["is_complete_enough"] = bool(result.get("is_complete", False))
    return state


def route_after_completeness(state: ComplaintState) -> str:
    return "summarize" if state.get("is_complete_enough") else "end_incomplete"


def summarize(state: ComplaintState) -> ComplaintState:
    system = (
        "You summarize pharmaceutical product complaints concisely and factually "
        "for a QMS reviewer, in 2-3 sentences. Do not speculate beyond what is stated."
    )
    user = f"Complaint description:\n{state['description']}"
    state["summary"] = call_text(system, user)
    return state


def risk_classify(state: ComplaintState) -> ComplaintState:
    system = (
        "You are an AI risk classifier for pharmaceutical customer complaints, "
        "following typical QMS severity conventions. Classify the complaint risk "
        "as one of: critical, major, minor. "
        "critical = potential patient safety impact, adverse event, contamination, "
        "or major GMP deviation. major = product quality defect impacting efficacy "
        "or compliance but no immediate safety signal. minor = cosmetic, packaging, "
        "or labeling issue with no quality/safety impact."
    )
    user = (
        f"Product: {state.get('product_name') or 'Unknown'}\n"
        f"Complaint: {state['description']}\n\n"
        'Return JSON: {"risk_level": "critical|major|minor", "rationale": string, '
        '"confidence": number between 0 and 1}'
    )
    state["risk_result"] = call_json(system, user)
    return state


def duplicate_detect(state: ComplaintState) -> ComplaintState:
    existing = state.get("existing_complaints", [])
    if not existing:
        state["duplicate_result"] = {"is_duplicate": False, "matches": [], "reasoning": "No prior complaints to compare."}
        return state

    system = (
        "You detect duplicate or highly similar pharmaceutical complaints for a QMS. "
        "Compare the new complaint against the list of existing complaints (id, product, "
        "description) and identify any likely duplicates based on product, batch, and "
        "described issue similarity."
    )
    existing_text = "\n".join(
        f"- id={c.get('id')} | product={c.get('product_name')} | desc={c.get('description')}"
        for c in existing[:25]
    )
    user = (
        f"New complaint:\nProduct: {state.get('product_name') or 'Unknown'}\n"
        f"Description: {state['description']}\n\n"
        f"Existing complaints:\n{existing_text}\n\n"
        'Return JSON: {"is_duplicate": bool, "matches": [{"id": string, "similarity": number, '
        '"reason": string}], "reasoning": string}'
    )
    state["duplicate_result"] = call_json(system, user)
    return state


def root_cause(state: ComplaintState) -> ComplaintState:
    system = (
        "You are a QMS investigator recommending likely root cause categories for a "
        "pharmaceutical manufacturing complaint (API/FDF). Use standard categories such as: "
        "Manufacturing Process Deviation, Raw Material/Supplier Issue, Packaging Defect, "
        "Labeling Error, Storage/Distribution/Cold-chain Issue, Analytical/Testing Error, "
        "or Customer Handling/Misuse. Provide a ranked list."
    )
    user = (
        f"Product: {state.get('product_name') or 'Unknown'}\n"
        f"Complaint: {state['description']}\n\n"
        'Return JSON: {"likely_causes": [{"category": string, "likelihood": "high|medium|low", '
        '"reasoning": string}]}'
    )
    state["root_cause_result"] = call_json(system, user, model=settings.groq_model_context)
    return state


def capa_recommend(state: ComplaintState) -> ComplaintState:
    root_causes = state.get("root_cause_result", {}).get("likely_causes", [])
    system = (
        "You are a QMS quality assurance specialist drafting preliminary CAPA "
        "(Corrective and Preventive Action) recommendations for a pharmaceutical "
        "complaint, based on its likely root cause(s). Be specific and actionable, "
        "distinguishing immediate correction, corrective action, and preventive action."
    )
    user = (
        f"Complaint: {state['description']}\n"
        f"Likely root causes: {root_causes}\n\n"
        'Return JSON: {"immediate_correction": string, "corrective_action": string, '
        '"preventive_action": string, "verification_method": string}'
    )
    state["capa_result"] = call_json(system, user, model=settings.groq_model_context)
    state["model_used"] = f"{settings.groq_model_primary}+{settings.groq_model_context}"
    return state


def end_incomplete(state: ComplaintState) -> ComplaintState:
    state["model_used"] = settings.groq_model_primary
    return state


# ---------------------------------------------------------------------------
# Graph assembly
# ---------------------------------------------------------------------------

def build_graph():
    graph = StateGraph(ComplaintState)

    graph.add_node("completeness_check", completeness_check)
    graph.add_node("summarize", summarize)
    graph.add_node("risk_classify", risk_classify)
    graph.add_node("duplicate_detect", duplicate_detect)
    graph.add_node("root_cause", root_cause)
    graph.add_node("capa_recommend", capa_recommend)
    graph.add_node("end_incomplete", end_incomplete)

    graph.set_entry_point("completeness_check")

    graph.add_conditional_edges(
        "completeness_check",
        route_after_completeness,
        {"summarize": "summarize", "end_incomplete": "end_incomplete"},
    )

    graph.add_edge("summarize", "risk_classify")
    graph.add_edge("risk_classify", "duplicate_detect")
    graph.add_edge("duplicate_detect", "root_cause")
    graph.add_edge("root_cause", "capa_recommend")
    graph.add_edge("capa_recommend", END)
    graph.add_edge("end_incomplete", END)

    return graph.compile()


_compiled_graph = None


def get_graph():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()
    return _compiled_graph


def run_complaint_analysis(complaint_id: str, product_name: str, batch_lot_no: str,
                            description: str, existing_complaints: list[dict],
                            reporter_name: str = "", reporter_contact: str = "") -> ComplaintState:
    initial_state: ComplaintState = {
        "complaint_id": complaint_id,
        "product_name": product_name,
        "batch_lot_no": batch_lot_no,
        "reporter_name": reporter_name,
        "reporter_contact": reporter_contact,
        "description": description,
        "existing_complaints": existing_complaints,
    }
    graph = get_graph()
    final_state = graph.invoke(initial_state)
    return final_state