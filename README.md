# OCR Service

A FastAPI-based OCR service that supports multiple OCR engines with intelligent field extraction powered by [Upsonic](https://github.com/upsonic/upsonic).

## Features

- **Dual OCR Engine Support**
  - **EasyOCR**: Fast local text extraction with Turkish and English language support
  - **LLM-based OCR**: Cloud-based OCR using OpenAI GPT-4 Vision for high accuracy

- **Intelligent Field Extraction**: Automatically parse and extract specific fields from documents using LLM-powered agents

- **Multi-format Support**: Process PDFs and images (JPG, PNG, BMP, GIF, TIFF)

- **RESTful API**: Simple file upload and OCR processing endpoints

## Tech Stack

| Component | Technology |
|-----------|------------|
| API Framework | FastAPI |
| Server | Uvicorn |
| OCR Engine | EasyOCR (via Upsonic) |
| Vision AI | OpenAI GPT-4 Vision |
| LLM Agent | Upsonic Agent + GPT-4o |
| PDF Processing | pdf2image |
| Package Manager | uv |

## Project Structure

```
upsonicOcrCase/
├── app/
│   ├── __init__.py          # Package initialization
│   ├── main.py              # FastAPI application & endpoints
│   ├── ocr_service.py       # OCR engine implementations
│   ├── field_extractor.py   # LLM-based field extraction
│   ├── schemas.py           # Pydantic models
│   └── storage.py           # File storage operations
├── uploads/                 # Uploaded files directory
├── .env                     # Environment variables
├── pyproject.toml           # Project configuration
├── uv.lock                  # Dependency lock file
├── Dockerfile               # Docker configuration
└── README.md
```

## Requirements

- Python >= 3.13
- OpenAI API Key (for LLM-based OCR and field extraction)
- Poppler (for PDF processing)

## Installation

### Using uv (Recommended)

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/upsonicOcrCase.git
   cd upsonicOcrCase
   ```

2. **Install uv** (if not already installed)
   ```bash
   # On macOS/Linux
   curl -LsSf https://astral.sh/uv/install.sh | sh

   # On Windows
   powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

3. **Install dependencies**
   ```bash
   uv sync
   ```

4. **Configure environment variables**
   ```bash
   # Create .env file
   cp .env.example .env

   # Add your OpenAI API key
   OPENAI_API_KEY=your_openai_api_key_here
   ```

5. **Install Poppler** (required for PDF processing)
   ```bash
   # On macOS
   brew install poppler

   # On Ubuntu/Debian
   sudo apt-get install poppler-utils

   # On Windows
   # Download from: https://github.com/oschwartz10612/poppler-windows/releases
   # Add to PATH
   ```

6. **Run the server**
   ```bash
   uv run uvicorn app.main:app --reload
   ```

### Using Docker

```bash
# Build the image
docker build -t ocr-service .

# Run the container
docker run -p 8000:8000 -e OPENAI_API_KEY=your_api_key ocr-service
```

## API Documentation

Once the server is running, access the interactive API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### POST `/file-upload`

Upload a document for OCR processing.

**Request:**
- Content-Type: `multipart/form-data`
- Body: `file` - The document file (PDF or image)

**Response:**
```json
{
    "file_id": "218fb967-e004-4671-8dbf-0405ff9401b3"
}
```

### POST `/ocr`

Process an uploaded document with OCR and extract specified fields.

**Request:**
```json
{
    "file_id": "218fb967-e004-4671-8dbf-0405ff9401b3",
    "ocr": "easyocr",
    "fields": {
        "tax_number": {
            "name": "Vergi Numarasi",
            "description": "Extract the tax number from the document",
            "type": "integer"
        },
        "company_name": {
            "name": "Sirket Adi",
            "description": "Extract the company name",
            "type": "string"
        }
    }
}
```

**OCR Options:**
- `easyocr` - Fast local OCR (Turkish & English)
- `llm_ocr` - OpenAI GPT-4 Vision OCR (higher accuracy)

**Response:**
```json
{
    "file_id": "218fb967-e004-4671-8dbf-0405ff9401b3",
    "ocr": "easyocr",
    "result": {
        "tax_number": "42132512",
        "company_name": "Example Company Ltd."
    },
    "raw_ocr": "Full extracted text from the document..."
}
```

## Usage Example

### Python

```python
import requests

# 1. Upload a file
with open("document.pdf", "rb") as f:
    response = requests.post(
        "http://localhost:8000/file-upload",
        files={"file": f}
    )
file_id = response.json()["file_id"]

# 2. Process OCR with field extraction
ocr_request = {
    "file_id": file_id,
    "ocr": "llm_ocr",
    "fields": {
        "invoice_number": {
            "name": "Fatura No",
            "description": "Extract the invoice number",
            "type": "string"
        },
        "total_amount": {
            "name": "Toplam Tutar",
            "description": "Extract the total amount",
            "type": "number"
        }
    }
}

response = requests.post(
    "http://localhost:8000/ocr",
    json=ocr_request
)
print(response.json())
```

### cURL

```bash
# Upload file
curl -X POST "http://localhost:8000/file-upload" \
  -F "file=@document.pdf"

# Process OCR
curl -X POST "http://localhost:8000/ocr" \
  -H "Content-Type: application/json" \
  -d '{
    "file_id": "218fb967-e004-4671-8dbf-0405ff9401b3",
    "ocr": "easyocr",
    "fields": {
      "tax_number": {
        "name": "Vergi Numarasi",
        "description": "Extract the tax number",
        "type": "integer"
      }
    }
  }'
```

## Workflow

```
File Upload (POST /file-upload)
    |
    v
Save file with UUID --> Return file_id

OCR Processing (POST /ocr)
    |
    v
Retrieve file by file_id
    |
    v
Select OCR engine:
    |-- EasyOCR: Fast local processing
    |-- LLM-OCR: GPT-4 Vision (PDF/Images)
    |
    v
Extract raw text
    |
    v
Field Extraction via Upsonic Agent (GPT-4o)
    |
    v
Return structured response
    |-- raw_ocr: Full extracted text
    |-- result: Parsed field values (JSON)
```

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | OpenAI API key for GPT-4 Vision and field extraction | Yes |

## Supported File Types

- **PDF**: Multi-page support with page-by-page processing
- **Images**: JPG, JPEG, PNG, BMP, GIF, TIFF

## License

MIT License

## Resources

- [Upsonic GitHub](https://github.com/upsonic/upsonic)
- [Upsonic Documentation](https://docs.upsonic.ai/get-started/introduction)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [EasyOCR GitHub](https://github.com/JaidedAI/EasyOCR)
