from qdrant_client import QdrantClient
import qdrant_client as _qdrant_client
from qdrant_client.models import VectorParams, Distance, PointStruct, Filter, FieldCondition, MatchValue
from langchain_text_splitters import RecursiveCharacterTextSplitter
from typing import List, Any
import uuid
import os
from src.config import QDRANT_STORAGE_PATH
from src.embeddings.embedding import BaseEmbedding
from src.logger import logger

_qdrant_client.QdrantClient.__del__ = lambda self: None #Disables destructor, Prevents Streamlit shutdown crashes


class QdrantVectorStore:
    def __init__(self,collection_name: str = "storage",embedding: BaseEmbedding = None,chunk_size: int = 500,chunk_overlap: int = 100,):
        self.collection_name = collection_name
        self.client = QdrantClient(
            path=str(QDRANT_STORAGE_PATH),
            force_disable_check_same_thread=True  # Qdrant uses SQLite internally in local mode,SQLite normally forbids using the same connection across multiple threads,Streamlit uses multiple threads
        )
        # QDRANT_MODE = os.getenv("QDRANT_MODE", "local")
        # QDRANT_URL = os.getenv("QDRANT_URL")

        # if QDRANT_MODE == "server":
        #     self.client = QdrantClient(url=QDRANT_URL)
        # else:
        #     self.client = QdrantClient(path=str(QDRANT_STORAGE_PATH))
        self.embedding = embedding
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self._ensure_collection()

    def _ensure_collection(self):
        collections = self.client.get_collections().collections#List existing collections
        if self.collection_name not in [c.name for c in collections]:#If our collection doesn't exist, create it
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=self.embedding.get_embedding_dimension(),#Embedding dimension from embedding model Eg MiniLM = 384
                    distance=Distance.COSINE,
                ),
            )
            logger.info(f"Created Qdrant collection: {self.collection_name}")

    def build_from_documents(self, documents: List[Any], force_reindex: bool = False):
        if not documents:
            logger.info("No new documents to index.")
            return

        if force_reindex:
            self.client.delete_collection(self.collection_name)
            self._ensure_collection()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
        )

        chunks = splitter.split_documents(documents)
        texts = [c.page_content for c in chunks]#Extract text for embedding
        embeddings = self.embedding.embed(texts)

        points = [
            PointStruct(
                id=str(uuid.uuid4()),
                vector=vec.tolist(),
                payload={
                    "text": chunk.page_content,
                    "source": chunk.metadata.get("source"),
                    "file_type": chunk.metadata.get("file_type"),
                    "element_type": chunk.metadata.get("element_type"),
                },
            )
            for chunk, vec in zip(chunks, embeddings)
        ]

        total_batches = (len(points) + 499) // 500
        logger.info(f"Starting to insert {len(points)} vectors in {total_batches} batches")
        
        for i in range(0, len(points), 500):#Batch insert to avoid large payloads
            batch_num = (i // 500) + 1
            batch_points = points[i:i + 500]
            logger.info(f"Inserting batch {batch_num}/{total_batches} ({len(batch_points)} points)")
            try:
                self.client.upsert(self.collection_name, batch_points)
                logger.info(f"Successfully inserted batch {batch_num}/{total_batches}")
            except Exception as e:
                logger.error(f"Error inserting batch {batch_num}/{total_batches}: {e}")
                raise

        logger.info(f"Successfully inserted all {len(points)} vectors")

    def query(self, query_text: str, top_k: int = 30, file_type: str | None = None):
        query_vector = self.embedding.embed([query_text])[0].tolist()

        search_filter = None
        if file_type:
            search_filter = Filter(
                must=[FieldCondition(key="file_type", match=MatchValue(value=file_type))]
            )

        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=top_k,
            with_payload=True,
            query_filter=search_filter,
        )

        return [{"score": r.score, "metadata": r.payload} for r in results.points]
