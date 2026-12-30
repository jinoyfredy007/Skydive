"""Scripted classroom fallback. No desktop access or network."""
from dataclasses import replace
import json
import re
from .calculator import check_answer, requested_expression
from .desktop import Stop, Window
from .prompts import literal


class SimulatedCalculator:
    def launch(self):
        self.state = Window("Calculator", "practice", "display", "0")

    def observe(self):
        return self.state

    def calculate(self, value):
        self.state = replace(self.state, text=check_answer(value))
        return self.state


class SimulatedDesktop:
    def check(self):
        return "Simulated editor and Calculator"

    def calculator(self):
        return SimulatedCalculator()

    def open_app(self, app):
        if app != "editor":
            raise Stop("Unknown practice app.")
        self.state = Window("Practice editor", "scratch.txt", "editable text", "")

    def observe(self):
        return self.state

    def type_text(self, text):
        if not self.state.active or self.state.text:
            raise Stop("Practice field is not empty and active.")
        self.state = replace(self.state, text=text)


def call(name, **args):
    return {"role": "assistant", "content": "", "tool_calls": [{
        "type": "function", "function": {"name": name, "arguments": args}
    }]}


class CannedModel:
    def chat(self, messages, tools=None):
        if not tools:
            return {"role": "assistant", "content": "Received the editor observation."}
        prompt = messages[1]["content"].split("\n")[0]
        text = literal(prompt)
        keys = requested_expression(prompt) if text is None else None
        results = [json.loads(m["content"]) for m in messages if m["role"] == "tool"]
        if keys:
            if not results:
                return call("open_app", app="calculator")
            if len(results) == 1:
                return call("calculate", expression=keys)
            text = results[1]["result"]
            if not re.search(r"\b(editor|notepad|textedit|write|type|paste|copy|put)\b", prompt, re.I):
                return {"role": "assistant", "content": text}
        if text is None:
            return {"role": "assistant", "content":
                    'Practice needs quoted text or arithmetic. Try Write "Team Orbit" or run live.'}
        if not results or "result" in results[-1]:
            return call("open_app", app="editor")
        return call("type_text", text=text)
