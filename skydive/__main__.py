"""Run with python -m skydive from the project root."""
import argparse
import sys
from . import adapters, agent, reference
from .desktop import Stop
from .ollama import Ollama, MODEL
from .practice import CannedModel, SimulatedDesktop


def check():
    try:
        installed = Ollama().installed()
        print("Ollama      reachable")
        print(f"{MODEL}    " + ("installed" if installed else "missing, run ollama pull qwen3:4b"))
    except Stop as exc:
        installed = False
        print(f"Ollama      {exc}\n{MODEL}    unknown")
    try:
        print("Desktop     " + adapters.native().check())
    except Exception as exc:
        print(f"Desktop     unavailable. {exc}")
        return 1
    return 0 if installed else 1


def main():
    parser = argparse.ArgumentParser(description="Skydive Lab")
    parser.add_argument("--check", action="store_true", help="Test setup without opening a document")
    parser.add_argument("--reference", action="store_true", help="Use the instructor solution")
    parser.add_argument("--practice", action="store_true", help="Use simulated desktop and model")
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        raise Stop("Use Python 3.11 or newer.")
    if args.check:
        return check()
    if args.practice:
        print("PRACTICE | simulated desktop and canned model response")
        desktop, model = SimulatedDesktop(), CannedModel()
    else:
        print("LIVE | Keep the new scratch document active until the result appears.")
        desktop, model = adapters.native(), Ollama()
        if not model.installed():
            raise Stop("Run ollama pull qwen3:4b first.")
    if args.reference:
        exercise = reference.type_text
    else:
        from .student import type_text
        exercise = type_text
    ok = agent.run(desktop, model, exercise, log=lambda line: print(line, flush=True))
    return 0 if ok else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit("Stopped by user.")
    except Exception as exc:
        sys.exit(f"Stopped. {exc}\nCheck the document before retrying. "
                 "For the fallback, run python -m skydive --practice --reference")
