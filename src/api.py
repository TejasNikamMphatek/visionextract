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
from src.processors.line_grouping import group_words_into_lines
from src.processors.field_extraction import extract_fields_from_lines
from src.processors.doc_classifier import detect_document_type
from src.processors.kyc.driving_license import extract_driving_license
from src.processors.kyc.aadhaar import extract_aadhaar
from src.processors.kyc.pan import extract_pan
from src.processors.kyc.passport import extract_passport
from src.processors.kyc.bank_statement import extract_bank_statement
from src.processors.kyc.voter_id import extract_voter_id
from src.processors.kyc.electricity_bill import extract_electricity_bill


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

    # ---------- STEP 1: Load images (PDF or Image) ----------
    images = []

    if ext == ".pdf":
        images = pdf_to_images(file_path)
    else:
        images = [load_image(file_path)]

    # ---------- STEP 2: OCR ALL pages ----------
    all_words = []
    all_lines = []
    full_text_pages = []

    for img in images:
        words, text = run_ocr(img)
        lines = group_words_into_lines(words)

        all_words.extend(words)
        all_lines.extend(lines)
        full_text_pages.append(text)

    # ---------- STEP 3: DOCUMENT CLASSIFICATION ----------
    doc_type = detect_document_type(all_lines)

    # ---------- STEP 4: KYC ROUTING (CONTENT-BASED) ----------
    if doc_type == "DRIVING_LICENSE":
        kyc_data = extract_driving_license(all_lines)

    elif doc_type == "AADHAAR":
        kyc_data = extract_aadhaar(all_lines)

    elif doc_type == "PAN":
        kyc_data = extract_pan(all_lines)

    elif doc_type == "PASSPORT":
        kyc_data = extract_passport(all_lines)

    elif doc_type == "BANK_STATEMENT":
        kyc_data = extract_bank_statement(all_lines)

    elif doc_type == "VOTER_ID":
        kyc_data = extract_voter_id(lines)
    
    elif doc_type == "ELECTRICITY_BILL":
        kyc_data = extract_electricity_bill(lines)


    else:
        kyc_data = extract_fields_from_lines(all_lines)

    # ---------- STEP 5: RESPONSE ----------
    return JSONResponse({
        "type": "pdf" if ext == ".pdf" else "image",
        "document_type": doc_type,
        "text": "\n\n".join(full_text_pages),
        "lines": [l["text"] for l in all_lines],
        "kyc_data": kyc_data
    })

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    with open(BASE_DIR / "templates" / "index.html", "r", encoding="utf-8") as f:
        return f.read()
