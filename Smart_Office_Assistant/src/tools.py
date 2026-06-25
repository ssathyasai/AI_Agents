from datetime import datetime
import ast
import operator as op
import re
from typing import Any, Dict

# Safe arithmetic evaluation support
_SUPPORTED_OPERATORS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
    ast.Mod: op.mod,
    ast.FloorDiv: op.floordiv,
}


def _eval_node(node: ast.AST) -> float:
    if isinstance(node, ast.Num):
        return node.n
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.UnaryOp) and type(node.op) in _SUPPORTED_OPERATORS:
        return _SUPPORTED_OPERATORS[type(node.op)](_eval_node(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _SUPPORTED_OPERATORS:
        return _SUPPORTED_OPERATORS[type(node.op)](_eval_node(node.left), _eval_node(node.right))
    raise ValueError("Unsupported expression")


def calculate_expression(expression: str) -> str:
    try:
        parsed = ast.parse(expression, mode="eval")
        result = _eval_node(parsed.body)
        return f"{expression} = {result}"
    except Exception as exc:
        return f"Unable to calculate expression: {exc}"


def get_weather(city: str) -> str:
    weather_data = {
        "Hyderabad": "34°C Sunny",
        "Delhi": "38°C Hot",
        "Mumbai": "30°C Humid",
        "Bangalore": "28°C Cloudy",
        "Chennai": "35°C Rainy",
    }
    return weather_data.get(city, "Weather data not available")


def get_current_time() -> str:
    now = datetime.now()
    return now.strftime("Current Date and Time: %Y-%m-%d %H:%M:%S")


def unit_converter(value: float, from_unit: str, to_unit: str) -> str:
    conversions = {
        ("km", "m"): 1000,
        ("m", "km"): 0.001,
        ("kg", "g"): 1000,
        ("g", "kg"): 0.001,
        ("km", "mi"): 0.621371,
        ("mi", "km"): 1.60934,
    }

    from_unit_norm = _normalize_unit(from_unit)
    to_unit_norm = _normalize_unit(to_unit)

    factor = conversions.get((from_unit_norm, to_unit_norm))
    if factor is not None:
        result = value * factor
        return f"{value} {from_unit_norm} = {result} {to_unit_norm}"
    return "Conversion not supported"


def calculate_bmi(weight: float, height: float) -> str:
    bmi = weight / (height ** 2)
    if bmi < 18.5:
        category = "Underweight"
    elif 18.5 <= bmi < 24.9:
        category = "Normal weight"
    elif 25 <= bmi < 29.9:
        category = "Overweight"
    else:
        category = "Obese"
    return f"BMI: {bmi:.2f}, Category: {category}"


def _normalize_unit(unit: str) -> str:
    unit = unit.strip().lower()
    return {
        "kilometer": "km",
        "kilometers": "km",
        "meter": "m",
        "meters": "m",
        "kilogram": "kg",
        "kilograms": "kg",
        "gram": "g",
        "grams": "g",
        "mile": "mi",
        "miles": "mi",
    }.get(unit, unit)


def call_tool(tool_name: str, args: Dict[str, Any]) -> str:
    tool_name = tool_name.strip().lower()

    if tool_name in {"weather", "get_weather", "weather tool"}:
        return get_weather(args.get("city", ""))
    if tool_name in {"time", "get_current_time", "time tool"}:
        return get_current_time()
    if tool_name in {"unit conversion", "unit_converter", "convert", "unit conversion tool"}:
        return unit_converter(float(args.get("value", 0)), args.get("from_unit", ""), args.get("to_unit", ""))
    if tool_name in {"bmi", "calculate_bmi", "bmi tool"}:
        return calculate_bmi(float(args.get("weight", 0)), float(args.get("height", 0)))
    if tool_name in {"calculator", "calculate_expression", "calculator tool"}:
        return calculate_expression(args.get("expression", ""))

    return "Tool not found"


def select_tool(query: str) -> str:
    query_lower = query.lower()
    if "weather" in query_lower:
        return "Weather"
    if "time" in query_lower or "date" in query_lower:
        return "Time"
    if any(keyword in query_lower for keyword in ["convert", "to", "meters", "km", "kg", "g", "miles", "kilometers"]):
        return "Unit Conversion"
    if "bmi" in query_lower or ("weight" in query_lower and "height" in query_lower):
        return "BMI"
    if any(op in query_lower for op in ["+", "-", "*", "/", "calculate", "sum", "multiply", "divide"]):
        return "Calculator"
    return "Unknown Tool"


if __name__ == "__main__":
    print(get_weather("Hyderabad"))
    print(get_current_time())
    print(unit_converter(10, "km", "m"))
    print(unit_converter(5000, "m", "km"))
    print(unit_converter(2, "kg", "g"))
    print(calculate_bmi(70, 1.75))
    examples = [
        "What is the weather in Hyderabad?",
        "245 * 789",
        "What is the time?",
        "Convert 5 km into meters.",
        "Calculate BMI for 70 kg and 1.75 m."
    ]
    for q in examples:
        print(f"User Query: {q}")
        print(f"Selected Tool: {select_tool(q)}\n")
