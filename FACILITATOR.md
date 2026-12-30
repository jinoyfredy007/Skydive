# Facilitator checklist

## Before the room fills

For the shared exercise and smoke tests, press **Enter** at `Your prompt >` to keep the example. The setup check runs without a prompt.

- [ ] Follow the README on each teaching laptop. Run `python -m skydive --check`. Check Ollama, qwen3:4b and the desktop adapter separately.
- [ ] Place the terminal and editor side by side, enlarge both fonts and dismiss any first-run dialogs. Use only scratch documents. Keep the new editor focused after launch.
- [ ] Run `python -m skydive --reference`. Expect open_app, then type_text, one line in the editor, a matching After value, then a model reply. The students’ file stays untouched.
- [ ] Rehearse the fallback with `python -m skydive --practice --reference`. Tell the room this substitutes a scripted response and an in-memory field. Students use `python -m skydive --practice` to exercise their own code.

## Windows smoke test

1. Record the version from `winver` and the Notepad version. Use a non-elevated terminal. Check for a new SkydiveLab tab or window.
2. With the unmodified starter, run `python -m skydive`. Expect an empty Notepad document, an Edit or Document observation and a paused type_text call.
3. Run `python -m skydive --reference`. Check the active scratch tab contains exactly one copy of `Skydive Lab works!`. Compare the terminal with Notepad.
4. Repeat once and switch to a different window during inference. Confirm that the program stops without typing into that window. A hosted Windows Server test does not cover every Windows 11 Notepad version.

## macOS smoke test

1. Record `sw_vers -productVersion`. Check Accessibility for the app hosting Python. Unlock the desktop.
2. Run `python -m skydive` with the unmodified starter. Check the fresh TextEdit file stays empty and the terminal shows AXTextArea and Paused.
3. Run `python -m skydive --reference`. Compare the active scratch document with the tool argument and After value. Check punctuation and that the text appears just once.
4. Repeat once and switch away during inference. Verify the agent stops. If access fails, quit and reopen the approved host and repeat the setup check.

## After the first verified edit

Invite pairs to run `python -m skydive` again and type a challenge. For an instructor demo with the starter unchanged, use this command.

```sh
python -m skydive --reference --prompt "Write a six-word horror story about a printer."
```

Ask students to count the words and judge the story. The program can verify the editor contents, even if the story has seven words. Ask what a word-count check could catch and what still needs a human reader. If the model gives a plain reply, try a direct request like `Write "The printer knows my name."`. That form also works in practice mode.

## Optional Calculator rehearsal

1. Start with the editor exercise working. Choose Basic mode without conversion on macOS or Standard on Windows. Close any Calculator sessions after finishing your work. On Windows, record whether you use classic or Microsoft Store Calculator.
2. Run `python -m skydive --reference --prompt "Calculate 128 × 6 in Calculator and put the result in the editor."`. Keep each app in front while Qwen works. Let the agent switch windows.
3. Confirm Qwen requests Calculator, the calculation, the editor and the text. Check that the Calculator display, tool argument and editor all show `768`. Ask which step could catch an invented number. Change the numbers for a second round.
4. If a call is missing or a display is unsupported, use `python -m skydive --practice --reference` and enter the same prompt. This is a scripted simulation. A successful editor exercise is enough to finish the core lab.

## Teach the difference

Ask pairs to predict what a model could do with no desktop tools. Use the first paused call to separate a request from its effect. Give students time to edit only `skydive/student.py`. Invite one team to demonstrate a correct edit and another to explain a safe refusal. If the room is behind, omit the focus-switch experiment.

A clean stop is useful evidence. If you see no call, check the live model tag. If the editor remains empty despite a valid proposal, check the student function and focus. If After shows the right text but the final reply fails, inspect the model connection before starting over.

Project only the lab files. Close the temporary documents after class. Calculator is optional. No vision model is required.
