from pathlib import Path
from uuid import uuid4


PROJECT_ROOT = Path(__file__).resolve().parents[3]

UPLOAD_DIR = PROJECT_ROOT / "storage" / "uploads"

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


def save_uploaded_file(
    filename: str,
    content: bytes,
    course_id: int
):
    extension = Path(filename).suffix.lower()

    if extension not in [".pdf", ".txt"]:
        raise ValueError("Only PDF and TXT files are allowed")

    if not content:
        raise ValueError("The uploaded file is empty")

    if len(content) > MAX_FILE_SIZE:
        raise ValueError("File size must not exceed 20 MB")

    if extension == ".pdf" and not content.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF file")

    if extension == ".txt":
        try:
            content.decode("utf-8")
        except UnicodeDecodeError:
            raise ValueError("TXT file must use UTF-8 encoding")

    course_directory = UPLOAD_DIR / f"course_{course_id}"

    course_directory.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid4().hex}{extension}"

    file_path = course_directory / stored_filename

    file_path.write_bytes(content)

    return str(file_path), extension.lstrip(".")


def delete_uploaded_file(file_path: str):
    path = Path(file_path)

    # Only delete files inside our upload directory.
    if not path.resolve().is_relative_to(UPLOAD_DIR.resolve()):
        raise ValueError("Invalid file path")

    if path.exists():
        path.unlink()