from app.engine.tools.base import BaseTool


class StringTool(BaseTool):
    name = "string_tools"
    description = (
        "Perform string operations. Input format: 'operation|text'. "
        "Operations: word_count, char_count, reverse, upper, lower, title"
    )

    def execute(self, input_str: str) -> str:
        try:
            if "|" not in input_str:
                return f"Word count: {len(input_str.split())}, Char count: {len(input_str)}"

            operation, text = input_str.split("|", 1)
            operation = operation.strip().lower()

            ops = {
                "word_count": lambda t: str(len(t.split())),
                "char_count": lambda t: str(len(t)),
                "reverse": lambda t: t[::-1],
                "upper": lambda t: t.upper(),
                "lower": lambda t: t.lower(),
                "title": lambda t: t.title(),
            }

            if operation in ops:
                return ops[operation](text.strip())
            return f"Unknown operation: {operation}. Available: {', '.join(ops.keys())}"
        except Exception as e:
            return f"Error: {e}"
