from pathlib import Path
from typing import List
from langchain_core.documents import Document
from langchain_community.document_loaders import Docx2txtLoader


class BaseLoader:
    def load(self, file_path: Path) -> List[Document]:
        raise NotImplementedError


class PDFLoader(BaseLoader):
    def load(self, file_path: Path) -> List[Document]:
        from src.loaders.pdf_loader import load_pdf_file
        return load_pdf_file(file_path)


class ImageLoader(BaseLoader):
    def load(self, file_path: Path) -> List[Document]:
        from src.loaders.image_loader import load_image_file
        return load_image_file(file_path)


class CSVLoader(BaseLoader):
    def load(self, file_path: Path) -> List[Document]:
        from src.loaders.csv_table_loader import load_csv_as_table
        return load_csv_as_table(file_path)


class DocxLoader(BaseLoader):
    def load(self, file_path: Path) -> List[Document]:
        loader = Docx2txtLoader(str(file_path))
        return loader.load()


class LoaderFactory:
    @staticmethod
    def get_loader(file_type: str) -> BaseLoader:
        if file_type == "pdf":
            return PDFLoader()
        elif file_type == "image":
            return ImageLoader()
        elif file_type == "csv":
            return CSVLoader()
        elif file_type == "docx":
            return DocxLoader()
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
