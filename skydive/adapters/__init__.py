import sys
from ..desktop import Stop


def native():
    try:
        if sys.platform == "darwin":
            from .mac import TextEdit
            return TextEdit()
        if sys.platform == "win32":
            from .windows import Notepad
            return Notepad()
    except (ImportError, OSError) as exc:
        raise Stop("Install dependencies with python -m pip install -r requirements.txt. "
                   f"Details: {exc}") from exc
    raise Stop("Live mode requires Windows or macOS. Use --practice.")
