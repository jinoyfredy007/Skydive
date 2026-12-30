import json
import unittest
from dataclasses import replace
from unittest.mock import Mock, patch

from skydive import agent, reference, student
from skydive.desktop import Stop
from skydive.ollama import Ollama, MODEL
from skydive.practice import CannedModel, SimulatedDesktop
from skydive.tools import OPEN, TYPE
from skydive.practice import call


def action(args, name="type_text"):
    return {"function": {"index": 0, "name": name, "arguments": args}}


class ExerciseTests(unittest.TestCase):
    def setUp(self):
        self.desktop = SimulatedDesktop()
        self.desktop.type_text = Mock(wraps=self.desktop.type_text)
        self.log = []

    def run_agent(self, model, exercise=reference.type_text):
        return agent.run(self.desktop, model, exercise, self.log.append)

    def test_real_client_payload_and_next_observation(self):
        model = Ollama()
        sent = []
        reply = {"role": "assistant", "content": "", "tool_calls": [
            action({"text": "Skydive Lab works!"})]}

        def endpoint(path, body):
            self.assertEqual(path, "/api/chat")
            sent.append(json.loads(json.dumps(body)))
            if len(sent) == 1:
                return {"message": call("open_app", app="editor")}
            return {"message": reply if len(sent) == 2 else
                    {"role": "assistant", "content": "Verified."}}

        with patch.object(model, "_request", side_effect=endpoint):
            self.assertTrue(self.run_agent(model))
        first, editing, second = sent
        self.assertEqual(first["model"], MODEL)
        self.assertIn(OPEN, first["tools"])
        self.assertIn(TYPE, editing["tools"])
        self.assertIn("Open the editor and write ‘Skydive Lab works!’",
                      first["messages"][1]["content"])
        self.assertIn('"text": ""', editing["messages"][-1]["content"])
        self.assertNotIn("tools", second)
        self.assertEqual(second["messages"][-2], reply)
        result = second["messages"][-1]
        self.assertEqual(result["role"], "tool")
        self.assertEqual(result["tool_name"], "type_text")
        actual = json.loads(result["content"])
        self.assertTrue(actual["verified"])
        self.assertEqual(actual["observed"]["text"], "Skydive Lab works!")
        self.assertEqual(self.desktop.observe().text, "Skydive Lab works!")
        self.desktop.type_text.assert_called_once_with("Skydive Lab works!")

    def test_bad_calls_never_type(self):
        good = action({"text": "Skydive Lab works!"})
        for calls in [[good, good], [action({"text": "Skydive Lab works!"}, "send")],
                      [action({})], [action({"text": 3})], [action({"text": "Wrong"})],
                      [action({"text": "Skydive Lab works!", "window": "other"})],
                      [action({"text": "a\nb"})], [action("not an object")], [None], {}]:
            model = Mock()
            model.chat.side_effect = [call("open_app", app="editor"), {"tool_calls": calls}]
            with self.subTest(calls=calls), self.assertRaises(Stop):
                self.run_agent(model)
            self.desktop.type_text.assert_not_called()
            self.assertEqual(self.desktop.observe().text, "")

    def test_focus_document_or_contents_changed(self):
        for change in [{"active": False}, {"document": "elsewhere"}, {"text": "mine"}]:
            def moved(messages, tools):
                if len(messages) > 2:
                    self.desktop.state = replace(self.desktop.state, **change)
                return CannedModel().chat(messages, tools)
            model = Mock()
            model.chat.side_effect = moved
            with self.subTest(change=change), self.assertRaises(Stop):
                self.run_agent(model)
            self.desktop.type_text.assert_not_called()

    def test_clarification_stops(self):
        model = Mock()
        model.chat.return_value = {"content": "Which document?"}
        self.assertFalse(self.run_agent(model))
        self.desktop.type_text.assert_not_called()
        self.assertEqual(model.chat.call_count, 1)

    def test_cannot_claim_success_from_reply(self):
        def wrong(text):
            self.desktop.state = replace(self.desktop.state, text="Wrong")
        self.desktop.type_text.side_effect = wrong
        self.assertFalse(self.run_agent(CannedModel()))
        self.assertIn("Mismatch", self.log[-2])
        self.desktop.type_text.assert_called_once()

    def test_repeat_request_cannot_trigger_second_write(self):
        model = Mock()
        model.chat.side_effect = [call("open_app", app="editor"),
                                  call("type_text", text="Skydive Lab works!"),
                                  call("type_text", text="Again")]
        self.assertTrue(self.run_agent(model))
        self.assertEqual(model.chat.call_count, 3)
        self.desktop.type_text.assert_called_once()

    def test_student_or_unfinished_starter(self):
        ok = self.run_agent(CannedModel(), student.type_text)
        if not ok:
            self.assertIn("Paused", self.log[-1])
            self.desktop.type_text.assert_not_called()
        else:
            self.desktop.type_text.assert_called_once_with("Skydive Lab works!")


if __name__ == "__main__":
    unittest.main()
