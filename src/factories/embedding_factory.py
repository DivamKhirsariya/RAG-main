from src.embeddings.embedding import BaseEmbedding, SentenceTransformerEmbedding

class EmbeddingFactory:
    @staticmethod#Because the factory doesn’t maintain any state
    def get_embedding(embedding_type: str, model=None) -> BaseEmbedding:
        if embedding_type == "sentence_transformer":
            return SentenceTransformerEmbedding(model)
        # Add more embedding types as needed
        else:
            raise ValueError(f"Unsupported embedding type: {embedding_type}")
