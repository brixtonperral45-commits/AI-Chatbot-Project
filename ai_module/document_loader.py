"""Helpers to load and preprocess documents for retrieval or LLM prompts."""


def load_text_file(path: str) -> str:
    """Load a plain text file and return its contents."""
    with open(path, encoding='utf-8') as f:
        return f.read()
