import asyncio
import os
import tempfile
import uuid

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langfuse import Langfuse
from pydantic import BaseModel, Field

load_dotenv()

app = FastAPI(title="Resume Evaluator")


@app.api_route("/", methods=["GET", "HEAD"])
async def health():
    return {"status": "ok"}


langfuse = Langfuse(
    secret_key=os.environ["LANGFUSE_SECRET_KEY"],
    public_key=os.environ["LANGFUSE_PUBLIC_KEY"],
    host=os.environ["LANGFUSE_BASE_URL"],
)

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# Limit concurrent OpenAI calls to avoid rate limiting
_semaphore = asyncio.Semaphore(3)

# In-memory store: { doc_id: { type, text, filename, pages } }
store: dict = {}

OCR_SERVICE_URL = os.getenv("OCR_SERVICE_URL", "http://localhost:8003")

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".webp"}

CATEGORIES = [
    "skills_match",
    "experience_relevance",
    "role_alignment",
    "project_relevance",
    "domain_expertise",
    "education_alignment",
    "technical_depth",
    "leadership_seniority",
    "achievements",
    "risk_factors",
]


# ---------------------------------------------------------------------------
# Structured output schema
# ---------------------------------------------------------------------------

class EvaluationResult(BaseModel):
    score: float = Field(description="Score from 0 to 10")
    reasoning: str = Field(description="2-3 sentence reasoning")
    strengths: list[str] = Field(default=[], description="Strength bullet points (empty list if none)")
    concerns: list[str] = Field(default=[], description="Concern, gap, risk, or mitigation bullet points (empty list if none)")


structured_llm = llm.with_structured_output(EvaluationResult)


# ---------------------------------------------------------------------------
# Text extraction helpers
# ---------------------------------------------------------------------------

def _is_image(filename: str) -> bool:
    ext = os.path.splitext(filename)[1].lower()
    return ext in IMAGE_EXTENSIONS


async def _extract_from_pdf(content: bytes) -> tuple[str, int]:
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(content)
            tmp_path = tmp.name
        docs = PyPDFLoader(tmp_path).load()
        text = "\n".join(doc.page_content for doc in docs)
        return text, len(docs)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Failed to parse PDF: {exc}")
    finally:
        if tmp_path:
            os.unlink(tmp_path)


async def _extract_from_image(content: bytes, filename: str) -> tuple[str, int]:
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(
                f"{OCR_SERVICE_URL}/ocr",
                files={"file": (filename, content, "application/octet-stream")},
                headers={"ngrok-skip-browser-warning": "true"},
            )
            resp.raise_for_status()
    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="OCR service is not reachable. Make sure it is running on port 8003.",
        )
    except httpx.HTTPStatusError as exc:
        detail = exc.response.json().get("detail", exc.response.text)
        raise HTTPException(status_code=422, detail=f"OCR service error: {detail}")

    data = resp.json()
    return data["text"], 1


# ---------------------------------------------------------------------------
# /upload_pdf
# ---------------------------------------------------------------------------

@app.post("/upload_pdf")
async def upload_pdf(
    file: UploadFile = File(...),
    type: str = Form(...),          # "jd" or "resume"
):
    if type not in ("jd", "resume"):
        raise HTTPException(status_code=400, detail="type must be 'jd' or 'resume'")

    content = await file.read()
    filename = file.filename or "upload"

    if _is_image(filename):
        text, pages = await _extract_from_image(content, filename)
    else:
        text, pages = await _extract_from_pdf(content)

    if not text.strip():
        raise HTTPException(status_code=422, detail="Document appears empty or unreadable")

    doc_id = str(uuid.uuid4())
    store[doc_id] = {
        "type": type,
        "text": text,
        "filename": filename,
        "pages": pages,
    }

    return {
        "id": doc_id,
        "type": type,
        "filename": filename,
        "pages": pages,
    }


# ---------------------------------------------------------------------------
# /evaluate
# ---------------------------------------------------------------------------

class EvaluateRequest(BaseModel):
    jd_id: str
    resume_id: str


async def _run_category(category: str, job_description: str, resume: str) -> dict:
    """Fetch prompt from Langfuse, compile it, call the LLM with structured output."""
    async with _semaphore:
        prompt_obj = langfuse.get_prompt(category)
        prompt_text = prompt_obj.compile(
            job_description=job_description,
            resume=resume,
        )
        result: EvaluationResult = await structured_llm.ainvoke([HumanMessage(content=prompt_text)])
    return {"category": category, "result": result.model_dump()}


@app.post("/evaluate")
async def evaluate(req: EvaluateRequest):
    jd_doc = store.get(req.jd_id)
    resume_doc = store.get(req.resume_id)

    if not jd_doc or jd_doc["type"] != "jd":
        raise HTTPException(status_code=404, detail="JD document not found")
    if not resume_doc or resume_doc["type"] != "resume":
        raise HTTPException(status_code=404, detail="Resume document not found")

    # Run all 10 category evaluations in parallel
    tasks = [
        _run_category(cat, jd_doc["text"], resume_doc["text"])
        for cat in CATEGORIES
    ]
    results = await asyncio.gather(*tasks)

    return {
        "jd_id": req.jd_id,
        "resume_id": req.resume_id,
        "evaluations": {r["category"]: r["result"] for r in results},
    }
