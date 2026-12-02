from typing import TypedDict, Any
from langgraph.graph import StateGraph, START, END
from langchain_openai import ChatOpenAI
from .config import settings
from .schemas import ProcessModel

class ExtractionState(TypedDict, total=False):
    filename: str
    raw_bytes: bytes
    document_text: str
    process: dict[str, Any]
    error: str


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
        if not settings.openai_api_key:
            return {"error": "OPENAI_API_KEY is not configured. Copy .env.example to .env and add your key."}
        try:
            llm = ChatOpenAI(model=settings.openai_model, temperature=0, api_key=settings.openai_api_key)
            structured_llm = llm.with_structured_output(ProcessModel)
            prompt = (
                "Extract the business process described in the SOP. Return only facts supported by the document. "
                "Use stable step IDs such as S1, S2. Each step must include action, responsible role, and dependencies. "
                "Use an empty dependencies list when there are none. Set confidence_score between 0 and 1 based on "
                "clarity/completeness; do not treat confidence as a measured probability.\n\nSOP:\n" + state["document_text"]
            )
            result = structured_llm.invoke(prompt)
            return {"process": result.model_dump()}
        except Exception as exc:
            return {"error": f"Extraction failed: {type(exc).__name__}: {exc}"}

    def validate_node(state: ExtractionState) -> dict:
        if state.get("error"):
            return {}
        try:
            process = ProcessModel.model_validate(state.get("process", {}))
            step_ids = {step.step_id for step in process.steps}
            if len(step_ids) != len(process.steps):
                return {"error": "Validation failed: step_id values must be unique."}
            unknown = {dep for step in process.steps for dep in step.dependencies if dep not in step_ids}
            if unknown:
                return {"error": f"Validation failed: unknown dependency IDs: {sorted(unknown)}"}
            return {"process": process.model_dump()}
        except Exception as exc:
            return {"error": f"Structured output validation failed: {exc}"}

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
