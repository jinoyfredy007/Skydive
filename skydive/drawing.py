"""An optional pen plotter. Qwen supplies three values, Python draws every line."""
import json
from math import cos, pi, sin, tau
from pathlib import Path
import tempfile
import webbrowser

from .desktop import Stop
from .ollama import Ollama
from .prompts import check_prompt

EXAMPLE = "Draw a red flower with seven petals."
INKS = {"red": "#CA3022", "blue": "#1845B8", "black": "#12223A"}
STYLES = ["flower", "star", "wave"]
SYSTEM = """You operate a pen plotter. Choose petals, ink and style from the user's request.
Call draw_rosette exactly once. Use a JSON integer for petals. Pick missing design details
yourself. If the request is unrelated to art, ask for a drawing prompt instead."""

DRAW = {"type": "function", "function": {
    "name": "draw_rosette",
    "description": "Draw one geometric design in a local browser tab.",
    "parameters": {
        "type": "object", "additionalProperties": False,
        "required": ["petals", "ink", "style"],
        "properties": {
            "petals": {"type": "integer", "minimum": 3, "maximum": 16},
            "ink": {"type": "string", "enum": list(INKS)},
            "style": {"type": "string", "enum": STYLES},
        }
    }
}}


def validate(calls):
    if not isinstance(calls, list) or len(calls) != 1 or not isinstance(calls[0], dict):
        raise Stop("Expected a single drawing call. Try python -m skydive --draw --practice")
    call = calls[0]
    fn = call.get("function")
    if (call.get("type", "function") != "function" or not isinstance(fn, dict)
            or fn.get("name") != "draw_rosette"):
        raise Stop("Unknown drawing tool.")
    args = fn.get("arguments")
    if not isinstance(args, dict) or set(args) != {"petals", "ink", "style"}:
        raise Stop("The drawing tool takes only petals, ink and style.")
    if type(args["petals"]) is not int or not 3 <= args["petals"] <= 16:
        raise Stop("Choose 3 to 16 petals.")
    if not isinstance(args["ink"], str) or args["ink"] not in INKS or args["style"] not in STYLES:
        raise Stop("Use red, blue or black and choose flower, star or wave.")
    return args


def contour(petals, style, layer):
    """Trace one unbroken line, varying the radius for each turn of the pen."""
    points = []
    for step in range(petals * 64):
        angle = tau * step / (petals * 64)
        phase = angle * petals
        if style == "star":
            peak = abs((phase / pi + layer * .4) % 2 - 1)
            radius = 90 + 180 * layer + (200 + 100 * layer) * peak ** 3
        elif style == "wave":
            crest = cos(phase + 1.6 * sin(phase) + layer * 1.8)
            radius = 90 + 245 * layer + 115 * crest
            angle += radius / petals / 140
        else:
            peak = (1 + cos(phase + layer * 1.3)) / 2
            radius = 50 + 130 * layer + (190 + 80 * layer) * peak ** .55
        points.append(f"{radius * sin(angle):.1f},{-radius * cos(angle):.1f}")
    return " ".join(points)


def artwork(petals, ink, style):
    size = 1180 if style == "star" else 930
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-size//2} {-size//2} {size} {size}"'
             f' fill="none" stroke="{INKS[ink]}" stroke-width="1.8" stroke-linejoin="round">'
             f'<title>{ink.title()} {style} with {petals} lobes</title>']
    for index in range(44):
        points = contour(petals, style, index / 43)
        lines.append(f'<polygon points="{points}" pathLength="1" style="--i:{index}"/>')
    return "\n".join(lines) + "\n</svg>"


def page(petals, ink, style):
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Skydive Lab · {style.title()} {petals:02d}</title>
<style>
body {{ margin:0; background:#F8F3E7; color:#12223A; font-family:Georgia,serif }}
main {{ display:grid; grid-template-rows:auto 1fr auto; height:100svh;
       box-sizing:border-box; padding:3vmin 4vmin }}
header,footer {{ display:flex; justify-content:space-between; align-items:center; gap:1rem }}
header {{ border-bottom:1px solid; padding-bottom:1.4vmin }}
footer {{ border-top:1px solid; padding-top:1.4vmin }}
strong {{ font-size:clamp(20px,3.5vmin,42px); letter-spacing:-.05em }}
small {{ font:500 clamp(11px,1.7vmin,19px) monospace; text-transform:uppercase; letter-spacing:.07em }}
em {{ font-size:clamp(20px,3.5vmin,42px); color:{INKS[ink]} }}
svg {{ width:min(90vw,75svh); place-self:center; display:block }}
@media screen and (prefers-reduced-motion:no-preference) {{
  polygon {{ stroke-dasharray:1; animation:plot 1.9s ease-in-out calc(var(--i) * 28ms) both }}
  @keyframes plot {{ from {{ stroke-dashoffset:1 }} to {{ stroke-dashoffset:0 }} }}
}}
</style>
<main>
<header><strong>Skydive Lab</strong><small>Pen plotter</small></header>
{artwork(petals, ink, style)}
<footer><em>{style.title()} {petals:02d}</em><small>{ink} ink · {petals} folds</small></footer>
</main>
</html>"""


def draw_rosette(petals, ink, style):
    """Write a fresh self-contained file. Only our generated path reaches the browser."""
    html = page(petals, ink, style)
    with tempfile.NamedTemporaryFile(prefix="SkydiveLab-", suffix=".html", mode="w",
                                     encoding="utf-8", delete=False) as file:
        file.write(html)
        path = Path(file.name).resolve()
    if path.read_text(encoding="utf-8") != html:
        raise Stop("Could not verify the drawing file.")
    print("Verified drawing  " + str(path), flush=True)
    opened = webbrowser.open_new_tab(path.as_uri())
    if not opened:
        print("Open the file above in your browser.")
    return {"file_verified": True, "browser_launch_accepted": bool(opened)}


def run(prompt, practice=False):
    if practice:
        print("PRACTICE | Scripted red flower call. The local drawing opens in your browser.")
        calls = [{"function": {"name": "draw_rosette",
                  "arguments": {"petals": 7, "ink": "red", "style": "flower"}}}]
    else:
        print("LIVE | Qwen chooses the design. Python draws it in a local browser tab.", flush=True)
        model = Ollama()
        messages = [{"role": "system", "content": SYSTEM},
                    {"role": "user", "content": check_prompt(prompt)}]
        try:
            reply = model.chat(messages, [DRAW])
        except Stop as exc:
            raise Stop(f"{exc} Try python -m skydive --draw --practice") from exc
        calls = reply.get("tool_calls")
        if not calls:
            print("No drawing. " + str(reply.get("content") or "Try a more specific design.")[:240])
            return 1
    args = validate(calls)
    print("Tool call " + json.dumps(calls, ensure_ascii=False), flush=True)
    result = draw_rosette(**args)
    if not practice:
        messages.extend([reply, {"role": "tool", "tool_name": "draw_rosette",
                                 "content": json.dumps(result)}])
        try:
            model.chat(messages)  # No further tools. The browser is already showing the drawing.
        except Stop as exc:
            print(f"The drawing is ready. Qwen could not acknowledge it. {exc}")
    return 0
