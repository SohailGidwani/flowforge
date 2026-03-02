import ast
import math
from app.engine.tools.base import BaseTool


class CalculatorTool(BaseTool):
    name = "calculator"
    description = "Evaluate a mathematical expression. Input: a math expression like '2 + 2' or 'sqrt(144)'"

    def execute(self, input_str: str) -> str:
        try:
            # Only allow math functions — no builtins
            allowed = {k: v for k, v in math.__dict__.items() if not k.startswith("_")}
            # Validate the expression is safe using AST parsing
            tree = ast.parse(input_str, mode="eval")
            for node in ast.walk(tree):
                if isinstance(node, (ast.Import, ast.ImportFrom, ast.Attribute)):
                    return "Error: unsafe expression"
            result = eval(input_str, {"__builtins__": {}}, allowed)
            return str(result)
        except Exception as e:
            return f"Error: {e}"
