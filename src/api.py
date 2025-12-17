from fastapi import FastAPI, UploadFile, File, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import shutil
import os
import uuid

from src.loaders.image_loader import load_image
from src.loaders.pdf_loader import pdf_to_images
from src.ocr.engine import run_ocr

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI()

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)

UPLOAD_DIR = "input/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.post("/extract")
async def extract(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1].lower()
    file_id = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(UPLOAD_DIR, file_id)

    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    if ext == ".pdf":
        pages = pdf_to_images(file_path)
        pages_text = []

        for img in pages:
            _, text = run_ocr(img)
            pages_text.append(text)

        return JSONResponse({
            "type": "pdf",
            "text": "\n\n".join(pages_text)
        })

    img = load_image(file_path)
    _, text = run_ocr(img)

    return JSONResponse({
        "type": "image",
        "text": text
    })


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    with open(BASE_DIR / "templates" / "index.html", "r", encoding="utf-8") as f:
        return f.read()
