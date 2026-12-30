# Skydive Lab · Teaching notes

By the end, ask one student to point to the model’s request, the two lines that acted on it and the evidence that the edit worked. Calculator and the drawing are extensions.

## Before class

- [ ] Send the [setup guide](README.md#set-up) early. Download `qwen3:4b` before arriving. Arrange pairs for slower machines.
- [ ] Run `python -m skydive --check` on the teaching laptop. Check the Ollama connection, model tag and desktop adapter separately. Enlarge the terminal and app text. Keep the terminal visible beside the app.
- [ ] Keep [student.py](skydive/student.py) unfinished in the teaching copy. Run `python -m skydive --reference` to use the completed function without editing it. Press **Enter** for the shared prompt.
- [ ] Rehearse `python -m skydive --practice --reference`. This simulates Qwen and the apps. Students use `python -m skydive --practice` so their own function runs.
- [ ] Check that the browser opens the drawing. Keep the practice version handy. Project only lab files.

### Windows smoke test

1. Record `winver` and the Notepad version. Close first-run dialogs. Use a regular Command Prompt and an unlocked desktop.
2. Run `python -m skydive` and press Enter. Check for a blank SkydiveLab tab, an Edit or Document observation and **Paused**.
3. Repeat with `--reference`. Check one copy of `Skydive Lab works!` in Notepad and in `After`.
4. On another run, switch to a different window after `Before`. Confirm the lab stops without writing there. Check Calculator in Standard mode separately. A Windows Server run cannot verify every Windows 11 app version.

### macOS smoke test

1. Record `sw_vers -productVersion`. Check Accessibility for the host app using the [Mac instructions](README.md#install-and-check).
2. Run `python -m skydive` and press Enter. Check for a blank TextEdit scratch file, AXTextArea and **Paused**.
3. Repeat with `--reference`. Check one copy of `Skydive Lab works!` in TextEdit and in `After`.
4. On another run, switch away after `Before`. Confirm the lab stops. Check Calculator in Basic mode with conversion off.

## In the room

**Ask for a prediction.** In `ollama run qwen3:4b`, try “Open the editor and write ‘Skydive Lab works!’” Did a document appear? Exit with `/bye`. Run the same request through the starter. Pause at the empty document. Which action worked and which is missing?

**Let students repair the gap.** In [student.py](skydive/student.py), ask what changes the app and what returns the evidence. Reveal the [solution](skydive/reference.py) only after they try.

```python
def type_text(desktop, text):
    desktop.type_text(text)
    return desktop.observe()
```

**Check three places.** Match the argument to the document and `After`. Then swap roles and try “Write a six-word horror story about a printer.” A seven-word story can pass the editor check. What else would a word counter tell us?

**Add a second app.** Finish any open calculations and close Calculator. Let the lab switch apps. Ask students to predict the next tool each time the terminal prints a result.

```sh
python -m skydive --reference --prompt "Calculate 128 × 6 in Calculator and put the result in the editor."
```

Expect `open_app`, `calculate`, `open_app`, `type_text`. Point to `768` in the Calculator display, the write argument and the editor. Ask what would happen if Qwen tried to type `769`. Python rejects the mismatch. If needed, add `--practice` to replay the same prompt with a scripted model and simulated windows.

**Let the room design a drawing.** Start with a known example, then take a vote on a new style, colour and petal count.

```sh
python -m skydive --draw --prompt "Draw a red flower with seven petals."
```

The separate [drawing tool](skydive/drawing.py) takes a style (flower, star or wave), ink (red, blue or black) and 3–16 petals. Qwen picks the arguments. Python generates the curves. Compare the call with the local browser page. If Qwen stalls, use `python -m skydive --draw --practice`. Explain that this call is scripted and the drawing is real.

## If the room gets stuck

- **No model or permission** — Move to practice mode or pair up. A live run can wait until after class.
- **Code error** — Check the saved file and indentation. Compare with `--reference`.
- **Lost focus or timeout** — Inspect the editor before retrying. The write may have happened before the final reply failed.
- **Short on time** — Keep the first edit. Show one extension as a demo. End by asking a pair for one surprise and the observation that explained it.

## If someone asks how it works

[Ollama’s chat API](https://docs.ollama.com/api/chat) receives the goal and available tool schemas. Qwen proposes a function and arguments in `message.tool_calls`. The [loop](skydive/agent.py) checks the request, calls the platform adapter and reads the app. Python appends the assistant’s call and a [tool message](https://docs.ollama.com/capabilities/tool-calling) with the observed result. Qwen uses that context to choose the next step. The final editor summary has no tools. The edit check reads the open field. Saving the file would need a separate check.
