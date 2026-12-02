from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .config import settings
from .database import Base, engine, get_db
from .models import ProcessRecord
from .schemas import ProcessModel, ExtractionResponse, ProcessListItem, ReviewUpdate
from .extraction_graph import workflow_graph

Base.metadata.create_all(bind=engine)
app = FastAPI(title="SOP Workflow Extraction API", version="1.0.0", description="Extract, validate and review SOP process models.")
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/health")
def health():
    return {"status": "ok", "service": "sop-workflow-platform"}

@app.post("/extract_process", response_model=ExtractionResponse)
async def extract_process(file: UploadFile = File(...), db: Session = Depends(get_db)):
    raw = await file.read()
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(raw) > max_bytes:
        raise HTTPException(status_code=413, detail=f"File exceeds {settings.max_upload_mb} MB limit.")
    result = workflow_graph.invoke({"filename": file.filename or "upload.txt", "raw_bytes": raw})
    if result.get("error"):
        raise HTTPException(status_code=422, detail=result["error"])
    process = ProcessModel.model_validate(result["process"])
    record = ProcessRecord(source_filename=file.filename or "upload.txt", process_name=process.process_name,
                           process_json=process.model_dump(), confidence_score=process.confidence_score)
    db.add(record)
    db.commit()
    db.refresh(record)
    return ExtractionResponse(id=record.id, source_filename=record.source_filename, process=process, review_status=record.review_status)

@app.get("/processes", response_model=list[ProcessListItem])
def list_processes(db: Session = Depends(get_db)):
    return db.query(ProcessRecord).order_by(ProcessRecord.created_at.desc()).limit(100).all()

@app.get("/processes/{record_id}", response_model=ExtractionResponse)
def get_process(record_id: str, db: Session = Depends(get_db)):
    record = db.get(ProcessRecord, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Process record not found.")
    return ExtractionResponse(id=record.id, source_filename=record.source_filename,
                              process=ProcessModel.model_validate(record.process_json), review_status=record.review_status)

@app.patch("/processes/{record_id}/review", response_model=ExtractionResponse)
def update_review(record_id: str, payload: ReviewUpdate, db: Session = Depends(get_db)):
    record = db.get(ProcessRecord, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Process record not found.")
    if payload.process is not None:
        record.process_json = payload.process.model_dump()
        record.process_name = payload.process.process_name
        record.confidence_score = payload.process.confidence_score
    record.review_status = payload.review_status
    db.commit()
    db.refresh(record)
    return ExtractionResponse(id=record.id, source_filename=record.source_filename,
                              process=ProcessModel.model_validate(record.process_json), review_status=record.review_status)
