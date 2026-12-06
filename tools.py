
import ast
import operator
from pathlib import Path
from ddgs import DDGS


# ==========================================
# TOOL 1: CALCULATOR
# ==========================================

def calculator(expression):
    """Safely evaluates basic mathematical expressions."""

    allowed_operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
        ast.FloorDiv: operator.floordiv,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos
    }

    def evaluate(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in allowed_operators:
            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Exponent is too large.")

            result = allowed_operators[type(node.op)](left, right)

            if isinstance(result, (int, float)) and abs(result) > 1e100:
                raise ValueError("Result is too large.")

            return result

        if isinstance(node, ast.UnaryOp) and type(node.op) in allowed_operators:
            return allowed_operators[type(node.op)](evaluate(node.operand))

        raise ValueError("Invalid mathematical expression.")

    try:
        tree = ast.parse(expression, mode="eval")
        result = evaluate(tree.body)
        return f"Calculation result: {result}"

    except Exception as error:
        return f"Calculation error: {error}"


# ==========================================
# TOOL 2: WEB SEARCH
# ==========================================

def web_search(query):
    """Searches the internet using DuckDuckGo."""

    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))

        if not results:
            return "No search results found."

        formatted_results = []

        for index, result in enumerate(results, start=1):
            formatted_results.append(
                f"{index}. Title: {result.get('title', 'N/A')}\n"
                f"URL: {result.get('href', 'N/A')}\n"
                f"Summary: {result.get('body', 'N/A')}"
            )

        return "\n\n".join(formatted_results)

    except Exception as error:
        return f"Web search error: {error}"


# ==========================================
# TOOL 3: FILE READER
# ==========================================

def read_file(filename):
    """Reads text files from the project's data folder."""

    data_folder = Path(__file__).resolve().parent / "data"

    try:
        requested_path = Path(filename)

        if requested_path.name != filename or requested_path.suffix.lower() != ".txt":
            return "Error: Only .txt files inside the data folder are allowed."

        file_path = (data_folder / filename).resolve()

        if not file_path.is_relative_to(data_folder.resolve()):
            return "Error: Access outside the data folder is not allowed."

        if not file_path.is_file():
            return f"Error: File '{filename}' was not found."

        content = file_path.read_text(encoding="utf-8")
        return f"File content:\n{content}"

    except Exception as error:
        return f"File reading error: {error}"


# ==========================================
# TOOL REGISTRY
# ==========================================

AVAILABLE_TOOLS = {
    "calculator": calculator,
    "web_search": web_search,
    "read_file": read_file
}
