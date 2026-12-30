"""Use UI Automation to inspect the focused Notepad document and target its HWND."""
import ctypes
from ctypes import wintypes
import shutil
from subprocess import Popen
import psutil
from pywinauto import Desktop
from pywinauto.uia_defines import IUIA
import win32gui
from ..desktop import ScratchEditor, Stop, Window


def contents(field):
    try:
        return field.iface_value.CurrentValue
    except Exception:
        # Modern Notepad exposes a rich document via TextPattern. RichEdit can
        # include a final paragraph mark which is not part of the typed line.
        value = field.iface_text.DocumentRange.GetText(-1)
        return value.removesuffix("\r\n").removesuffix("\r")


class Notepad(ScratchEditor):
    def calculator(self):
        from .windows_calc import Calculator
        return Calculator()

    def check(self):
        self.exe = shutil.which("notepad.exe")
        if not self.exe or not win32gui.GetForegroundWindow():
            raise Stop("Open a normal desktop session with Notepad installed.")
        self.ui = Desktop(backend="uia")
        if not IUIA().iuia.GetRootElement():
            raise Stop("UI Automation is not available.")
        return "Notepad launcher and Windows UI Automation available"

    def launch(self):
        self.process = Popen([self.exe, str(self.path)])

    def locate(self):
        try:
            hwnd = win32gui.GetForegroundWindow()
            window = self.ui.window(handle=hwnd).wrapper_object()
            pid = window.element_info.process_id
            if psutil.Process(pid).name().lower() != "notepad.exe":
                raise Stop("Notepad is not active.")
            # A modern Notepad process can own several windows and tabs.
            # Bind to the random scratch stem in the active window, not its PID alone.
            if self.path.stem not in window.window_text():
                raise Stop("Switch to the new scratch tab and rerun.")
            fields = [f for f in window.descendants()
                      if f.element_info.control_type in ("Edit", "Document")
                      and f.element_info.element.CurrentHasKeyboardFocus
                      and f.is_enabled() and f.is_visible()]
            if len(fields) != 1:
                raise Stop("Focus the Notepad document body and close any search dialog.")
            field = fields[0]
            handle = field.handle
            if not handle or not win32gui.IsChild(hwnd, handle):
                raise Stop("Cannot identify the native Notepad text field.")
            klass = win32gui.GetClassName(handle).lower()
            if klass != "edit" and not klass.startswith("richedit"):
                raise Stop("Unsupported Notepad control.")
            if win32gui.GetWindowLong(handle, -16) & 0x0800:  # ES_READONLY
                raise Stop("Notepad is read-only.")
            value = contents(field)
            if not isinstance(value, str):
                raise Stop("Notepad did not report the document contents.")
            if (win32gui.GetForegroundWindow() != hwnd or
                    self.path.stem not in win32gui.GetWindowText(hwnd) or
                    not field.element_info.element.CurrentHasKeyboardFocus):
                raise Stop("Notepad focus changed.")
            return Window("Notepad", self.path.name, field.element_info.control_type, value), handle
        except Stop:
            raise
        except Exception as exc:
            raise Stop("UI Automation could not inspect the active Notepad field.") from exc

    def insert(self, field, text):
        # A directed message to the verified empty Edit/RichEdit only. No SendKeys.
        send = ctypes.windll.user32.SendMessageTimeoutW
        send.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPCWSTR,
                         wintypes.UINT, wintypes.UINT, ctypes.POINTER(ctypes.c_size_t)]
        send.restype = ctypes.c_ssize_t
        result = ctypes.c_size_t()
        if not send(field, 0x000C, 0, text, 2, 2000, ctypes.byref(result)) or not result.value:
            raise Stop("Notepad declined WM_SETTEXT or timed out. Check the field.")
