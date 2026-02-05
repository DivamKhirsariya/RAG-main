import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.llms import Ollama
from sentence_transformers import SentenceTransformer

from src.config import DATA_DIR
from src.data_loader import load_all_documents
from src.factories.embedding_factory import EmbeddingFactory
from src.factories.store_factory import StoreFactory
from src.logger import logger
from src.token_utils import count_tokens
from src.structured_query import count_patients_with_condition

load_dotenv()


def is_count_query(query: str) -> bool:
    query = query.lower()
    return (
        "how many" in query
        or "count" in query
        or "number of" in query
    )


def extract_condition(query: str) -> str | None:
    query = query.lower()
    known_conditions = ["cancer", "diabetes", "asthma", "obesity"]
    for condition in known_conditions:
        if condition in query:
            return condition
    return None


class RAGSearch:
    def __init__(self):
        force_reindex = os.getenv("FORCE_REINDEX", "false").lower() == "true"

        model = SentenceTransformer(
            os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        )
        embedding = EmbeddingFactory.get_embedding(
            "sentence_transformer",
            model=model
        )

        self.vectorstore = StoreFactory.get_store(
            "qdrant",
            collection_name="storage",
            embedding=embedding,
        )

        documents = load_all_documents(
            str(DATA_DIR),
            force_reload=force_reindex
        )
        self.vectorstore.build_from_documents(
            documents,
            force_reindex
        )

        provider = os.getenv("LLM_PROVIDER", "google").lower()

        if provider == "google":
            self.llm = ChatGoogleGenerativeAI(
                api_key=os.getenv("GOOGLE_API_KEY"),
                model="gemini-2.5-flash"
            )
            logger.info("Using Google Gemini")
        else:
            self.llm = Ollama(
                base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
                model=os.getenv("OLLAMA_MODEL", "llama3:8b")
            )
            logger.info("Using Ollama")

        logger.info("RAG system initialized")


    def search_and_summarize(self, query: str, top_k: int = 5) -> str:

        if is_count_query(query):
            condition = extract_condition(query)
            if condition:
                count, source = count_patients_with_condition(condition)
                return (
                    f"There are {count} patients with {condition}.\n\n"
                    f"(Source: {source})"
                )


        # Retrieve a small candidate set
        CANDIDATE_K = max(top_k, 10)
        results = self.vectorstore.query(
            query,
            top_k=CANDIDATE_K
        )

        if not results:
            return "No relevant documents found."

        # Re-rank by similarity score
        results = sorted(
            results,
            key=lambda r: r["score"],
            reverse=True
        )

        # Apply similarity threshold
        SCORE_THRESHOLD = 0.6
        filtered = [
            r for r in results
            if r["score"] >= SCORE_THRESHOLD
        ]

        # Fallback if threshold removes everything
        if not filtered:
            filtered = results[:3]

        # Cap final context size
        MAX_CONTEXT_CHUNKS = 7
        final_chunks = filtered[:MAX_CONTEXT_CHUNKS]

        # Collect sources
        sources = {
            r["metadata"].get("source")
            for r in final_chunks
            if r["metadata"].get("source")
        }

        # Build focused context
        context = "\n\n".join(
            r["metadata"]["text"][:800]
            for r in final_chunks
        )
        prompt = f"""
Answer the question using ONLY the context below.

Rules:
- Do not hallucinate
- Use only the context
- If information is missing, clearly say so
- Be concise and structured
- Do NOT add any information outside the context

Question:
{query}

Context:
{context}

Answer:
"""

        # Token logging
        input_tokens = count_tokens(prompt)
        logger.info(f"Prompt tokens: {input_tokens}")

        response = self.llm.invoke(prompt)
        output_text = (
            response.content
            if hasattr(response, "content")
            else str(response)
        )

        output_tokens = count_tokens(output_text)
        logger.info(
            f"Output tokens: {output_tokens} | "
            f"Total tokens: {input_tokens + output_tokens}"
        )

        # Force flush for Streamlit
        for handler in logger.handlers:
            handler.flush()

        # Append sources
        source_text = ", ".join(sorted(sources))
        return f"{output_text}\n\n(Source: {source_text})"



# # src/search.py

# import os
# from dotenv import load_dotenv
# from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain_community.llms import Ollama
# from sentence_transformers import SentenceTransformer

# from src.config import DATA_DIR
# from src.data_loader import load_all_documents
# from src.factories.embedding_factory import EmbeddingFactory
# from src.factories.store_factory import StoreFactory
# from src.logger import logger
# from src.token_utils import count_tokens

# load_dotenv()


# class RAGSearch:
#     def __init__(self):
#         force_reindex = os.getenv("FORCE_REINDEX", "false").lower() == "true"
#         logger.info(f"Force reindex: {force_reindex}")

#         # Create embedding using factory
#         embedding_model_name = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
#         model = SentenceTransformer(embedding_model_name)
#         embedding = EmbeddingFactory.get_embedding("sentence_transformer", model=model)

#         # Create vector store using factory
#         self.vectorstore = StoreFactory.get_store("qdrant", collection_name="storage", embedding=embedding)

#         documents = load_all_documents(
#             data_dir=str(DATA_DIR),
#             force_reload=force_reindex
#         )

#         self.vectorstore.build_from_documents(
#             documents,
#             force_reindex=force_reindex
#         )

#         llm_provider = os.getenv("LLM_PROVIDER", "google").lower()

#         if llm_provider == "google":
#             api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
#             if not api_key:
#                 raise ValueError("GOOGLE_API_KEY / GEMINI_API_KEY missing")

#             self.llm = ChatGoogleGenerativeAI(
#                 api_key=api_key,
#                 model="gemini-2.5-flash"
#             )
#             logger.info("Using Google Gemini")

#         elif llm_provider == "ollama":
#             self.llm = Ollama(
#                 base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
#                 model=os.getenv("OLLAMA_MODEL", "llama3:8b")
#             )
#             logger.info("Using Ollama")

#         else:
#             raise ValueError(f"Unsupported LLM provider: {llm_provider}")

#         logger.info("RAG system initialized")

#     def search_and_summarize(self, query: str, top_k: int = 30) -> str:
#         results = self.vectorstore.query(query, top_k=top_k)

#         if not results:
#             return "No relevant documents found."

#         texts = [r["metadata"].get("text", "")[:5000] for r in results]
#         context = "\n\n".join(texts)

#         prompt = f"""
# Answer the following question based strictly on the provided context.

# Rules:
# - Do not hallucinate
# - Use only the context
# - If information is missing, clearly say so
# - Be concise and structured

# Question:
# {query}

# Context:
# {context}

# Answer:
# """

#         input_tokens = count_tokens(prompt)
#         logger.info(f"Prompt tokens: {input_tokens}")

#         response = self.llm.invoke(prompt)
#         output_text = response.content if hasattr(response, "content") else str(response)

#         output_tokens = count_tokens(output_text)
#         logger.info(
#             f"Output tokens: {output_tokens} | "
#             f"Total tokens: {input_tokens + output_tokens}"
#         )

#         return output_text
