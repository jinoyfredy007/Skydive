import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from skydive import __main__, drawing
from skydive.desktop import Stop
from skydive.practice import call


class DrawingTests(unittest.TestCase):
    def test_model_receives_verified_tool_result(self):
        args = {"petals": 11, "ink": "blue", "style": "star"}
        reply = call("draw_rosette", **args)
        with patch.object(drawing, "Ollama") as client, \
                patch.object(drawing, "draw_rosette", return_value={"file_verified": True}) as draw, \
                redirect_stdout(io.StringIO()):
            chat = client.return_value.chat
            chat.side_effect = [reply, {"content": "Ready."}]
            self.assertEqual(drawing.run("Draw a blue star with eleven points."), 0)
            draw.assert_called_once_with(**args)
            messages, = chat.call_args.args
            self.assertEqual(messages[-2], reply)
            self.assertEqual(messages[-1]["role"], "tool")
            self.assertEqual(messages[-1]["tool_name"], "draw_rosette")
            self.assertTrue(json.loads(messages[-1]["content"])["file_verified"])

    def test_replay_uses_only_its_new_local_file(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(tempfile, "tempdir", folder), \
                patch.object(sys, "argv", ["skydive", "--draw", "--practice"]), \
                patch.object(drawing, "Ollama") as client, \
                patch("webbrowser.open_new_tab") as browser, redirect_stdout(io.StringIO()):
            self.assertEqual(__main__.main(), 0)
            client.assert_not_called()
            path, = Path(folder).glob("SkydiveLab-*.html")
            browser.assert_called_once_with(path.resolve().as_uri())
            html = path.read_text(encoding="utf-8")
            self.assertIn("Red flower with 7 lobes", html)
            self.assertIn("default-src 'none'", html)
            self.assertNotIn("<script", html)
            self.assertNotIn("https://", html)
            self.assertEqual(html.count("<polygon "), 44)

    def test_untrusted_parameters_never_render(self):
        args = {"petals": 7, "ink": "red", "style": "flower"}
        valid = call("draw_rosette", **args)["tool_calls"]
        for bad in [{"petals": 2}, {"petals": 17}, {"petals": 7.0}, {"ink": "<script>"},
                    {"style": "circle"}, {"url": "file:///tmp"}, {"ink": []}]:
            with self.subTest(bad=bad), self.assertRaises(Stop):
                drawing.validate(call("draw_rosette", **(args | bad))["tool_calls"])
        for calls in [[], None, valid + valid, [None], call("type_text", **args)["tool_calls"]]:
            with self.subTest(calls=calls), self.assertRaises(Stop):
                drawing.validate(calls)

    def test_distinct_shapes(self):
        shapes = {drawing.contour(7, style, .5) for style in drawing.STYLES}
        self.assertEqual(len(shapes), len(drawing.STYLES))


if __name__ == "__main__":
    unittest.main()
