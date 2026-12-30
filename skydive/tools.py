"""Advertise only the tools that can run and validate every returned argument."""
from .desktop import Stop
from .prompts import MAX_TEXT, check_text
from .calculator import expression


def tool(name, description, arg, **constraints):
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "required": [arg], "additionalProperties": False,
                       "properties": {arg: {"type": "string", **constraints}}}
    }}


OPEN = tool("open_app", "Open Calculator for arithmetic or a new blank editor document.",
            "app", enum=["calculator", "editor"])
CALCULATE = tool("calculate", "Press buttons in the active Calculator. Supply a binary expression "
                 "such as 21*4 using +, -, * or /. Read back the display.", "expression")
TYPE = tool("type_text", "Enter one finished line in the active scratch editor. "
            "For a numeric result use only the observed Calculator value.",
            "text", minLength=1, maxLength=MAX_TEXT)


def validate(calls, available, expected=None):
    if not isinstance(calls, list) or len(calls) != 1:
        raise Stop("Expected exactly one tool call.")
    call = calls[0]
    if not isinstance(call, dict) or call.get("type", "function") != "function":
        raise Stop("Malformed tool call.")
    fn = call.get("function")
    if not isinstance(fn, dict):
        raise Stop("Missing tool function.")
    name = fn.get("name")
    schema = next((t["function"] for t in available if t["function"]["name"] == name), None)
    if schema is None:
        raise Stop("Tool unavailable for the current window.")
    key = schema["parameters"]["required"][0]
    args = fn.get("arguments")
    if not isinstance(args, dict) or set(args) != {key}:
        raise Stop(f"Expected just the {key} argument.")
    value = args[key]
    if name == "open_app":
        if value not in ("calculator", "editor"):
            raise Stop("Unknown app.")
    elif name == "calculate":
        value = expression(value)
    else:
        value = check_text(value)
        if expected is not None and value != expected:
            raise Stop("The proposed text differs from the request or display. Nothing typed.")
    return name, value
