# Facilitator checklist

## Before the room fills

- [ ] Follow the README on each teaching laptop. Run `python -m skydive --check`. Check Ollama, qwen3:4b and the desktop adapter separately.
- [ ] Place the terminal and editor side by side, enlarge both fonts and dismiss any first-run dialogs. Use only scratch documents. Keep the new editor focused after launch.
- [ ] Run `python -m skydive --reference`. Expect a real tool call, one line in the editor, a matching After value, then a model reply. The students’ file stays untouched.
- [ ] Rehearse the fallback with `python -m skydive --practice --reference`. Tell the room this substitutes a scripted response and an in-memory field. Students use `python -m skydive --practice` to exercise their own code.

## Windows smoke test

1. Record the version from `winver` and the Notepad version. Use a non-elevated terminal. Check for a new SkydiveLab tab or window.
2. With the unmodified starter, run `python -m skydive`. Expect an empty Notepad document, an Edit or Document observation and a paused tool call.
3. Run `python -m skydive --reference`. Check the active scratch tab contains exactly one copy of `Skydive Lab works!`. Compare the terminal with Notepad.
4. Repeat once and switch to a different window during inference. Confirm that the program stops without typing into that window. A hosted Windows Server test does not cover every Windows 11 Notepad version.

## macOS smoke test

1. Record `sw_vers -productVersion`. Check Accessibility for the app hosting Python. Unlock the desktop.
2. Run `python -m skydive` with the unmodified starter. Check the fresh TextEdit file stays empty and the terminal shows AXTextArea and Paused.
3. Run `python -m skydive --reference`. Compare the active scratch document with the tool argument and After value. Check punctuation and that the text appears just once.
4. Repeat once and switch away during inference. Verify the agent stops. If access fails, quit and reopen the approved host and repeat the setup check.

## Teach the difference

Ask pairs to predict what a model could do with no desktop tools. Use the first paused call to separate a request from its effect. Give students time to edit only `skydive/student.py`. Invite one team to demonstrate a correct edit and another to explain a safe refusal. If the room is behind, omit the focus-switch experiment.

A clean stop is useful evidence. If you see no call, check the live model tag. If the editor remains empty despite a valid proposal, check the student function and focus. If After shows the right text but the final reply fails, inspect the model connection before starting over.

Project only the lab files. Close the temporary documents after class. No second app or vision model is required.
