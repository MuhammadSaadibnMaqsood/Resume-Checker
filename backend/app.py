from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import JSONResponse
from controllers.analize_resume import analyze_file

app = FastAPI()


@app.post("/analyze")
async def analyze(job_description: str = Form(...), file: UploadFile = File(...)):
    result = await analyze_file(job_description=job_description, file=file)
    return JSONResponse(content=result)