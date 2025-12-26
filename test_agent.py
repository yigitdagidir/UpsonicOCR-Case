from upsonic.ocr import OCR
from upsonic.ocr.easyocr import EasyOCR
from app.field_extractor import extract_fields

# 1. OCR
print("=== OCR Başlıyor ===")
ocr = OCR(EasyOCR, languages=["tr", "en"])
raw_text = ocr.get_text("uploads/844a4a05-0837-4999-93ef-59db264163be.pdf")
print("OCR Sonucu:")
print(raw_text[:200], "...")

# 2. Field Extraction
print("\n=== Field Extraction Başlıyor ===")
fields = {
    "vergi_no": {
        "name": "Vergi Kimlik No",
        "description": "Extract the vergi kimlik no from the document",
        "type": "string"
    }
}

result = extract_fields(raw_text, fields)
print("Extraction Sonucu:")
print(result)