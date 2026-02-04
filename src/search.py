# src/search.py

import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.llms import Ollama

from src.data_loader import load_all_documents
from src.qdrant_store import QdrantVectorStore
from src.logger import logger
from src.token_utils import count_tokens

load_dotenv()


class RAGSearch:
    def __init__(self):
        force_reindex = os.getenv("FORCE_REINDEX", "false").lower() == "true"
        logger.info(f"Force reindex: {force_reindex}")

        self.vectorstore = QdrantVectorStore(collection_name="storage")

        documents = load_all_documents(
            data_dir="data",
            force_reload=force_reindex
        )

        self.vectorstore.build_from_documents(
            documents,
            force_reindex=force_reindex
        )

        llm_provider = os.getenv("LLM_PROVIDER", "google").lower()

        if llm_provider == "google":
            api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
            if not api_key:
                raise ValueError("GOOGLE_API_KEY / GEMINI_API_KEY missing")

            self.llm = ChatGoogleGenerativeAI(
                api_key=api_key,
                model="gemini-2.5-flash"
            )
            logger.info("Using Google Gemini")

        elif llm_provider == "ollama":
            self.llm = Ollama(
                base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
                model=os.getenv("OLLAMA_MODEL", "llama3:8b")
            )
            logger.info("Using Ollama")

        else:
            raise ValueError(f"Unsupported LLM provider: {llm_provider}")

        logger.info("RAG system initialized")

    def search_and_summarize(self, query: str, top_k: int = 30) -> str:
        results = self.vectorstore.query(query, top_k=top_k)

        if not results:
            return "No relevant documents found."

        texts = [r["metadata"]["text"][:5000] for r in results]
        context = "\n\n".join(texts)

        prompt = f"""
Answer the following question based strictly on the provided context.

Rules:
- Do not hallucinate
- Use only the context
- If information is missing, clearly say so
- Be concise and structured

Question:
{query}

Context:
{context}

Answer:
"""

        input_tokens = count_tokens(prompt)
        logger.info(f"Prompt tokens: {input_tokens}")

        response = self.llm.invoke(prompt)
        output_text = response.content if hasattr(response, "content") else str(response)

        output_tokens = count_tokens(output_text)
        logger.info(
            f"Output tokens: {output_tokens} | "
            f"Total tokens: {input_tokens + output_tokens}"
        )

        return output_text
