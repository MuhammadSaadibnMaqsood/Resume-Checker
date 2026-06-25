import json
from fastapi import UploadFile
from utils.extract_text_from_pdf import extract_text, analyze_resume_with_ai


async def analyze_file(job_description: str, file: UploadFile):
    if not job_description or not job_description.strip():
        return {"error": "job_description is required"}

    extracted_text = await extract_text(file=file)

    ai_analysis_result = await analyze_resume_with_ai(job_description, extracted_text)

    # Attempt to parse the AI analysis result as JSON to avoid returning a double-serialized string
    parsed_analysis = ai_analysis_result
    if isinstance(ai_analysis_result, str):
        try:
            cleaned_result = ai_analysis_result.strip()
            # Strip markdown code blocks if the LLM wrapped it in ```json ... ```
            if cleaned_result.startswith("```json"):
                cleaned_result = cleaned_result[7:]
            elif cleaned_result.startswith("```"):
                cleaned_result = cleaned_result[3:]
            
            if cleaned_result.endswith("```"):
                cleaned_result = cleaned_result[:-3]
            
            cleaned_result = cleaned_result.strip()
            parsed_analysis = json.loads(cleaned_result)
        except Exception:
            # Fallback to raw string if parsing fails
            parsed_analysis = ai_analysis_result

    return {
        "job_description": job_description,
        "ai_analysis_result": parsed_analysis,
    }
