"""Deterministic classroom fallback. No desktop access or network."""
from dataclasses import replace
from .desktop import Stop, Window
from .prompts import literal


class SimulatedDesktop:
    def check(self):
        return "Simulated editor"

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


class CannedModel:
    def chat(self, messages, tools=None):
        if not tools:
            return {"role": "assistant", "content": "Received the editor observation."}
        prompt = messages[-1]["content"].split("\nRequest: ", 1)[-1]
        text = literal(prompt)
        if text is None:
            return {"role": "assistant", "content":
                    'Practice only copies quoted text. Try Write "Team Orbit" or run live to compose.'}
        return {"role": "assistant", "content": "", "tool_calls": [{
            "type": "function", "function": {
                "name": "type_text", "arguments": {"text": text}
            }
        }]}
