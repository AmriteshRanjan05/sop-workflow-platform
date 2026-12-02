from typing import Any, TypedDict

from langchain_ollama import ChatOllama
from langgraph.graph import END, START, StateGraph

from .config import settings
from .extraction_utils import validate_extracted_process_payload
from .schemas import ProcessModel


class ExtractionState(TypedDict, total=False):
    filename: str
    raw_bytes: bytes
    document_text: str
    process: dict[str, Any]
    error: str


EXTRACTION_INSTRUCTIONS = """You are a careful business-process analyst. Convert the SOP into a complete, faithful, structured process model.

Fidelity and completeness rules:
1. Preserve every explicit action in the source, in its original order. Do not compress away materially different actions.
2. Preserve conditional logic and alternate paths. Look carefully for words and phrases such as IF, WHEN, UNLESS, ONLY AFTER, AFTER APPROVAL, FOR APPROVED CLAIMS, HIGH SEVERITY, OTHERWISE, RETURN, REJECT, ESCALATE, RETRY, and MISSING INFORMATION.
3. A conditional action must be represented as its own step when it is a distinct action. Put the trigger in that step's `condition` field. For an unconditional step, set `condition` to null.
4. If information is missing and the SOP says a request is returned, include the return action as a separate step and state the missing-information condition. Do not omit a return, correction, escalation, or rejection path.
5. If the source describes two different outcomes, retain both outcomes as distinct actions when the source states both. Do not invent an outcome that the source does not mention.
6. Do not invent steps, roles, approvals, conditions, or dependencies. If the responsible role is genuinely absent, use "Unspecified".
7. Assign stable IDs S1, S2, S3, ... in the order the actions appear. Each step must have a concise but specific action and a responsible role.
8. `dependencies` must contain only IDs of explicit prerequisites. Use [] when there is no prerequisite. Never use "N/A", "None", "null", or an empty string as a dependency.
9. Keep facts such as required documents, amounts, dates, systems, recipients, decision criteria, and records when they are stated in the SOP.
10. Set `confidence_score` from 0 to 1 as a subjective model indicator of extraction clarity/completeness. It is not a measured accuracy score or calibrated probability.

Return only data matching the required structured schema. Do not add commentary.
"""


def build_extraction_graph():
    def read_node(state: ExtractionState) -> dict:
        from .document_reader import read_document

        try:
            text = read_document(state["filename"], state["raw_bytes"])
            return {"document_text": text}
        except Exception as exc:
            return {"error": str(exc)}

    def extract_node(state: ExtractionState) -> dict:
        if state.get("error"):
            return {}

        try:
            llm = ChatOllama(
                model=settings.ollama_model,
                base_url=settings.ollama_base_url,
                temperature=0,
                num_ctx=settings.ollama_num_ctx,
            )
            structured_llm = llm.with_structured_output(
                ProcessModel,
                method="json_schema",
            )
            prompt = (
                EXTRACTION_INSTRUCTIONS
                + "\n\nSOURCE SOP (treat this as the only source of facts):\n"
                + state["document_text"]
            )
            result = structured_llm.invoke(prompt)
            return {"process": result.model_dump()}
        except Exception as exc:
            return {
                "error": (
                    f"Local extraction failed: {type(exc).__name__}: {exc}. "
                    "Check that Ollama is running, the configured model is installed, "
                    "and OLLAMA_BASE_URL is reachable."
                )
            }

    def validate_node(state: ExtractionState) -> dict:
        if state.get("error"):
            return {}
        try:
            process = validate_extracted_process_payload(state.get("process", {}))
            return {"process": process.model_dump()}
        except Exception as exc:
            return {"error": str(exc)}

    graph = StateGraph(ExtractionState)
    graph.add_node("read_document", read_node)
    graph.add_node("extract_process", extract_node)
    graph.add_node("validate_process", validate_node)
    graph.add_edge(START, "read_document")
    graph.add_edge("read_document", "extract_process")
    graph.add_edge("extract_process", "validate_process")
    graph.add_edge("validate_process", END)
    return graph.compile()


workflow_graph = build_extraction_graph()
