import sys
import os
import json

from src.loaders.image_loader import load_image
from src.loaders.pdf_loader import pdf_to_images
from src.ocr.engine import run_ocr
from src.processors.postprocess import build_ocr_output
from src.utils.file_utils import ensure_dir, get_filename_without_ext
from src.processors.preprocess import preprocess_for_rapidocr


OUTPUT_DIR = "output"

def process_image(path: str):
    image = load_image(path)
    filename = os.path.basename(path)

    image = preprocess_for_rapidocr(image, filename)

    words, full_text = run_ocr(image)
    return {
        "type": "image",
        **build_ocr_output(words, full_text)
    }



def process_pdf(path: str):
    pages = pdf_to_images(path)
    page_results = []
    for idx, img in enumerate(pages):
        page_name = f"{os.path.basename(path)}_page_{idx+1}.jpg"

        img = preprocess_for_rapidocr(img, page_name)

        words, full_text = run_ocr(img)
        page_results.append({
        "page": idx + 1,
        **build_ocr_output(words, full_text)
    })

    
    return {
        "type": "pdf",
        "pages": page_results
    }


def main():
    if len(sys.argv) < 2:
        print("Usage: python src/main.py <image_or_pdf_path>")
        sys.exit(1)

    input_path = sys.argv[1]

    ensure_dir(OUTPUT_DIR)
    filename = get_filename_without_ext(input_path)

    if input_path.lower().endswith(".pdf"):
        result = process_pdf(input_path)
        output_file = os.path.join(OUTPUT_DIR, f"{filename}_ocr.json")
    else:
        result = process_image(input_path)
        output_file = os.path.join(OUTPUT_DIR, f"{filename}_ocr.json")

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"OCR completed successfully")
    print(f"Output saved to: {output_file}")


if __name__ == "__main__":
    main()
