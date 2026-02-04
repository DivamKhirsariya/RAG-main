from typing import List, Any
from langchain_text_splitters import RecursiveCharacterTextSplitter
import numpy as np
from src.logger import logger
from src.token_utils import count_tokens



class EmbeddingPipeline:
    def __init__(self, model, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.model = model
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_documents(self, documents: List[Any]) -> List[Any]:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""],
        )
        chunks = splitter.split_documents(documents)
        logger.info(f"Split {len(documents)} documents into {len(chunks)} chunks.")
        return chunks

    def embed_chunks(self, chunks: List[Any]) -> np.ndarray:
        texts = [chunk.page_content for chunk in chunks]
        logger.info(f"Generating embeddings for {len(texts)} chunks...")
        total_tokens = sum(count_tokens(t) for t in texts)

        logger.info(
            f"Embedding {len(texts)} chunks | "
            f"Total embedding tokens: {total_tokens}"
        )
        embeddings = self.model.encode(texts, show_progress_bar=True)
        return embeddings
