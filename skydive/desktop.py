"""A tiny contract shared by both desktop integrations and practice mode."""
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Protocol
import json
import tempfile
import time


class Stop(Exception):
    """An anticipated classroom problem. Stop without another action."""


@dataclass(frozen=True)
class Window:
    app: str
    document: str
    control: str
    text: str
    active: bool = True

    def describe(self):
        return json.dumps(asdict(self), ensure_ascii=False)


class Desktop(Protocol):
    def check(self) -> str: ...
    def open_app(self, app: str) -> None: ...
    def observe(self) -> Window: ...
    def type_text(self, text: str) -> None: ...


class ScratchEditor:
    """Bind a run to one fresh file. Leave it available for inspection."""
    path: Path | None = None

    def open_app(self, app):
        if app != "editor":
            raise Stop("Only the logical app 'editor' is available.")
        self.check()
        with tempfile.NamedTemporaryFile(prefix="SkydiveLab-", suffix=".txt",
                                         delete=False) as file:
            self.path = Path(file.name).resolve()
        self.launch()
        deadline = time.monotonic() + 12
        while True:
            try:
                if self.observe().text:
                    raise Stop("The new document already has text.")
                return
            except Stop as exc:
                if time.monotonic() >= deadline:
                    raise Stop(f"Cannot confirm the scratch window. {exc}") from exc
                time.sleep(0.2)

    def observe(self):
        state, _ = self.locate()
        return state

    def type_text(self, text):
        # Resolve the actual field again after inference. Never send global keys.
        state, field = self.locate()
        if not state.active or state.text or state.document != self.path.name:
            raise Stop("Target changed or is no longer empty. Nothing typed.")
        self.insert(field, text)
