from typing import List, Any
import numpy as np

class BaseEmbedding:
    def embed(self, texts: List[str]) -> np.ndarray:
        raise NotImplementedError

    def get_embedding_dimension(self) -> int:
        raise NotImplementedError

class SentenceTransformerEmbedding(BaseEmbedding):
    def __init__(self, model):
        self.model = model

    def embed(self, texts: List[str]) -> np.ndarray:
        return self.model.encode(texts, show_progress_bar=True)

    def get_embedding_dimension(self) -> int:
        return self.model.get_sentence_embedding_dimension()
