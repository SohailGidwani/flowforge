from app.engine.tools.calculator import CalculatorTool
from app.engine.tools.web_search import WebSearchTool
from app.engine.tools.wikipedia_tool import WikipediaTool
from app.engine.tools.python_exec import PythonExecTool
from app.engine.tools.string_tools import StringTool


def get_all_tools():
    """Return instances of all available tools."""
    return [
        CalculatorTool(),
        WebSearchTool(),
        WikipediaTool(),
        PythonExecTool(),
        StringTool(),
    ]
