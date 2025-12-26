from pydantic import BaseModel
from typing import Literal

## File Upload
class FileUploadResponse(BaseModel): # /file-upload
    """The response that is returned after a file is successfully uploaded."""
    file_id : str

# OCR Request and Response

class FieldDefinition(BaseModel):
    """Definition of a single field- users say what fields they want to extract from documents."""
    name: str           # The name of the field , ex "Invoice Number"
    description: str  # Description that tells agent what to look for
    type: str          # expected data type, ex "string", "date", "number"

class OCRRequest(BaseModel):
    """The request body for an OCR extraction request."""
    file_id: str
    ocr : Literal["easyocr","llm_ocr"] # only accept these two values
    fields : dict[str , FieldDefinition]  # {"field_1a": FieldDefinition(...), ...}

class OCRResponse(BaseModel):
    """The response body for an OCR extraction request."""
    file_id : str
    ocr : Literal["easyocr","llm_ocr"]
    result: dict[str, str]  # {"field_1a": "extracted value 13213241", ...}
    raw_ocr: str        # The full raw OCR text extracted from the document

