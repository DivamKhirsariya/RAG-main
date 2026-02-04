from qdrant_client import QdrantClient
import qdrant_client as _qdrant_client
from qdrant_client.models import (
    VectorParams,
    Distance,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
)
from langchain_text_splitters import RecursiveCharacterTextSplitter
from typing import List, Any
import uuid

from src.embeddings.embedding import BaseEmbedding
from src.logger import logger

_qdrant_client.QdrantClient.__del__ = lambda self: None


class QdrantVectorStore:
    def __init__(
        self,
        collection_name: str = "storage",
        embedding: BaseEmbedding = None,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
    ):
        self.collection_name = collection_name
        self.client = QdrantClient(path="./qdrant_storage")
        self.embedding = embedding
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self._ensure_collection()

    def _ensure_collection(self):
        collections = self.client.get_collections().collections
        if self.collection_name not in [c.name for c in collections]:
            size = self.embedding.get_embedding_dimension()
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=size,
                    distance=Distance.COSINE,
                ),
            )
            logger.info(f"Created Qdrant collection: {self.collection_name}")

    def build_from_documents(self, documents: List[Any], force_reindex: bool = False):
        if not documents:
            logger.info("No new documents to index.")
            return

        if force_reindex:
            logger.warning("Force reindex enabled. Rebuilding Qdrant collection.")
            self.client.delete_collection(self.collection_name)
            self._ensure_collection()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""],
        )
        chunks = splitter.split_documents(documents)
        if not chunks:
            logger.info("No chunks created.")
            return

        texts = [chunk.page_content for chunk in chunks]
        logger.info(f"Generating embeddings for {len(texts)} chunks...")
        embeddings = self.embedding.embed(texts)

        points = []
        for chunk, vector in zip(chunks, embeddings):
            points.append(
                PointStruct(
                    id=str(uuid.uuid4()),
                    vector=vector.tolist(),
                    payload={
                        "text": chunk.page_content,
                        "source": chunk.metadata.get("source"),
                        "file_type": chunk.metadata.get("file_type"),
                        "element_type": chunk.metadata.get("element_type"),
                    },
                )
            )

        BATCH_SIZE = 500
        for i in range(0, len(points), BATCH_SIZE):
            batch = points[i : i + BATCH_SIZE]
            self.client.upsert(
                collection_name=self.collection_name,
                points=batch,
            )
            logger.info(f"Inserted batch {i // BATCH_SIZE + 1}")

        logger.info(f"Inserted {len(points)} vectors into Qdrant")

    def query(self, query_text: str, top_k: int = 30, file_type: str | None = None):
        query_vector = self.embedding.embed([query_text])[0].tolist()

        search_filter = None
        if file_type:
            search_filter = Filter(
                must=[
                    FieldCondition(
                        key="file_type",
                        match=MatchValue(value=file_type),
                    )
                ]
            )

        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=top_k,
            with_payload=True,
            query_filter=search_filter,
        )

        return [
            {
                "score": point.score,
                "metadata": point.payload,
            }
            for point in results.points
        ]
