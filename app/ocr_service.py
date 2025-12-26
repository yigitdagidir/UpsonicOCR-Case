import base64
import io
from pathlib import Path

from openai import OpenAI
from pdf2image import convert_from_path
from upsonic.ocr import OCR
from upsonic.ocr.easyocr import EasyOCR

def extract_text(file_path: Path, ocr_type:str) -> str:
    if ocr_type == 'easyocr':
        ocr = OCR(EasyOCR, languages=["tr"  ,"en"])
        return ocr.get_text(str(file_path))
    elif ocr_type == 'llm_ocr':
        return __openai_vision_ocr(file_path)
    else:
        raise ValueError(f"Unsupported OCR type: {ocr_type}")


def __openai_vision_ocr(file_path: Path) -> str :

    extension = file_path.suffix.lower()
    if extension == ".pdf":
        return _process_pdf_with_vision(file_path)
    else:
        return _process_image_with_vision(file_path)

def _process_pdf_with_vision(file_path: Path) -> str:
    images = convert_from_path(file_path, dpi=200)
    all_text = []

    for i, image in enumerate(images):
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        image_data = base64.b64encode(buffer.getvalue()).decode("utf-8")

        page_text = _call_openai_vision(image_data, "image/png")
        all_text.append(f"--- Page {i + 1} ---\n{page_text}")

    return "\n\n".join(all_text)

def _process_image_with_vision(file_path: Path) -> str:
    with open(file_path, "rb") as image_file:
        image_data = base64.b64encode(image_file.read()).decode("utf-8")

    extension = file_path.suffix.lower()
    mime_types = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".bmp": "image/bmp",
        ".gif": "image/gif",
        ".tiff": "image/tiff",
    }

    mime_type = mime_types.get(extension, "image/jpeg")

    return _call_openai_vision(image_data , mime_type)

def _call_openai_vision(image_data: str, mime_type: str) -> str:
    client = OpenAI()
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{image_data}"
                        }
                    },
                    {
                        "type": "text",
                        "text": "Extract all text from the image above."
                    }
                ]
            }
        ],
        max_tokens= 4096
    )

    return response.choices[0].message.content
