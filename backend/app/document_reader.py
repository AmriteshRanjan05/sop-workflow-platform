from pathlib import Path
import fitz

SUPPORTED = {".txt", ".pdf"}

def read_document(filename: str, data: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED:
        raise ValueError("Only .txt and .pdf files are supported.")
    if not data:
        raise ValueError("The uploaded file is empty.")
    if suffix == ".txt":
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ValueError("The text file must be UTF-8 encoded.") from exc
    else:
        try:
            with fitz.open(stream=data, filetype="pdf") as doc:
                text = "\n".join(page.get_text("text") for page in doc)
        except Exception as exc:
            raise ValueError("Could not read the PDF. Check that it is a valid, text-based PDF.") from exc
    text = text.strip()
    if len(text) < 30:
        raise ValueError("The document contains too little readable text to extract a process.")
    return text
