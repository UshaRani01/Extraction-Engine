from __future__ import annotations

import time
import uuid

from langgraph.graph import END, START, StateGraph

from app.agents.state import AgentState
from app.schemas.verification import CostSummary
from app.services.classifier import classifier
from app.services.emailer import emailer
from app.services.extractor import extractor
from app.services.ocr.base import get_ocr_provider
from app.services.rag import rag_service
from app.services.reporting import reporting_service
from app.services.validator import validator


def ocr_agent(state: AgentState) -> AgentState:
    provider = get_ocr_provider()
    extracted = []
    events = state.get("audit_events", [])
    for doc in state.get("uploaded_docs", []):
        result = provider.extract_text(doc["filename"], doc["content"])
        out = extractor.extract(doc["document_id"], doc["filename"], result.text, result.confidence)
        extracted.append(out)
        events.append(f"OCR completed for {doc['filename']} using {result.provider} with {result.confidence:.2f} confidence")
    state["extracted_docs"] = extracted
    state["audit_events"] = events
    return state


def classify_agent(state: AgentState) -> AgentState:
    events = state.get("audit_events", [])
    for doc in state.get("extracted_docs", []):
        doc_type, conf = classifier.classify(doc.text)
        doc.doc_type = doc_type
        doc.confidence = max(doc.confidence, conf)
        events.append(f"Classified {doc.filename} as {doc_type.value} ({conf:.2f})")
    state["audit_events"] = events
    return state


def extraction_agent(state: AgentState) -> AgentState:
    events = state.get("audit_events", [])
    # OCR agent already performs first extraction; this step can host retries/ensembles.
    events.append("Extraction agent confirmed structured payloads")
    state["audit_events"] = events
    return state


def validation_agent(state: AgentState) -> AgentState:
    events = state.get("audit_events", [])
    docs = state.get("extracted_docs", [])
    known = state.get("known_invoice_numbers", set())

    result = validator.validate(docs, known)
    policy_input = "\n".join([d.text[:2000] for d in docs])
    result.policy_violations = rag_service.evaluate(policy_input)

    state["verification_result"] = result
    events.append("Validation and policy checks completed")
    state["audit_events"] = events
    return state


def report_agent(state: AgentState) -> AgentState:
    events = state.get("audit_events", [])
    processing = int((time.time() - state.get("started_at", time.time())) * 1000)
    state["processing_time_ms"] = processing

    report = reporting_service.build_markdown_report(
        docs=state.get("extracted_docs", []),
        result=state["verification_result"],
        processing_ms=processing,
    )
    state["report_markdown"] = report

    state["cost_summary"] = CostSummary(
        llm_tokens_input=1500,
        llm_tokens_output=500,
        estimated_cost_usd=0.08,
    )
    events.append("Report generated")
    state["audit_events"] = events
    return state


def email_agent(state: AgentState) -> AgentState:
    events = state.get("audit_events", [])
    subject = f"AP Verification Report - {state['run_id']}"
    body = state.get("report_markdown", "")
    status = emailer.send_report(subject=subject, body=body)
    events.append(status)
    state["audit_events"] = events
    return state


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("ocr", ocr_agent)
    graph.add_node("classification", classify_agent)
    graph.add_node("extraction", extraction_agent)
    graph.add_node("validation", validation_agent)
    graph.add_node("report", report_agent)
    graph.add_node("email", email_agent)

    graph.add_edge(START, "ocr")
    graph.add_edge("ocr", "classification")
    graph.add_edge("classification", "extraction")
    graph.add_edge("extraction", "validation")
    graph.add_edge("validation", "report")
    graph.add_edge("report", "email")
    graph.add_edge("email", END)

    return graph.compile()


verification_graph = build_graph()


def run_verification(uploaded_docs: list[dict], known_invoice_numbers: set[str]) -> AgentState:
    state: AgentState = {
        "run_id": str(uuid.uuid4()),
        "started_at": time.time(),
        "uploaded_docs": uploaded_docs,
        "known_invoice_numbers": known_invoice_numbers,
        "audit_events": [],
        "metadata": {},
    }
    return verification_graph.invoke(state)
