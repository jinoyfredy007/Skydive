# Skydive Lab

Build a computer-use AI agent with Ollama.

> Open the editor and write ‘Skydive Lab works!’

Can a model say it finished while your editor is still empty? Watch a tool request arrive, complete one Python function, then check the actual document.

Qwen can choose Calculator or the editor. For writing tasks the starter opens a fresh local text file in **Notepad on Windows** or **TextEdit on macOS**. It reads the focused editor through accessibility APIs. Qwen sees a short text description of that field and requests a tool. Python checks each request and allows one editor write. No screen capture, vision model or API key is needed.

## Setup

Use Python 3.11 or later (3.12 recommended), [Ollama](https://ollama.com/download), Git and an editor such as VS Code. Start Ollama. We recommend 16 GB RAM. Pair up on slower laptops. Download the packages and model before class. Once installed, the lab runs locally.

Clone the repo or download and unzip the [source ZIP](https://github.com/vaishakh3/skydive-lab/archive/refs/heads/main.zip). Open your terminal in the folder containing this README.

```sh
git clone https://github.com/vaishakh3/skydive-lab.git
cd skydive-lab
```

Create and activate a virtual environment. Choose one block.

**Windows (Command Prompt)**

```bat
py -3 -m venv .venv
.venv\Scripts\activate.bat
```

**macOS (Terminal)**

```sh
python3 -m venv .venv
source .venv/bin/activate
```

**Both platforms** use the same commands from here on. If you open a new terminal, repeat only the activation line for your platform.

```sh
python -m pip install -r requirements.txt
ollama pull qwen3:4b
python -m skydive --check
```

Look for **reachable**, **installed** and a ready desktop adapter. The check does not type or launch an editor. The live run also checks the focused document. If Ollama is unreachable, launch its app or run `ollama serve` in a separate terminal. Check `ollama list` for the exact model tag.

**On a Mac**, open Apple menu > System Settings > Privacy & Security > Accessibility. Enable the app hosting the command. For the Terminal app, enable Terminal. For the integrated terminal in VS Code, enable Visual Studio Code. For iTerm2, enable iTerm. Use the plus button if needed. Quit the entire host app and reopen it, reactivate the environment, then rerun the check. Only grant access to a host you trust. You can revoke access after the workshop. [Apple’s instructions](https://support.apple.com/guide/mac-help/allow-accessibility-apps-to-access-your-mac-mh43185/mac)

**On Windows**, use a normal, unlocked desktop with Notepad installed. Run the terminal and Notepad as the same user without elevation. Close any Notepad update or recovery dialogs first.

## The exercise

Run the starter. At `Your prompt >`, press **Enter** to use the example at the top of this page.

```sh
python -m skydive
```

Watch for `open_app` with `editor`. Keep the new scratch document in front while Qwen responds. Watch for a second call, `type_text`, and **Paused**. The first document should still be blank. The starter stops here intentionally.

In [skydive/student.py](skydive/student.py), replace `return None` with two lines. Have the supplied desktop object enter the model’s text, then return the new observation. The hint is inside the function. Save, run the **same command** again and press **Enter**. Each run opens a new scratch document.

**Pass check.** Compare the terminal’s `type_text` argument, the new document and the `After` observation. All three must show exactly `Skydive Lab works!` once, without quotes. The terminal prints `Verified edit` only after reading the document. A model saying “done” is insufficient.

The action changes the open document. You do not need to save it. The scratch file lives in your OS temporary folder. Close only the lab documents when finished. The program never requests a password, deletes a file, or submits a message.

## Give Qwen your own task

Run `python -m skydive` again. This time, **type your own prompt** and press Enter. Swap roles with a partner. One of you invents a challenge and the other decides how to judge the answer.

| Try typing this at the prompt | What to check |
| --- | --- |
| `Write "Meet at the library at noon."` | Did the punctuation survive? |
| `Write a six-word horror story about a printer.` | Count the words. Did the ending surprise you? |
| `Translate "Good morning" into Spanish.` | Did the tool get the translation or the instruction? |
| `Open the notes.` | What information is missing? Did Qwen ask or guess? |

Each writing task opens a fresh scratch document and allows one `type_text` call. Prompts can be up to 500 characters. Ask for one printable line of up to 120 characters. The agent cannot browse, send messages or edit existing files. Keep the scratch editor in front until the run finishes.

For an exact copy, use `Write "your line"`. Python checks that form against the proposed text before writing. For open-ended prompts Qwen chooses the wording. **Verified edit** means the editor matches the tool call. You still judge whether Qwen answered your request. Compare the prompt, call and document even if the model claims success.

You can also supply the prompt in the command itself.

```sh
python -m skydive --prompt "Write a six-word horror story about a printer."
```

## Stretch challenge — two apps, one prompt

Once your function works, run `python -m skydive` and enter this task.

> Calculate 128 × 6 in Calculator and put the result in the editor.

Use **Basic** mode on macOS with conversion off, or **Standard** mode on Windows. Finish any work in Calculator before starting. The lab opens a separate Calculator instance or window, clears its display and presses its buttons. Calculations can appear in your local history. Let the lab switch apps. Avoid clicking the terminal while Qwen is choosing a tool.

**What would you do first?** Predict the next action before each model response. Here is an example trace, shortened for readability.

| Qwen requests | What Python can check |
| --- | --- |
| `open_app(app="calculator")` | A new Calculator window has a readable display. |
| `calculate(expression="128*6")` | The app displays `768`. An independent arithmetic check agrees. |
| `open_app(app="editor")` | The new TextEdit or Notepad field is empty and active. |
| `type_text(text="768")` | Your function runs. The editor reads back `768`. |

**Pass check.** Match the Calculator display, the text argument and the editor's `After` value. A reply containing the right answer alone does not pass. Change the question to `Calculate 17 + 25 in Calculator and put the result in the editor.` Can you explain where the next text argument came from?

For the stretch task, use one operation on two whole numbers from 0 to 9999. Use `+`, `-`, `*` or `/`. You can also type `×` and `÷`. Division must give a whole number. Ask for the result alone. Each app can open once, with at most five action turns and one editor write. No existing document, clipboard or shell is available to Qwen.

Run the completed solution without changing the exercise file.

```sh
python -m skydive --reference --prompt "Calculate 128 × 6 in Calculator and put the result in the editor."
```

## If your machine is blocked

```sh
python -m skydive --practice
```

**Practice mode simulates both the desktop and the model.** It uses the same student function, argument checks and verification. Nothing opens or changes on your desktop. Python alone is enough. Compare the printed Before and After values. If unfinished, the exercise still pauses. Press Enter for the shared example or enter a direct copy request like `Write "Team Orbit"`. The same two-app arithmetic prompt works as a scripted simulation. Creative prompts and model-selected actions require live Ollama.

If Calculator cannot open a new window, check its mode, finish any existing work and close Calculator before retrying. The setup check covers the core editor lab. The stretch task checks Calculator when it opens. If either app loses focus, the call is malformed or the document is no longer empty, inspect the document and start a fresh run. If the model asks a question, returns no tool call or times out, no further write is attempted. A failed final summary can occur after an edit, so check the document first.

## Instructor commands

| Purpose | Command |
| --- | --- |
| Check setup | `python -m skydive --check` |
| Run the live solution without editing student.py | `python -m skydive --reference` |
| Run the simulated solution | `python -m skydive --practice --reference` |
| Run tests without Ollama or a display | `python -m unittest -v` |

See the [facilitator checklist](FACILITATOR.md) for platform smoke tests and the [completed function](skydive/reference.py) for the solution.

## How the pieces fit

- [agent.py](skydive/agent.py) sends your goal to [Ollama](skydive/ollama.py). Qwen chooses the first app. Each turn offers the tools that can run in the current state. The model can call one, ask a question or stop. It can make mistakes.
- [tools.py](skydive/tools.py) defines the native tool schema and rejects extra calls, unknown tools and incorrect arguments. [prompts.py](skydive/prompts.py) recognizes direct copy requests and limits input and output length.
- [desktop.py](skydive/desktop.py) and the [adapters](skydive/adapters/) map `editor` to a platform app. Windows uses UI Automation and a directed edit-control message. macOS uses Accessibility. Neither sends global keystrokes.
- After each action the agent appends the assistant’s call and a tool message carrying the observation. After an edit it asks for a summary with no tools available. The one-write limit prevents duplicate text. Live runs send the prompt, tool results and lab window observations to local Ollama. Practice runs stay in memory.
- [calculator.py](skydive/calculator.py) validates the expression and checks the display against independent arithmetic. The native adapters use Accessibility presses on macOS and UI Automation Invoke on Windows. Only the observed result may pass to the editor. Other apps need their own tested adapters and tools.

[Ollama tool calling](https://docs.ollama.com/capabilities/tool-calling) · [Chat API](https://docs.ollama.com/api/chat) · [Qwen3 4B](https://ollama.com/library/qwen3:4b) · [Windows UI Automation](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/using-ui-automation-for-automated-testing) · [Apple Accessibility](https://developer.apple.com/documentation/applicationservices/axuielement)
