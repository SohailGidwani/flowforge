import io
import contextlib
from app.engine.tools.base import BaseTool


class PythonExecTool(BaseTool):
    name = "python_exec"
    description = "Execute Python code and return the output. Input: Python code to run"

    # Disallowed modules/builtins for sandboxing
    BLOCKED_IMPORTS = {"os", "sys", "subprocess", "shutil", "pathlib", "socket", "http", "urllib", "requests"}

    def execute(self, input_str: str) -> str:
        # Basic safety check
        for blocked in self.BLOCKED_IMPORTS:
            if f"import {blocked}" in input_str or f"from {blocked}" in input_str:
                return f"Error: import of '{blocked}' is not allowed for security reasons"

        try:
            stdout = io.StringIO()
            local_vars = {}
            with contextlib.redirect_stdout(stdout):
                exec(input_str, {"__builtins__": __builtins__}, local_vars)
            output = stdout.getvalue()
            if not output and "result" in local_vars:
                output = str(local_vars["result"])
            return output if output else "(no output)"
        except Exception as e:
            return f"Error: {e}"
