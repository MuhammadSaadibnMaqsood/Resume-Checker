import io
import os
from fastapi import UploadFile
import pdfplumber
from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import PromptTemplate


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


async def analyze_resume_with_ai(job_description: str, resume_text: str) -> str:
    model_name = os.getenv("MISTRAL_MODEL", "open-mistral-7b")
    llm = ChatMistralAI(model=model_name, temperature=0.3)

    template = """You are an expert Technical Recruiter and Talent Acquisition Specialist with deep expertise in analyzing resumes against modern engineering profiles, tech stacks, and industry requirements.

Your task is to analyze the provided Resume Text against the Job Description and provide a precise, objective, and deeply analytical evaluation.

### Job Description:
{job_description}

### Resume Text:
{resume_text}

### Constraints:
1. Do not assume or hallucinate skills that are not explicitly stated or strongly implied by concrete project context.
2. Maintain strict objectivity. Do not write filler phrases or generic encouragement.
3. Output your final response strictly as a JSON object matching the schema specified below.

### Evaluation Criteria:
- **Match Score (0-100):** A realistic assessment based on core skills, years of experience, and role responsibilities. 
- **Hard Skills Gap:** Specific frameworks, languages, databases, or tools required by the JD but completely missing or weak in the resume.
- **Soft Skills / Experience Gap:** Shortfalls in seniority, leadership, domain knowledge (e.g., cloud architecture, Agile), or communication requirements.
- **Strongest Alignments:** The top 3-5 areas where the candidate perfectly mirrors or exceeds the JD requirements.
- **Interview Questions:** Generate 3 highly technical, tailored behavioral or situational questions designed to test the candidate on their specific skill gaps relative to this JD.

### JSON Output Format:
{{
  "match_percentage": 0,
  "summary": "A concise 2-3 sentence technical summary of the candidate's alignment.",
  "strengths": [
    "Skill or experience detail 1",
    "Skill or experience detail 2"
  ],
  "gaps": {{
    "hard_skills": ["Missing Tech 1", "Missing Tech 2"],
    "experience_and_soft_skills": ["Gap detail 1", "Gap detail 2"]
  }},
  "suggested_interview_questions": [
    "Tailored question 1 addressing a specific gap",
    "Tailored question 2 testing a stated strength",
    "Tailored question 3"
  ]
}}"""

    prompt = PromptTemplate(
        input_variables=["job_description", "resume_text"],
        template=template
    )
    
    chain = prompt | llm
    results = await chain.ainvoke({"job_description": job_description, "resume_text": resume_text})
    
    return results.content