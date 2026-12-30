"""One model-selected action per turn. Every tool returns a fresh observation."""
import json
import re
import time
from .calculator import check_answer, requested_expression
from .desktop import Stop, Window
from .prompts import EXAMPLE, check_prompt, literal, mentions_editor
from .tools import OPEN, CALCULATE, TYPE, validate

LIMIT = 5
SYSTEM = """You control two apps. Call exactly ONE tool for the next step, then wait.
open_app unlocks that app's actions. Calculator offers calculate. Editor offers type_text.
Use Calculator for math. Use its observed number alone if copying an answer.
For writing, pass the finished line to type_text, preserving exact quoted text for copy requests.
If finished, report only verified actions. If unclear, ask a question."""


def record(messages, reply, name, **result):
    messages.extend([reply, {"role": "tool", "tool_name": name,
                            "content": json.dumps(result, ensure_ascii=False)}])


def edit(desktop, exercise, text, before, log):
    result = exercise(desktop, text)
    if result is None:
        log("Paused. Finish type_text in skydive/student.py and run again.")
        return None
    if not isinstance(result, Window):
        raise Stop("Return the observation from your function.")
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
    log("Verified edit  " + text if verified else "Mismatch. Inspect the editor. No retry.")
    return after, verified


def run(desktop, model, exercise, log=print, *, prompt=EXAMPLE):
    prompt = check_prompt(prompt)
    expected = literal(prompt)
    requested = None if expected is not None else requested_expression(prompt)
    wants_editor = mentions_editor(prompt)
    needs_display = requested is not None or (
        expected is None and re.search(r"\b(in|using|with) (the )?calculator\b", prompt, re.I))
    log(f"Request   {prompt}")
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt +
                "\nNo lab app is open. Which app do you need first? Call open_app now."}]
    available = [OPEN]
    current = before = answer = None
    opened = set()
    for step in range(1, LIMIT + 1):
        reply = model.chat(messages, available)
        calls = reply.get("tool_calls")
        if calls is None or calls == []:
            if answer is not None and not wants_editor and "editor" not in opened:
                log("Model     " + str(reply.get("content") or answer)[:240])
                return True
            log("No action. " + str(reply.get("content") or "Clarification needed.")[:300])
            return False
        log(f"Step {step} | Tool call " + json.dumps(calls, ensure_ascii=False))
        name, value = validate(calls, available, answer if answer is not None else expected)
        if current is not None and current.observe() != before:
            raise Stop("Focus or contents changed while the model was working.")

        if name == "open_app":
            if value in opened:
                raise Stop("Already opened this app. Stopping to avoid a loop.")
            opened.add(value)
            if value == "editor":
                if answer is not None and not wants_editor:
                    raise Stop("A result is ready. Ask for the editor explicitly to copy it.")
                desktop.open_app(value)
                current = desktop
                before = current.observe()
                if not before.active or before.text:
                    raise Stop("Start with a fresh, active document.")
                observed = json.loads(before.describe())
                available = [TYPE]
            else:
                if expected is not None:
                    raise Stop("An exact copy request does not need Calculator.")
                current = desktop.calculator()
                current.launch()
                before = current.observe()
                # Restored display contents may predate this task. Never send them.
                observed = {"app": "Calculator", "control": before.control, "ready": True}
                available = [CALCULATE]
            if not before.active:
                raise Stop("The new app is not active.")
            log("Before    " + json.dumps(observed, ensure_ascii=False))
            record(messages, reply, name, observed=observed)
        elif name == "calculate":
            if requested is not None and requested != value:
                raise Stop("The proposed expression differs from the request.")
            result = current.calculate(value)
            if (not result.active or result.document != before.document or
                    result.app != before.app or result.control != before.control or
                    result.text != check_answer(value) or current.observe() != result):
                raise Stop("Calculator display or window mismatch. Nothing copied.")
            before = result
            answer = before.text
            log("Calculator display  " + answer)
            record(messages, reply, name, expression=value, result=answer,
                   observed=json.loads(before.describe()), verified=True)
            available = [OPEN]
        elif name == "type_text":
            if needs_display and answer is None:
                raise Stop("Missing Calculator observation. Nothing typed.")
            outcome = edit(desktop, exercise, value, before, log)
            if outcome is None:
                return False
            after, verified = outcome
            record(messages, reply, name, observed=json.loads(after.describe()), verified=verified)
            if verified and expected is None and answer is None:
                log("The editor matches the tool call. Does the line meet your request?")
            report = model.chat(messages)
            if report.get("tool_calls"):
                log("Stopped at the one-write limit. Ignored an additional request.")
            else:
                log("Model     " + str(report.get("content") or "No summary returned.")[:240])
            return verified
    raise Stop("Reached the action limit.")
