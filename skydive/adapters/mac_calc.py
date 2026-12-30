"""Basic mode in macOS Calculator. Use a new process and AXPress only."""
from subprocess import Popen
import time
import ApplicationServices as AX
from AppKit import NSWorkspace
from Foundation import NSRunLoop, NSDate

from .mac import read
from ..calculator import Keypad, display_number
from ..desktop import Stop, Window

BUNDLE = "com.apple.calculator"
IDS = dict(zip("0123456789", "Zero One Two Three Four Five Six Seven Eight Nine".split()))
IDS.update({"C": "AllClear", "+": "Add", "-": "Subtract", "*": "Multiply",
            "/": "Divide", "=": "Equals"})


def elements(root):
    yield root
    children = AX.AXUIElementCopyAttributeValue(root, "AXChildren", None)[1]
    for child in children or []:
        yield from elements(child)


class Calculator(Keypad):
    def launch(self):
        self.workspace = NSWorkspace.sharedWorkspace()
        prior = {p.processIdentifier() for p in self.workspace.runningApplications()
                 if p.bundleIdentifier() == BUNDLE}
        self.launcher = Popen(["/usr/bin/open", "-n", "-b", BUNDLE])
        for _ in range(80):
            NSRunLoop.currentRunLoop().runUntilDate_(NSDate.dateWithTimeIntervalSinceNow_(0.1))
            front = self.workspace.frontmostApplication()
            if front and front.bundleIdentifier() == BUNDLE and front.processIdentifier() not in prior:
                self.pid = front.processIdentifier()
                self.app = AX.AXUIElementCreateApplication(self.pid)
                try:
                    self.window = read(self.app, "AXFocusedWindow")
                    fields = {}
                    for el in elements(self.window):
                        ident = AX.AXUIElementCopyAttributeValue(el, "AXIdentifier", None)[1]
                        if ident:
                            fields[str(ident)] = el
                    if "StandardInputView" in fields and set(IDS.values()) <= fields.keys():
                        self.fields = fields
                        return
                except Stop:
                    continue
        raise Stop("Cannot identify a fresh Calculator keypad. Choose Basic mode without conversion.")

    def active(self):
        if not read(self.app, "AXFrontmost") or read(self.app, "AXFocusedWindow") != self.window:
            raise Stop("Calculator lost focus. Nothing copied.")

    def observe(self):
        self.active()
        field = self.fields["StandardInputView"]
        values = [str(read(el, "AXValue")) for el in elements(field)
                  if read(el, "AXRole") == "AXStaticText"]
        if len(values) != 1:
            raise Stop("Cannot identify the Calculator display.")
        return Window("Calculator", str(self.pid), "StandardInputView", display_number(values[0]))

    def press(self, key):
        self.active()
        button = self.fields[IDS[key]]
        if read(button, "AXWindow") != self.window or AX.AXUIElementPerformAction(button, "AXPress"):
            raise Stop(f"Calculator declined the {key} button.")
