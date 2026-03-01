import json
import os
import tempfile

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from openocr import OpenOCR

load_dotenv()

app = FastAPI(title="OCR Service")

# OpenOCR (PyTorch-based) — no PaddlePaddle/oneDNN issues
_ocr = OpenOCR(task="ocr", mode="mobile", auto_download=True)


@app.post("/ocr")
async def extract_text(file: UploadFile = File(...)):
    content = await file.read()

    ext = os.path.splitext(file.filename or "upload")[1].lower() or ".png"
    allowed = {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".webp"}
    if ext not in allowed:
        raise HTTPException(status_code=400, detail=f"Unsupported image type: {ext}")

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
            tmp.write(content)
            tmp_path = tmp.name

        results, _ = _ocr(image_path=tmp_path)

        lines = []
        for result in results:
            _, ocr_result = result.split("\t", 1)
            for item in json.loads(ocr_result):
                text = item.get("transcription", "").strip()
                if text:
                    lines.append(text)

    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"OCR failed: {exc}")
    finally:
        if tmp_path:
            os.unlink(tmp_path)

    if not lines:
        raise HTTPException(status_code=422, detail="No text detected in image")

    return {"text": "\n".join(lines), "line_count": len(lines)}


if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8003, reload=True)
