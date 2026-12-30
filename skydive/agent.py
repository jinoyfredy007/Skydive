"""One user goal, one allowed write, then a read-only report to Ollama."""
import json
import time
from .desktop import Stop, Window
from .tools import TOOLS, validate

TARGET = "Skydive Lab works!"
PROMPT = f"Open the editor and write ‘{TARGET}’"
SYSTEM = ("You control the active editor. It is already open. "
          "For a write request call type_text once with the exact text inside the quotes. "
          "If no text was specified, ask for it. After the tool returns, report the result briefly.")


def run(desktop, model, exercise, log=print):
    log(f"Request   {PROMPT}")
    desktop.open_app("editor")
    before = desktop.observe()
    if not before.active or before.text:
        raise Stop("Start with a fresh, active document.")
    log("Before    " + before.describe())
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": "Observation: " + before.describe() + "\nRequest: " + PROMPT}]
    reply = model.chat(messages, TOOLS)
    calls = reply.get("tool_calls")
    if calls is None or calls == []:
        log("No action. " + str(reply.get("content") or "Clarification needed.")[:300])
        return False
    log("Tool call " + json.dumps(calls, ensure_ascii=False))
    text = validate(calls, TARGET)
    if desktop.observe() != before:
        raise Stop("Focus or contents changed while the model was working.")
    result = exercise(desktop, text)
    if result is None:
        log("Paused. Finish type_text in skydive/student.py and run again.")
        return False
    if not isinstance(result, Window):
        raise Stop("Return the observation from your function.")
    # Accessibility providers can take a moment to reflect a change. Never repeat a write.
    after = desktop.observe()
    for _ in range(10):
        if after.text or not after.active or after.document != before.document:
            break
        time.sleep(0.05)
        after = desktop.observe()
    log("After     " + after.describe())
    verified = (after.active and after.document == before.document and
                after.app == before.app and after.control == before.control and
                after.text == TARGET)
    messages.extend([reply, {"role": "tool", "tool_name": "type_text",
                             "content": json.dumps({"observed": json.loads(after.describe()),
                                                    "verified": verified})}])
    log("Verified  " + TARGET if verified else "Mismatch. Inspect the editor. No retry.")
    # Second and final model turn. It gets the updated state with no tools available.
    report = model.chat(messages)
    if report.get("tool_calls"):
        log("Stopped at the one-action limit. Ignored an additional request.")
    else:
        log("Model     " + str(report.get("content") or "No summary returned.")[:240])
    return verified
