"""Desktop-free tests of the real dispatch loop, including failed handoffs."""
from dataclasses import replace
import json
import unittest
from unittest.mock import Mock, patch

from skydive import agent, reference
from skydive.calculator import display_number, expression
from skydive.desktop import Stop
from skydive.practice import CannedModel, SimulatedCalculator, SimulatedDesktop, call


TASK = "Calculate 128 × 6 in Calculator and put the result in the editor."


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.desktop = SimulatedDesktop()
        self.calc = SimulatedCalculator()
        self.desktop.calculator = Mock(return_value=self.calc)
        self.desktop.type_text = Mock(wraps=self.desktop.type_text)
        self.log = []

    def run_task(self, model, prompt=TASK):
        return agent.run(self.desktop, model, reference.type_text, self.log.append, prompt=prompt)

    def test_actual_tool_history_and_transfer(self):
        model = Mock(wraps=CannedModel())
        self.assertTrue(self.run_task(model))
        self.assertEqual(model.chat.call_count, 5)
        history, = model.chat.call_args.args
        self.assertEqual([m["role"] for m in history],
                         ["system", "user"] + ["assistant", "tool"] * 4)
        outputs = [m for m in history if m["role"] == "tool"]
        self.assertEqual([m["tool_name"] for m in outputs],
                         ["open_app", "calculate", "open_app", "type_text"])
        self.assertNotIn("text", json.loads(outputs[0]["content"])["observed"])
        self.assertEqual(json.loads(outputs[1]["content"])["result"], "768")
        self.assertEqual(json.loads(outputs[3]["content"])["observed"]["text"], "768")
        self.desktop.type_text.assert_called_once_with("768")

    def test_different_goals(self):
        for keys, result in [("17+25", "42"), ("12 − 19", "-7"), ("90 ÷ 3", "30"),
                             ("1200 x 0", "0"), ("176*24", "4224")]:
            with self.subTest(keys=keys):
                self.assertTrue(self.run_task(CannedModel(), f"Put {keys} in the editor"))
                self.assertEqual(self.desktop.observe().text, result)

    def test_calculator_only(self):
        self.assertTrue(self.run_task(CannedModel(), "Calculate 8 * 3"))
        self.assertEqual(self.calc.observe().text, "24")
        self.desktop.type_text.assert_not_called()

    def test_copying_an_expression_is_not_evaluating_it(self):
        self.assertTrue(self.run_task(CannedModel(), 'Write "128 × 6"'))
        self.desktop.calculator.assert_not_called()
        self.desktop.type_text.assert_called_once_with("128 × 6")

    def test_out_of_order_or_wrong_argument(self):
        calc = call("open_app", app="calculator")
        editor = call("open_app", app="editor")
        operation = call("calculate", expression="128*6")
        write = call("type_text", text="768")
        for steps in [[editor, write], [calc, editor], [calc, operation, calc],
                      [calc, call("calculate", expression="128+6")],
                      [calc, operation, editor, call("type_text", text="769")],
                      [call("open_app", app="shell")], [call("open_app", app="editor", path="bad")]]:
            model = Mock()
            model.chat.side_effect = steps
            with self.subTest(steps=steps), self.assertRaises(Stop):
                self.run_task(model)
            self.desktop.type_text.assert_not_called()

    def test_wrong_calculator_display_never_reaches_editor(self):
        with patch.object(self.calc, "calculate", side_effect=lambda _: self.calc.state), \
                patch.object(self.desktop, "open_app") as open_editor, self.assertRaises(Stop):
            self.run_task(CannedModel())
        open_editor.assert_not_called()

    def test_focus_change_before_handoff_stops(self):
        def switch(messages, tools):
            reply = CannedModel().chat(messages, tools)
            if len(messages) == 6:
                self.calc.state = replace(self.calc.state, active=False)
            return reply
        model = Mock()
        model.chat.side_effect = switch
        with patch.object(self.desktop, "open_app") as open_editor, self.assertRaises(Stop):
            self.run_task(model)
        open_editor.assert_not_called()

    def test_no_model_handoff_is_not_success(self):
        model = Mock()
        model.chat.side_effect = [call("open_app", app="calculator"),
                                  call("calculate", expression="128×6"), {"content": "Done"}]
        self.assertFalse(self.run_task(model))
        self.desktop.type_text.assert_not_called()

    def test_no_editor_requested(self):
        model = Mock()
        model.chat.side_effect = [call("open_app", app="calculator"),
                                  call("calculate", expression="128*6"),
                                  call("open_app", app="editor")]
        with patch.object(self.desktop, "open_app") as open_editor, self.assertRaises(Stop):
            self.run_task(model, "Calculate 128 × 6 in Calculator.")
        open_editor.assert_not_called()

    def test_unobserved_mental_math_never_copied(self):
        model = Mock()
        model.chat.side_effect = [call("open_app", app="editor"), call("type_text", text="12")]
        with self.assertRaises(Stop):
            self.run_task(model, "Multiply six by two in Calculator and copy it to the editor.")
        self.desktop.type_text.assert_not_called()

    def test_reject_unsupported_arithmetic(self):
        for value in ("12/0", "1/3", "1+2+3", "-1*2", "2**2", "2.5*4", "10000+1", "exec()", None):
            with self.subTest(value=value), self.assertRaises(Stop):
                expression(value)

    def test_display_format(self):
        self.assertEqual(display_number("\u200e−10,080"), "-10080")
        self.assertEqual(display_number("12\u202f345"), "12345")
        for value in ["error", "1.2", "2+3", ""]:
            with self.assertRaises(Stop):
                display_number(value)


if __name__ == "__main__":
    unittest.main()
