import json
import re
import requests
from typing import Any, Dict

from tools import call_tool, select_tool


def query_ollama(prompt: str, model: str = "llama3") -> str:
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json().get("response", "")
    except Exception as exc:
        return f"Error connecting to Ollama: {exc}"


def _extract_json(text: str) -> Dict[str, Any]:
    text = text.strip()
    # Strip markdown code fences if present
    text = re.sub(r"^```json|```$", "", text, flags=re.MULTILINE).strip()

    # Find the first JSON object in the response
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        return {}

    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        try:
            # Remove trailing commas and retry
            cleaned = re.sub(r",\s*}(?!$)", "}", match.group(0))
            cleaned = re.sub(r",\s*](?!$)", "]", cleaned)
            return json.loads(cleaned)
        except json.JSONDecodeError:
            return {}


def get_tool_call(query: str, model: str = "llama3") -> Dict[str, Any]:
    prompt = (
        "You are an assistant with access to these tools:\n"
        "1. Weather(city) - returns weather for a city.\n"
        "2. Time() - returns the current date and time.\n"
        "3. Unit Conversion(value, from_unit, to_unit) - converts between supported units.\n"
        "4. BMI(weight, height) - calculates BMI and category.\n"
        "5. Calculator(expression) - evaluates arithmetic expressions.\n\n"
        "For the user query, return only a JSON object with keys: tool and args.\n"
        "Use tool=null and args={} if no tool is required.\n\n"
        f"User query: {query}\n"
        "Output example:\n"
        "{\"tool\": \"Weather\", \"args\": {\"city\": \"Hyderabad\"}}"
    )
    response = query_ollama(prompt, model=model)
    tool_call = _extract_json(response)
    if not tool_call or "tool" not in tool_call:
        return {
            "tool": None,
            "args": {}
        }

    return {
        "tool": tool_call.get("tool"),
        "args": tool_call.get("args", {}) or {}
    }


def generate_response(query: str, model: str = "llama3") -> str:
    tool_call = get_tool_call(query, model=model)
    tool_name = tool_call.get("tool")
    args = tool_call.get("args", {}) if tool_call else {}

    if not tool_name or tool_name in {"None", "null", "unknown"}:
        # Fallback to a direct Ollama answer when no tool is used.
        return query_ollama(f"Answer the query directly:\n{query}", model=model)

    observation = call_tool(tool_name, args)
    final_prompt = (
        "You are an assistant that receives tool results.\n"
        "Use the original question, the tool call, and the observation to craft a concise final answer.\n\n"
        f"User query: {query}\n"
        f"Tool called: {tool_name}\n"
        f"Tool args: {json.dumps(args)}\n"
        f"Tool observation: {observation}\n\n"
        "Final answer:"
    )
    return query_ollama(final_prompt, model=model)


if __name__ == "__main__":
    queries = [
        "What is the capital of Telangana?",
        "What is the weather in Hyderabad?",
        "Convert 5 km to meters.",
        "What time is it?",
        "Calculate BMI for 70 kg and 1.75 m.",
        "What is 245 * 789?"
    ]
    for q in queries:
        print(f"Query: {q}")
        print(generate_response(q))
        print("---")
