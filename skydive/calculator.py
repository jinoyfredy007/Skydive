"""A small keypad language. Only the number read back from the app can be copied."""
import re
import time
from .desktop import Stop

SYMBOLS = str.maketrans({"×": "*", "x": "*", "X": "*", "÷": "/", "−": "-"})
BINARY = re.compile(r"([0-9]{1,4}) *([-+*/]) *([0-9]{1,4})")


def expression(value):
    if not isinstance(value, str) or len(value) > 40:
        raise Stop("Expected a short arithmetic expression.")
    match = BINARY.fullmatch(value.translate(SYMBOLS).strip())
    if not match:
        raise Stop("Use two whole numbers from 0 to 9999 with +, -, * or /.")
    left, op, right = match.groups()
    a, b = int(left), int(right)
    if op == "/" and (b == 0 or a % b):
        raise Stop("Choose a nonzero divisor and a whole-number answer.")
    return f"{a}{op}{b}"


def requested_expression(prompt):
    """Check explicit symbolic math independently of the model's interpretation."""
    source = prompt.translate(SYMBOLS)
    if not re.search(r"[0-9] *[-+*/] *[0-9]", source):
        return None
    matches = list(BINARY.finditer(source))
    if len(matches) != 1:
        raise Stop("Use a single arithmetic operation.")
    match = matches[0]
    prefix, suffix = source[:match.start()].rstrip(), source[match.end():].lstrip()
    if (re.search(r"[0-9.+*/-]$|[0-9],$", prefix) or
            re.match(r"[0-9+*/%-]|[.,][0-9]", suffix)):
        raise Stop("Use a single operation on two whole numbers from 0 to 9999.")
    return expression(match.group())


def check_answer(keys):
    """Independent cross-check and practice simulator. No eval or executable input."""
    left, op, right = BINARY.fullmatch(expression(keys)).groups()
    a, b = int(left), int(right)
    if op == "/":
        return str(a // b)
    return str({"+": a + b, "-": a - b, "*": a * b}[op])


def display_number(raw):
    # Accept whole numbers and conventional groups of three. Reject expressions.
    value = re.sub(r"[\u200e\u200f\u2066-\u2069]", "", raw).strip().replace("−", "-")
    if not re.fullmatch(r"-?(?:[0-9]+|[0-9]{1,3}(?:[,.' \u00a0\u202f][0-9]{3})+)", value):
        raise Stop("Calculator did not show a supported whole number.")
    return re.sub(r"[^0-9-]", "", value)


class Keypad:
    """Platform adapters provide launch, observe and press for a bound window."""
    def calculate(self, value):
        keys = expression(value)
        expected = check_answer(keys)
        # A fresh lab window only. Never use global keyboard shortcuts.
        for key in "C" + keys + "=":
            self.press(key)
            time.sleep(0.08)
        for _ in range(20):
            result = self.observe()
            if result.text == expected:
                return result
            time.sleep(0.07)
        raise Stop("Calculator readback did not match the arithmetic. Nothing copied.")
