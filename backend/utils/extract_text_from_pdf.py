import io
from fastapi import UploadFile
import pdfplumber


def extract_text_with_pdfplumber(file_bytes: bytes) -> str:
    """Extracts all text from a PDF file using pdfplumber."""
    text_parts = []

    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            extracted_page = page.extract_text()
            if extracted_page and extracted_page.strip():
                text_parts.append(extracted_page.strip())

    return "\n".join(text_parts).strip()


async def extract_text(file: UploadFile) -> str:
    """Reads an uploaded file and extracts its text content."""
    file_bytes = await file.read()

    if not file_bytes:
        return ""

    return extract_text_with_pdfplumber(file_bytes)
