"""Run with python -m skydive from the project root."""
import argparse
import sys
from . import adapters, agent, reference
from .desktop import Stop
from .ollama import Ollama, MODEL
from .practice import CannedModel, SimulatedDesktop
from .prompts import EXAMPLE, check_prompt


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


def read_prompt(example=EXAMPLE):
    print("Type your request, or press Enter to try this example.")
    print(example)
    try:
        return input("Your prompt > ").strip() or example
    except EOFError:
        raise Stop("No prompt received. Use --prompt for a scripted run.") from None


def main():
    parser = argparse.ArgumentParser(description="Skydive Lab")
    parser.add_argument("--check", action="store_true", help="Test setup without opening a document")
    parser.add_argument("--reference", action="store_true", help="Use the instructor solution")
    parser.add_argument("--practice", action="store_true", help="Use a scripted response. With --draw the artwork still opens.")
    parser.add_argument("--draw", action="store_true", help="Draw a rosette in a local browser tab")
    parser.add_argument("--prompt", help="One task. Omit to enter it in the terminal.")
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        raise Stop("Use Python 3.11 or newer.")
    if args.check:
        return check()
    if args.draw:
        from . import drawing
        prompt = args.prompt
        if prompt is None and not args.practice:
            prompt = read_prompt(drawing.EXAMPLE)
        return drawing.run(prompt, practice=args.practice)
    if args.practice and args.prompt is None:
        print('Practice can copy a quoted line. Try Write "Team Orbit"')
    prompt = check_prompt(args.prompt if args.prompt is not None else read_prompt())
    if args.practice:
        print("PRACTICE | simulated desktop and canned model response")
        desktop, model = SimulatedDesktop(), CannedModel()
    else:
        print("LIVE | Let the lab apps keep focus until the result appears.")
        desktop, model = adapters.native(), Ollama()
        if not model.installed():
            raise Stop("Run ollama pull qwen3:4b first.")
    if args.reference:
        exercise = reference.type_text
    else:
        from .student import type_text
        exercise = type_text
    ok = agent.run(desktop, model, exercise, prompt=prompt, log=lambda line: print(line, flush=True))
    return 0 if ok else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit("Stopped by user.")
    except Stop as exc:
        sys.exit(f"Stopped. {exc}")
    except Exception as exc:
        sys.exit(f"Stopped. {exc}\nCheck the document before retrying. "
                 "For the fallback, run python -m skydive --practice --reference")
