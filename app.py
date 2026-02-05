import streamlit as st
from src.search import RAGSearch
from src.logger import logger

st.set_page_config(page_title="RAG", layout="centered")
st.title("📚 RAG Question Answering")

@st.cache_resource#Create this object once and reuse it
def load_rag():
    logger.info("Initializing RAGSearch for Streamlit")
    return RAGSearch()

rag = load_rag()

query = st.text_area(
    "Enter your question",
    placeholder="What is cuff size and placement in hypertension?",
    height=120
)

if st.button("🔍 Search"):
    if not query.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Generating answer..."):
            answer = rag.search_and_summarize(query)
            st.subheader("✅ Answer")
            st.write(answer)
