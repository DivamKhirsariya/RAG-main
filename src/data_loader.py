from pathlib import Path
from typing import List, Any
from src.file_tracker import hash_file, load_indexed_files, save_indexed_files
from src.factories.loader_factory import LoaderFactory
from src.logger import logger


def load_all_documents(data_dir: str, force_reload: bool = False) -> List[Any]:
    data_path = Path(data_dir).resolve()
    documents = []

    indexed = {} if force_reload else load_indexed_files()
    updated_indexed = {}

    file_map = {
        "pdf": list(data_path.glob("**/*.pdf")),
        "txt": list(data_path.glob("**/*.txt")),
        "csv": list(data_path.glob("**/*.csv")),
        "docx": list(data_path.glob("**/*.docx")),
        "image": (
            list(data_path.glob("**/*.png"))
            + list(data_path.glob("**/*.jpg"))
            + list(data_path.glob("**/*.jpeg"))
        ),
    }

    # Log found files by type
    for file_type, files in file_map.items():
        logger.info(f"Found {len(files)} {file_type} file(s)")
        for file_path in files:
            logger.debug(f"  - {file_path}")

    for file_type, files in file_map.items():
        for file_path in files:
            file_hash = hash_file(file_path)

            if indexed.get(str(file_path)) == file_hash:#If unchanged since last run…
                logger.info(f"Skipping unchanged file: {file_path}")
                updated_indexed[str(file_path)] = file_hash#Skip expensive parsing
                continue

            try:
                logger.info(f"Loading {file_type} file: {file_path}")
                loader = LoaderFactory.get_loader(file_type)
                docs = loader.load(file_path)
                logger.info(f"Loaded {len(docs)} document(s) from {file_path}")
                documents.extend(docs)
                updated_indexed[str(file_path)] = file_hash
            except Exception as e:
                logger.error(f"Failed to load {file_path}: {e}", exc_info=True)

    save_indexed_files(updated_indexed)
    logger.info(f"Total documents loaded: {len(documents)}")

    return documents
