from fastapi import UploadFile
from utils.extract_text_from_pdf import extract_text


async def analyze_file(job_description: str, file: UploadFile):
    if not job_description or not job_description.strip():
        return {"error": "job_description is required"}

    extracted_text = await extract_text(file=file)

    return {
        "job_description": job_description,
        "resume_text": extracted_text,
        "resume_length": len(extracted_text),
    } 