from src.stores.qdrant_store import QdrantVectorStore

class StoreFactory:
    @staticmethod#Because the factory doesn’t maintain any state
    def get_store(store_type: str, **kwargs):
        if store_type == "qdrant":
            return QdrantVectorStore(**kwargs)
        # Add more store types as needed
        else:
            raise ValueError(f"Unsupported store type: {store_type}")
