"""Resume parsing service for PDF, DOCX, and TXT files (capped at 5 MB)."""
import io
import os


def extract_text_from_bytes(filename: str, data: bytes) -> str:
    ext = os.path.splitext((filename or "").lower())[1]
    if ext == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(data))
        pages = [p.extract_text() or "" for p in reader.pages]
        return "\n".join(pages).strip()
    elif ext in (".docx",):
        from docx import Document
        doc = Document(io.BytesIO(data))
        paras = [p.text for p in doc.paragraphs if p.text.strip()]
        for tbl in doc.tables:
            for row in tbl.rows:
                paras.append(" | ".join(cell.text.strip() for cell in row.cells if cell.text.strip()))
        return "\n".join(paras).strip()
    elif ext in (".txt", ".md"):
        return data.decode("utf-8", errors="replace").strip()
    else:
        raise ValueError("Unsupported file type. Please upload a PDF, DOCX, or TXT resume.")
