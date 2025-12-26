import uuid
import shutil
from pathlib import Path
from fastapi import UploadFile

UPLOAD_DIR = Path(__file__).parent.parent / "uploads"

def save_file(file: UploadFile) -> str:
    """Saves the file and returns the unique file ID."""
    extension = Path(file.filename).suffix
    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{file_id}{extension}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return file_id

def get_file_path(file_id : str) -> Path | None:
    """finds the file path for a given file ID."""

    matches = list(UPLOAD_DIR.glob(f"{file_id}.*"))

    if matches:
        return matches[0]
    return None


