"""TextEdit via Accessibility. No keystrokes, clipboard or screen access."""
from pathlib import Path
from subprocess import run
from urllib.parse import unquote, urlparse
from AppKit import NSWorkspace
from Foundation import NSRunLoop, NSDate
import ApplicationServices as AX
from ..desktop import ScratchEditor, Stop, Window

BUNDLE = "com.apple.TextEdit"


def read(element, key):
    error, value = AX.AXUIElementCopyAttributeValue(element, key, None)
    if error or value is None:
        raise Stop(f"Could not read {key} (AX error {error}). Keep TextEdit active.")
    return value


class TextEdit(ScratchEditor):
    def calculator(self):
        from .mac_calc import Calculator
        return Calculator()

    def check(self):
        self.workspace = NSWorkspace.sharedWorkspace()
        if not self.workspace.URLForApplicationWithBundleIdentifier_(BUNDLE):
            raise Stop("TextEdit is missing.")
        if not AX.AXIsProcessTrusted():
            raise Stop("Allow the terminal host under System Settings > Privacy & Security "
                       "> Accessibility, then quit and reopen the host.")
        return "TextEdit installed and macOS Accessibility allowed"

    def launch(self):
        run(["/usr/bin/open", "-b", BUNDLE, str(self.path)], check=True)

    def locate(self):
        # NSWorkspace updates its frontmost-app cache via the Cocoa event loop.
        NSRunLoop.currentRunLoop().runUntilDate_(NSDate.dateWithTimeIntervalSinceNow_(0.04))
        front = self.workspace.frontmostApplication()
        if not front or front.bundleIdentifier() != BUNDLE:
            raise Stop("TextEdit is not the frontmost app.")
        app = AX.AXUIElementCreateApplication(front.processIdentifier())
        if not read(app, "AXFrontmost"):
            raise Stop("TextEdit lost focus.")
        window = read(app, "AXFocusedWindow")
        url = urlparse(str(read(window, "AXDocument")))
        if url.scheme != "file" or Path(unquote(url.path)).resolve() != self.path:
            raise Stop("The active TextEdit document is not this run’s scratch file.")
        field = read(app, "AXFocusedUIElement")
        if read(field, "AXRole") != "AXTextArea" or read(field, "AXWindow") != window:
            raise Stop("The document body must have keyboard focus.")
        error, writable = AX.AXUIElementIsAttributeSettable(field, "AXValue", None)
        if error or not writable:
            raise Stop("The document is not editable.")
        return Window("TextEdit", self.path.name, "AXTextArea", str(read(field, "AXValue"))), field

    def insert(self, field, text):
        if AX.AXUIElementSetAttributeValue(field, "AXValue", text):
            raise Stop("TextEdit declined the edit. Inspect the document before retrying.")
