"""One user goal, one allowed write, then a read-only report to Ollama."""
import json
import time
from .desktop import Stop, Window
from .tools import TOOLS, validate
from .prompts import EXAMPLE, check_prompt, literal

SYSTEM = ("You have one tool, type_text. The scratch editor is already open. "
          "For a writing request, call type_text once with the finished line, up to "
          "120 printable characters. If asked to copy text, preserve it exactly "
          "without the surrounding quotes. For creative or transformation tasks, "
          "compose the answer yourself and pass only that answer to the tool. "
          "If unclear or another action is needed, ask a question without calling a tool. "
          "After the tool returns, report the observed result briefly.")


def run(desktop, model, exercise, log=print, *, prompt=EXAMPLE):
    prompt = check_prompt(prompt)
    expected = literal(prompt)
    log(f"Request   {prompt}")
    desktop.open_app("editor")
    before = desktop.observe()
    if not before.active or before.text:
        raise Stop("Start with a fresh, active document.")
    log("Before    " + before.describe())
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": "Observation: " + before.describe() + "\nRequest: " + prompt}]
    reply = model.chat(messages, TOOLS)
    calls = reply.get("tool_calls")
    if calls is None or calls == []:
        log("No action. " + str(reply.get("content") or "Clarification needed.")[:300])
        return False
    log("Tool call " + json.dumps(calls, ensure_ascii=False))
    text = validate(calls, expected)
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
                after.text == text)
    messages.extend([reply, {"role": "tool", "tool_name": "type_text",
                             "content": json.dumps({"observed": json.loads(after.describe()),
                                                    "verified": verified})}])
    log("Verified edit  " + text if verified else "Mismatch. Inspect the editor. No retry.")
    if verified and expected is None:
        log("The editor matches the tool call. Does the line meet your request?")
    # Second and final model turn. It gets the updated state with no tools available.
    report = model.chat(messages)
    if report.get("tool_calls"):
        log("Stopped at the one-action limit. Ignored an additional request.")
    else:
        log("Model     " + str(report.get("content") or "No summary returned.")[:240])
    return verified
