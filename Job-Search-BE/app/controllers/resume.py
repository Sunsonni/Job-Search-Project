from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.matching import extract_keywords
from app.services.resume_parser import ResumeParseError, parse_pdf

MAX_RESUME_BYTES = 10 * 1024 * 1024  # 10 MB

router = APIRouter()


@router.post("/api/resume/parse")
async def parse_resume(file: UploadFile = File(...)):
    """Extract the text from an uploaded PDF resume."""
    # Read one byte past the limit so we can tell "too big" from "exactly at the limit".
    data = await file.read(MAX_RESUME_BYTES + 1)
    if len(data) > MAX_RESUME_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds 10 MB limit.")

    try:
        result = parse_pdf(data)
    except ResumeParseError as e:
        raise HTTPException(status_code=422, detail=str(e))

    keywords = extract_keywords(result["text"])
    return {"filename": file.filename, **result, "keywords": keywords}
