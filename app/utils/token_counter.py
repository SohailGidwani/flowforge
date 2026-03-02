def estimate_tokens(text: str) -> int:
    """Rough token count estimate (~1.3 tokens per word for English text)."""
    if not text:
        return 0
    return int(len(text.split()) * 1.3)
