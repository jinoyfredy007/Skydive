import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import Mock, patch

from skydive import __main__, agent, reference
from skydive.desktop import Stop
from skydive.practice import CannedModel, SimulatedDesktop, call
from tests.test_lab import action


class PromptTests(unittest.TestCase):
    def setUp(self):
        self.desktop = SimulatedDesktop()
        self.desktop.type_text = Mock(wraps=self.desktop.type_text)
        self.log = []

    def run_task(self, prompt, model):
        return agent.run(self.desktop, model, reference.type_text, self.log.append, prompt=prompt)

    def test_creative_task_and_verified_output(self):
        prompt = 'Translate "good morning" to Spanish.'
        model = Mock()
        model.chat.side_effect = [call("open_app", app="editor"),
            {"tool_calls": [action({"text": "Buenos días"})]}, {"content": "Done."}
        ]
        self.assertTrue(self.run_task(prompt, model))
        self.assertIn(prompt, model.chat.call_args_list[0].args[0][1]["content"])
        self.desktop.type_text.assert_called_once_with("Buenos días")
        self.assertEqual(self.desktop.observe().text, "Buenos días")
        self.assertTrue(any("meet your request" in line for line in self.log))

    def test_custom_literal_must_match(self):
        model = Mock()
        model.chat.side_effect = [call("open_app", app="editor"), call("type_text", text="Skydive Lab works!")]
        with self.assertRaisesRegex(Stop, "differs"):
            self.run_task('Write “My own line!”', model)
        self.desktop.type_text.assert_not_called()

    def test_creative_task_keeps_limits(self):
        for call in [action({"text": "abc"}, "send"), action({"text": "x" * 121}),
                     action({"text": "a\nb"}), action({"text": " "})]:
            model = Mock()
            model.chat.side_effect = [{"tool_calls": [action({"app": "editor"}, "open_app")]}, {"tool_calls": [call]}]
            with self.subTest(call=call), self.assertRaises(Stop):
                self.run_task("Write a story.", model)
        self.desktop.type_text.assert_not_called()

    def test_invalid_prompt_stops_before_open(self):
        self.desktop.open_app = Mock()
        for prompt in ["   ", "x" * 501, "a\nb", 'Write ""', "Type '" + "a"*121 + "'"]:
            with self.subTest(prompt=prompt), self.assertRaises(Stop):
                self.run_task(prompt, CannedModel())
        self.desktop.open_app.assert_not_called()

    def test_practice_does_not_invent_a_story(self):
        self.assertFalse(self.run_task("Write a story.", CannedModel()))
        self.desktop.type_text.assert_not_called()
        self.assertIn("quoted", self.log[-1])

    def test_interactive_example_or_own_line(self):
        for answer, expected in [("", "Skydive Lab works!"), ('Write "Team Orbit"', "Team Orbit")]:
            with self.subTest(answer=answer), patch("builtins.input", return_value=answer), \
                    patch("sys.argv", ["skydive", "--practice", "--reference"]), \
                    redirect_stdout(io.StringIO()) as output:
                self.assertEqual(__main__.main(), 0)
                self.assertIn("Verified edit  " + expected, output.getvalue())

    def test_scripted_run_needs_no_input(self):
        args = ["skydive", "--practice", "--reference", "--prompt", "Type 'Room 204'"]
        with patch("builtins.input") as ask, patch("sys.argv", args), \
                redirect_stdout(io.StringIO()) as output:
            self.assertEqual(__main__.main(), 0)
            ask.assert_not_called()
            self.assertIn("Verified edit  Room 204", output.getvalue())
