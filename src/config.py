"""Project paths: resolve relative to project root so app works from any cwd."""
from pathlib import Path

# src/config.py -> src/ -> project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent#Calculates project root dynamically

INDEX_FILE = PROJECT_ROOT / "indexed_files.json"
LOG_FILE = PROJECT_ROOT / "rag.log"
QDRANT_STORAGE_PATH = PROJECT_ROOT / "qdrant_storage"
DATA_DIR = PROJECT_ROOT / "data"
