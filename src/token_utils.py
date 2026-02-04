import tiktoken

# Gemini ≈ cl100k_base (good approximation)
TOKENIZER = tiktoken.get_encoding("cl100k_base")

def count_tokens(text: str) -> int:
    return len(TOKENIZER.encode(text))
