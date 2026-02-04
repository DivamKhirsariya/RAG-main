from pathlib import Path
from typing import List, Any
from langchain_community.document_loaders import TextLoader, Docx2txtLoader
from src.file_tracker import hash_file, load_indexed_files, save_indexed_files
from src.csv_table_loader import load_csv_as_table
from src.image_loader import load_image_file
from src.logger import logger
from src.pdf_loader import load_pdf_file





def load_all_documents(data_dir: str, force_reload: bool = False) -> List[Any]:
    data_path = Path(data_dir).resolve()
    logger.info(f"Data path: {data_path}")
    documents= []

    indexed = {} if force_reload else load_indexed_files()
    updated_indexed = {}

    #pdf files
    pdf_files = list(data_path.glob("**/*.pdf"))
    logger.info(f"Found {len(pdf_files)} PDF files: {[str(f) for f in pdf_files]}")
    for pdf_file in pdf_files:
        file_hash = hash_file(pdf_file)

        if indexed.get(str(pdf_file)) == file_hash:
            logger.info(f"Skipping unchanged PDF file: {pdf_file}")
            updated_indexed[str(pdf_file)] = file_hash
            continue

        logger.info(f"Loading PDF file: {pdf_file}")

        try:
            docs = load_pdf_file(pdf_file)

            for doc in docs:
                doc.metadata["source"] = str(pdf_file)
                doc.metadata["file_type"] = "pdf"

            logger.info(f"Loaded {len(docs)} PDF docs from {pdf_file}")
            documents.extend(docs)
            updated_indexed[str(pdf_file)] = file_hash

        except Exception as e:
            logger.error(f"Failed to load PDF file {pdf_file}: {e}")

    #text files
    text_files = list(data_path.glob("**/*.txt"))
    logger.info(f"Found {len(text_files)} text files: {[str(f) for f in text_files]}")
    for text_file in text_files:
        file_hash = hash_file(text_file)

        if indexed.get(str(text_file)) == file_hash:
            logger.info(f"Skipping unchanged text file: {text_file}")
            updated_indexed[str(text_file)] = file_hash
            continue

        logger.info(f"Loading text file: {text_file}")

        try:
            loader = TextLoader(str(text_file), encoding="utf-8")
            docs = loader.load()

            for doc in docs:
                doc.metadata["source"] = str(text_file)
                doc.metadata["file_type"] = "txt"

            logger.info(f"Loaded {len(docs)} text docs from {text_file}")
            documents.extend(docs)
            updated_indexed[str(text_file)] = file_hash

        except Exception as e:
            logger.error(f"Failed to load text file {text_file}: {e}")

    #csv files
    csv_files = list(data_path.glob("**/*.csv"))
    logger.info(f"Found {len(csv_files)} CSV files: {[str(f) for f in csv_files]}")
    for csv_file in csv_files:
        file_hash = hash_file(csv_file)

        if indexed.get(str(csv_file)) == file_hash:
            logger.info(f"Skipping unchanged CSV file: {csv_file}")
            updated_indexed[str(csv_file)] = file_hash
            continue

        logger.info(f"Loading CSV file: {csv_file}")
        try:
            docs = load_csv_as_table(csv_file, rows_per_chunk=100)

            for doc in docs:
                doc.metadata["source"] = str(csv_file)
                doc.metadata["file_type"] = "csv"

            logger.info(f"Loaded {len(docs)} CSV docs from {csv_file}")
            documents.extend(docs)
            updated_indexed[str(csv_file)] = file_hash

        except Exception as e:
            logger.error(f"Failed to load CSV file {csv_file}: {e}")

    #docx files
    docx_files = list(data_path.glob("**/*.docx"))
    logger.info(f"Found {len(docx_files)} DOCX files: {[str(f) for f in docx_files]}")
    for docx_file in docx_files:
        file_hash = hash_file(docx_file)

        if indexed.get(str(docx_file)) == file_hash:
            logger.info(f"Skipping unchanged DOCX file: {docx_file}")
            updated_indexed[str(docx_file)] = file_hash
            continue

        logger.info(f"Loading DOCX file: {docx_file}")
        try:
            loader = Docx2txtLoader(str(docx_file))
            docs = loader.load()

            for doc in docs:
                doc.metadata["source"] = str(docx_file)
                doc.metadata["file_type"] = "docx"

            logger.info(f"Loaded {len(docs)} DOCX docs from {docx_file}")
            documents.extend(docs)
            updated_indexed[str(docx_file)] = file_hash

        except Exception as e:
            logger.error(f"Failed to load DOCX file {docx_file}: {e}")

    #image files
    image_files = list(data_path.glob("**/*.png")) + list(data_path.glob("**/*.jpg"))

    for image_file in image_files:
        file_hash = hash_file(image_file)

        if indexed.get(str(image_file)) == file_hash:
            updated_indexed[str(image_file)] = file_hash
            continue

        docs = load_image_file(image_file)

        documents.extend(docs)
        updated_indexed[str(image_file)] = file_hash

    save_indexed_files(updated_indexed)
    logger.info(f"Total documents loaded: {len(documents)}")

    return documents