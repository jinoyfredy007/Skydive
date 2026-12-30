"""Tool definitions describe requests. Python still decides whether to run one."""
from .desktop import Stop

TOOLS = [{
    "type": "function",
    "function": {
        "name": "type_text",
        "description": ("Insert the exact requested text into the empty, active "
                        "scratch document. Omit the surrounding quotation marks."),
        "parameters": {
            "type": "object",
            "properties": {"text": {"type": "string", "minLength": 1, "maxLength": 120}},
            "required": ["text"],
            "additionalProperties": False,
        },
    },
}]


def validate(calls, expected):
    if not isinstance(calls, list) or len(calls) != 1:
        raise Stop("Expected exactly one tool call.")
    call = calls[0]
    if not isinstance(call, dict) or call.get("type", "function") != "function":
        raise Stop("Malformed tool call.")
    fn = call.get("function")
    if not isinstance(fn, dict) or fn.get("name") != "type_text":
        raise Stop("Unknown tool.")
    args = fn.get("arguments")
    if not isinstance(args, dict) or set(args) != {"text"}:
        raise Stop("Expected just the text argument.")
    value = args["text"]
    if not isinstance(value, str) or not 1 <= len(value) <= 120 or not value.isprintable():
        raise Stop("Use one short, printable line.")
    if value != expected:
        raise Stop("The proposed text differs from the request. Nothing typed.")
    return value
