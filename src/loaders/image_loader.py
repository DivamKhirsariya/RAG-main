# Moved from src/image_loader.py
from PIL import Image
import pytesseract
from langchain_core.documents import Document
from pathlib import Path

def load_image_file(image_path: Path):
    text = pytesseract.image_to_string(Image.open(image_path))
    if not text.strip():
        return []
    return [
        Document(
            page_content=text,
            metadata={
                "source": str(image_path),
                "file_type": "image"
            }
        )
    ]
