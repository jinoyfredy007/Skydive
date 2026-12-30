"""Windows Calculator via UI Automation Invoke on a fresh foreground window."""
import os
from pathlib import Path
import re
from subprocess import Popen
import time
import psutil
from pywinauto import Desktop
import win32gui
from ..calculator import Keypad, display_number
from ..desktop import Stop, Window

IDS = {str(i): f"num{i}Button" for i in range(10)}
IDS.update({"C": "clearButton", "+": "plusButton", "-": "minusButton",
            "*": "multiplyButton", "/": "divideButton", "=": "equalButton"})
LEGACY = {str(i): str(130 + i) for i in range(10)}
LEGACY.update({"C": "81", "+": "93", "-": "94", "*": "92", "/": "91", "=": "121"})
PROCESSES = {"calculatorapp.exe", "calculator.exe", "calc.exe", "win32calc.exe"}


def belongs_to_calculator(control):
    return psutil.Process(control.element_info.process_id).name().lower() in PROCESSES


class Calculator(Keypad):
    def launch(self):
        ui = Desktop(backend="uia")
        prior = set()
        win32gui.EnumWindows(lambda hwnd, _: prior.add(hwnd), None)
        self.launcher = Popen([str(Path(os.environ["SystemRoot"]) / "System32" / "calc.exe")])
        for _ in range(60):
            time.sleep(0.2)
            hwnd = win32gui.GetForegroundWindow()
            if not hwnd or hwnd in prior:
                continue
            window = ui.window(handle=hwnd).wrapper_object()
            # ApplicationFrameHost may own the frame. Check the actual controls too.
            if not belongs_to_calculator(window) and psutil.Process(
                    window.element_info.process_id).name().lower() != "applicationframehost.exe":
                continue
            fields = {el.element_info.automation_id: el for el in window.descendants()
                      if el.is_visible() and el.element_info.automation_id}
            legacy = window.class_name() == "CalcFrame"
            ids, display = (LEGACY, "158") if legacy else (IDS, "CalculatorResults")
            if display in fields and set(ids.values()) <= fields.keys():
                self.hwnd = hwnd
                self.buttons = {key: fields[ident] for key, ident in ids.items()}
                self.display = fields[display]
                if not all(belongs_to_calculator(el) for el in [self.display, *self.buttons.values()]):
                    raise Stop("Unexpected Calculator control owner.")
                return
        raise Stop("Open Microsoft Calculator in Standard mode, then close it and try again.")

    def active(self):
        if win32gui.GetForegroundWindow() != self.hwnd:
            raise Stop("Calculator lost focus. Nothing copied.")

    def observe(self):
        self.active()
        label = self.display.element_info.element.CurrentName
        number = re.sub(r"^[^0-9+−-]*", "", label)
        return Window("Calculator", str(self.hwnd), self.display.element_info.automation_id, display_number(number))

    def press(self, key):
        self.active()
        button = self.buttons[key]
        if not button.is_enabled() or not button.is_visible():
            raise Stop("Calculator button unavailable.")
        button.iface_invoke.Invoke()
