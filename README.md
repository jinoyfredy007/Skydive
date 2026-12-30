# Skydive Lab

Build a computer-use AI agent with Ollama.

On your first run, Qwen asks to type a sentence. The page stays blank. **Two lines of Python will change that.**

[Set up](#set-up) · [Make the first edit](#1-make-the-first-edit) · [Connect two apps](#2-connect-two-apps) · [Draw a flower](#3-draw-a-flower) · [Get unstuck](#get-unstuck)

## Set up

Install [Python 3.11+](https://www.python.org/downloads/) and [Ollama](https://ollama.com/download). Start Ollama. Keep a code editor such as VS Code handy. We recommend 16 GB RAM. With 8 GB, pair up if needed. No API key or AI experience required.

### Get the code

Open **Command Prompt** on Windows or **Terminal** on Mac.

```sh
git clone https://github.com/vaishakh3/skydive-lab.git
cd skydive-lab
```

No Git? [Download the ZIP](https://github.com/vaishakh3/skydive-lab/archive/refs/heads/main.zip), extract it and open a terminal in the folder containing `requirements.txt`.

### Create a Python environment

Run **one** block. In a new terminal, return to this folder and repeat just the second line.

**Windows · Command Prompt**

```bat
py -3 -m venv .venv
.venv\Scripts\activate.bat
```

**Mac · Terminal**

```sh
python3 -m venv .venv
source .venv/bin/activate
```

### Install and check

Both systems use the same commands from here. Download the model before class for offline use.

```sh
python -m pip install -r requirements.txt
ollama pull qwen3:4b
python -m skydive --check
```

Look for **Ollama reachable**, **qwen3:4b installed** and a ready **Desktop**. The check covers the editor. Calculator checks happen when you use it.

- **Mac** — In Apple menu → System Settings → Privacy & Security → Accessibility, enable the app where you run Python. Choose **Terminal** for Terminal, **Visual Studio Code** for its integrated terminal or **iTerm** for iTerm2. Use **+** if needed. Quit and reopen that app, reactivate the environment and rerun the check. Only grant access to a trusted app. You can [revoke it later](https://support.apple.com/guide/mac-help/allow-accessibility-apps-to-access-your-mac-mh43185/mac).
- **Windows** — Use a regular, unlocked desktop. Run Command Prompt and Notepad as the same user without administrator privileges. Dismiss Notepad update or recovery dialogs.

> **Stuck on setup?** With Python alone, use `python -m skydive --practice` for the editor and Calculator exercises. This simulates Qwen and the apps. Your Python function still runs.

## 1. Make the first edit

One partner predicts the text the model will send. The other runs the command and presses **Enter** at `Your prompt >` to accept the example.

```sh
python -m skydive
```

> Open the editor and write ‘Skydive Lab works!’

**Let the lab keep focus.** Watch for `open_app`, a blank Notepad (Windows) or TextEdit (Mac) document, then `type_text` and **Paused**. Did the argument match your prediction?

Open [skydive/student.py](skydive/student.py) in your code editor. In `type_text`, replace `return None` with two indented lines.

1. Ask `desktop` to type the supplied `text`.
2. Return the new observation from `desktop`.

The hint gives both method names. Save the file, rerun `python -m skydive` and press **Enter**.

**Check your work.** The `type_text` argument, the new document and `After` should each show `Skydive Lab works!` once. In practice mode, compare the argument with `After`.

### Your turn

Swap roles. Run the command again and type your own prompt at `Your prompt >`.

| Try this | What would count as success? |
| --- | --- |
| `Write "The printer knows my name."` | Check every character. This also works in practice mode. |
| `Write a six-word horror story about a printer.` | Count the words. Would you unplug the printer? |
| `Open the notes.` | Which notes? Did Qwen ask, guess or stop? The lab cannot open existing notes. |

A **Verified edit** means the field matches the tool call. You decide whether Qwen understood the task. Ask for one line of up to 120 characters. Close the temporary lab documents when you finish.

## 2. Connect two apps

Finish any work in Calculator. Choose **Basic** with conversion off on Mac or **Standard** on Windows, then close Calculator. Run `python -m skydive` and enter this prompt.

> Calculate 128 × 6 in Calculator and put the result in the editor.

Let the agent switch windows. The lab clears the new Calculator display and presses its buttons. Calculations may appear in local history.

| Expected tool call, shortened | What to look for |
| --- | --- |
| `open_app(app="calculator")` | A new Calculator window |
| `calculate(expression="128*6")` | The display reads `768` |
| `open_app(app="editor")` | A fresh blank document |
| `type_text(text="768")` | Your two lines run again |

**Check your work.** Compare Calculator, the `text` argument and `After`. All three should show `768`.

Try `17 + 25`. Use one operation on two whole numbers from 0 to 9999. Choose `+`, `-`, `*`, `/`, `×` or `÷`. Division must give a whole number.

## 3. Draw a flower

Run this command. Press **Enter** for the example or type your own drawing prompt.

```sh
python -m skydive --draw
```

> Draw a red flower with seven petals.

Look for `draw_rosette` in the terminal. Qwen picks the settings. Python draws the curves and opens a local page in your browser. **Count the petals.** Does the drawing match the call?

Try a flower, star or wave. Pick red, blue or black and a count from 3 to 16.

```sh
python -m skydive --draw --prompt "Draw a blue star with eleven points."
```

**Drawing fallback.** Run `python -m skydive --draw --practice`. A scripted call opens the real drawing in your browser. If no tab appears, open the file listed beside `Verified drawing`. The drawing tool works even if your student function is unfinished.

## Get unstuck

| Symptom | Try this |
| --- | --- |
| `No module named skydive` | Open the folder containing this README in your terminal. Reactivate the environment. |
| Ollama unreachable or model missing | Open Ollama, run `ollama list` and check for `qwen3:4b`. Repeat the pull command if missing. |
| Still seeing `Paused` | Save `skydive/student.py` and check indentation. Run `python -m skydive --reference` to compare with the [completed function](skydive/reference.py). |
| Wrong window, no call or timeout | Inspect the document before retrying. A summary can fail after an edit. Start a fresh run and let the lab keep focus. |
| Live setup blocked | Run `python -m skydive --practice --reference` for the completed simulation. Press Enter or use the two-app prompt. |

<details>
<summary>Follow one call through the code</summary>

[Ollama](skydive/ollama.py) runs Qwen locally. The [agent loop](skydive/agent.py) sends the goal and available [tools](skydive/tools.py). Python checks each proposed call. The [desktop adapters](skydive/adapters/) read app controls as text through Windows UI Automation or macOS Accessibility. Qwen receives the observation after each action. It gets no screenshot, shell or clipboard access.

The desktop loop allows up to five action turns, one opening per app and one editor write. Python [checks the arithmetic](skydive/calculator.py) independently before allowing the displayed result into the editor. Run `python -m unittest -v` to test the shared logic without Ollama or a desktop.

</details>

[Facilitator checklist](FACILITATOR.md) · [Ollama tool calling](https://docs.ollama.com/capabilities/tool-calling) · [Chat API](https://docs.ollama.com/api/chat) · [Qwen3 4B](https://ollama.com/library/qwen3:4b) · [Windows UI Automation](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/using-ui-automation-for-automated-testing) · [Apple Accessibility](https://developer.apple.com/documentation/applicationservices/axuielement)
