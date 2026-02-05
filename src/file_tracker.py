import json
import hashlib
from pathlib import Path
from src.config import INDEX_FILE
from src.logger import logger


def hash_file(file_path: Path) -> str:
    """Generate MD5 hash of a file for change detection."""
    hash_md5 = hashlib.md5()#Takes a file path, returns a unique fingerprint
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):#reads file in 4KB chunks which prevents memory overload
            hash_md5.update(chunk)
    return hash_md5.hexdigest()#Returns final hash as a string


def load_indexed_files() -> dict:
    """Load the index of previously processed files."""
    if INDEX_FILE.exists():
        try:
            with open(INDEX_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Could not load indexed_files.json: {e}")
            return {}
    return {}


def save_indexed_files(indexed: dict) -> None:
    """Save the index of processed files."""
    with open(INDEX_FILE, "w", encoding="utf-8") as f:
        json.dump(indexed, f, indent=2)
