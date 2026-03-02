from app.engine.tools.calculator import CalculatorTool
from app.engine.tools.string_tools import StringTool
from app.engine.tools.python_exec import PythonExecTool


def test_calculator_basic():
    calc = CalculatorTool()
    assert calc.execute("2 + 2") == "4"
    assert calc.execute("10 * 5") == "50"
    assert calc.execute("100 / 4") == "25.0"


def test_calculator_math_functions():
    calc = CalculatorTool()
    assert calc.execute("sqrt(144)") == "12.0"
    assert calc.execute("pow(2, 10)") == "1024.0"


def test_calculator_error():
    calc = CalculatorTool()
    result = calc.execute("invalid expression !!!")
    assert "Error" in result


def test_calculator_safety():
    calc = CalculatorTool()
    result = calc.execute("__import__('os').system('ls')")
    assert "Error" in result


def test_string_word_count():
    st = StringTool()
    assert st.execute("word_count|hello world foo bar") == "4"


def test_string_char_count():
    st = StringTool()
    assert st.execute("char_count|hello") == "5"


def test_string_reverse():
    st = StringTool()
    assert st.execute("reverse|hello") == "olleh"


def test_string_upper():
    st = StringTool()
    assert st.execute("upper|hello") == "HELLO"


def test_string_no_operation():
    st = StringTool()
    result = st.execute("hello world")
    assert "Word count: 2" in result


def test_python_exec_basic():
    pe = PythonExecTool()
    result = pe.execute("print(2 + 2)")
    assert "4" in result


def test_python_exec_blocked_import():
    pe = PythonExecTool()
    result = pe.execute("import os\nos.listdir('.')")
    assert "not allowed" in result


def test_python_exec_error():
    pe = PythonExecTool()
    result = pe.execute("1/0")
    assert "Error" in result
