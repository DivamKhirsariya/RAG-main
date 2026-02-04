# src/pdf_loader.py

from pathlib import Path
from typing import List
from langchain_core.documents import Document
from unstructured.partition.pdf import partition_pdf
from src.logger import logger
from PIL import Image
import pytesseract
import os


def load_pdf_file(pdf_path: Path) -> List[Document]:
    documents: List[Document] = []
    logger.info(f"Loading PDF (text + tables + images): {pdf_path}")

    try:
        elements = partition_pdf(
            filename=str(pdf_path),
            strategy="hi_res",
            infer_table_structure=True,
            extract_images_in_pdf=True,
        )
    except Exception as e:
        logger.error(f"PDF parsing failed for {pdf_path}: {e}")
        return documents

    for el in elements:
        text = str(el).strip()

        if el.category == "Table":
            text = text.replace("\n", " ")  # ✅ FIX

        if text:
            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "source": str(pdf_path),
                        "file_type": "pdf",
                        "element_type": el.category,
                    }
                )
            )

        image_path = getattr(el.metadata, "image_path", None)
        if image_path and os.path.exists(image_path):
            try:
                img = Image.open(image_path)
                ocr_text = pytesseract.image_to_string(img).strip()
                if ocr_text:
                    documents.append(
                        Document(
                            page_content=ocr_text,
                            metadata={
                                "source": str(pdf_path),
                                "file_type": "pdf",
                                "element_type": "image_ocr",
                            }
                        )
                    )
            except Exception as e:
                logger.warning(f"OCR failed for image in {pdf_path}: {e}")

    logger.info(f"Extracted {len(documents)} elements from {pdf_path}")
    return documents
