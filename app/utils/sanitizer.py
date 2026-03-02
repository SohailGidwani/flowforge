import re

# Maximum prompt length (characters)
MAX_PROMPT_LENGTH = 2000


def sanitize_prompt(prompt: str) -> str:
    """Sanitize user-submitted prompts."""
    if not prompt:
        return ""

    # Truncate to max length
    prompt = prompt[:MAX_PROMPT_LENGTH]

    # Remove control characters (keep newlines and tabs)
    prompt = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", prompt)

    # Strip leading/trailing whitespace
    prompt = prompt.strip()

    return prompt
