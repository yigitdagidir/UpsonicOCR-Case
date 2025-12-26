from fastapi import FastAPI, UploadFile, HTTPException
from dotenv import load_dotenv

from app.schemas import FileUploadResponse, OCRRequest, OCRResponse
from app.ocr_service import extract_text
from app.field_extractor import extract_fields
from app.storage import save_file, get_file_path

load_dotenv()

app = FastAPI(
    title="OCR Service",
    description="Document processing service that supports EasyOCR and LLM-based OCR with field extraction.",
    version="1.0.0"
)

@app.post("/file-upload", response_model= FileUploadResponse)
async def upload_file(file: UploadFile):
    """endpoint to upload file"""
    if not file.filename:
        raise HTTPException(status_code=400, detail= "File is not selected.")
    file_id = save_file(file)
    return FileUploadResponse(file_id=file_id)

@app.post("/ocr",response_model=OCRResponse)
async def process_ocr(request: OCRRequest):
    """Endpoint to process OCR and extract fields.
    1. find file by file_id
    2. extract text using selected ocr engine
    3. parses the fields with Upsonic agent
    4. returns structured response
    request body:
    {
        "file_id": "uuid-string",
        "ocr": "easyocr" | "llm_ocr",
        "fields": {
            "field_id": {"name": "...", "description": "...", "type": "..."}
        }
    }
    """
    file_path = get_file_path(request.file_id)
    if not file_path:
        raise HTTPException(status_code=400, detail= "File could not be found.")

    # extract text with selected OCR engine
    try:
        raw_text = extract_text(file_path, request.ocr)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error during OCR processing.: " + str(e))

    # extract fields from raw text
    # turn fields dict into normal dict from schema object which is pydantic model
    fields_dict = {
        field_id: {
            "name": field_def.name,
            "description": field_def.description,
            "type": field_def.type
        }
        for field_id, field_def in request.fields.items()
    }

    try:
        result = extract_fields(raw_text, fields_dict)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error during field extraction: " + str(e))
    return OCRResponse(
        file_id=request.file_id,
        ocr=request.ocr,
        result=result,
        raw_ocr=raw_text
    )

