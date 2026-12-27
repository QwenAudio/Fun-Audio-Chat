import json
import unittest

from evaluate.SpeechFCEval.utils.compute_metrics_acebench import parse_fun_audio_chat_function_v1 as parse_ace
from evaluate.SpeechFCEval.utils.compute_metrics_bfcl import parse_fun_audio_chat_function_v1 as parse_bfcl


class ToolCallJSONTests(unittest.TestCase):
    def test_preserves_escaped_argument_values(self):
        for parse in (parse_ace, parse_bfcl):
            for value in (r"C:\notes\new.txt", "first\nsecond", r"literal\ntext"):
                with self.subTest(parser=parse.__module__, value=value):
                    arguments = {"text": value}
                    body = json.dumps({"name": "save", "arguments": arguments})
                    self.assertEqual(parse(f"<tool_call>{body}</tool_call>"), [{"save": arguments}])

    def test_escaped_layout_and_malformed_call(self):
        text = (
            r'<tool_call>{\n"name":"first",\n"arguments":{}}</tool_call>'
            '<tool_call>{broken}</tool_call>'
            '<tool_call>{"name":"last","arguments":{"n":1}}</tool_call>'
        )
        for parse in (parse_ace, parse_bfcl):
            with self.subTest(parser=parse.__module__):
                self.assertEqual(parse(text), [{"first": {}}, {"last": {"n": 1}}])
