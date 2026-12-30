"""Shared prompt handling for live and simulated runs."""
import re

from .desktop import Stop

EXAMPLE = "Open the editor and write ‘Skydive Lab works!’"
MAX_TEXT = 120
# An explicit copy command has a known answer. Other requests go to Qwen
# unchanged, even when they contain quoted material to translate or rewrite.
COPY = re.compile(
    r"(?:open the editor and )?(?:write|type|enter) (?:exactly )?"
    r"(?P<quote>[\"'‘“])(?P<text>.*)(?P<end>[\"'’”])[.!]?",
    re.IGNORECASE,
)
CLOSING = {'"': '"', "'": "'", "‘": "’", "“": "”"}


def check_text(text):
    if (not isinstance(text, str) or not text.strip() or
            len(text) > MAX_TEXT or not text.isprintable()):
        raise Stop(f"Use one nonblank, printable line of at most {MAX_TEXT} characters.")
    return text


def literal(prompt):
    """Return a literal only for a direct copy request, not a creative prompt."""
    match = COPY.fullmatch(prompt)
    if match and CLOSING[match["quote"]] == match["end"]:
        return check_text(match["text"])
    return None


def check_prompt(prompt):
    if not isinstance(prompt, str) or not prompt.strip() or not prompt.isprintable():
        raise Stop("Enter a nonblank, single-line prompt.")
    if len(prompt) > 500:
        raise Stop("Keep the prompt within 500 characters.")
    return prompt.strip()


def mentions_editor(prompt):
    return bool(re.search(r"\b(editor|notepad|textedit|write|type|paste|copy|put)\b",
                          prompt, re.I))
