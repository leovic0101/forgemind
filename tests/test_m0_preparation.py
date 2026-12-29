"""M0-23: synthetic terminal and shared preparation service."""
import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from forgemind.agent import bracket as agent
from forgemind.console import bracket
from forgemind.core.preparation import Preparation


class PreparationTests(unittest.TestCase):
    def setUp(self):
        self.session = Preparation()
        self.addCleanup(self.session.close)
        no_network = patch("socket.socket", side_effect=AssertionError("unexpected network"))
        no_network.start()
        self.addCleanup(no_network.stop)

    def test_AT_11_GEO_04_GEO_05_AT_26_HITL_02_priority_and_operator_override(self):
        first = self.session.prepare(0, "mm", "contact", "scripted", False)
        self.assertEqual("base", first["advice"]["face"])
        self.assertIn("800", first["advice"]["explanation"])
        self.assertIn("256", first["advice"]["explanation"])
        self.assertEqual([], first["history"])
        result = self.session.review(1, "side", "accept")
        second = self.session.prepare(2, "in", "height", "scripted", False)
        self.assertEqual("side", second["advice"]["face"])
        self.assertIn("508", second["advice"]["explanation"])
        self.assertIn("711.2", second["advice"]["explanation"])
        self.assertEqual(result["history"], second["history"])
        event, = second["history"]
        self.assertEqual(("base", "side", "accept"),
                         (event["suggested"], event["face"], event["outcome"]))
        self.assertEqual("UNKNOWN", second["fit"])
        self.assertEqual(0, second["requests"])

    def test_AT_07_PLT_05_AT_08_PLT_06_withhold_unsound_advice_keep_manual(self):
        for index, proposal in enumerate((
            agent.Suggestion("side", ("contact_mm2",)),
            agent.Suggestion("base", ("extents_mm",)),
            agent.SuggestionError("OFFLINE: local Ollama unavailable"),
        )):
            with self.subTest(index=index), patch.object(agent, "suggest", side_effect=[proposal]):
                state = self.session.prepare(index * 2, "mm", "contact", "ollama", True)
                self.assertIsNone(state["advice"]["face"])
                self.assertIn("withheld", state["advice"]["explanation"])
                result = self.session.review(state["version"], "back", "defer")
                self.assertEqual("defer", result["history"][-1]["outcome"])
                self.assertEqual(0, result["requests"])

    def test_AT_08_PLT_03_AT_24_SEC_03_options_and_provenance(self):
        def reply(path, deadline, payload):
            self.assertEqual("/api/chat", path)
            self.assertEqual("low", payload["think"])
            self.assertEqual({"num_ctx": 4096, "num_predict": 512, "temperature": 1.0},
                             payload["options"])
            self.assertIn("lower Z", payload["messages"][0]["content"])
            data = json.loads(payload["messages"][1]["content"])
            self.assertEqual({"side", "back", "base"}, set(data))
            self.assertEqual({"contact_mm2", "extents_mm"}, set(data["side"]))
            return dict(model=agent.MODEL, done=True, done_reason="stop", message={
                "role": "assistant", "thinking": "PRIVATE",
                "content": '{"candidate_id":"side","report_keys":["extents_mm"]}'})

        with patch.object(agent, "check_model"), patch.object(agent, "_request", side_effect=reply):
            state = self.session.prepare(0, "mm", "height", "ollama", True)
        self.assertEqual("side", state["advice"]["face"])
        result = self.session.review(1, "base", "reject")
        self.assertIn(agent.DIGEST, json.dumps(result["history"]))
        self.assertNotIn("PRIVATE", json.dumps(result))
        self.assertIn("UNQUALIFIED", result["advice"]["source"])

    def test_AT_26_HITL_06_AT_17_ACT_09_invalid_choices_never_infer_or_decide(self):
        for args in (("mm", "contact", "ollama", False), ("mm", "height", "cloud", True),
                     ("UNKNOWN", "height", "manual", False), ("in", "file", "manual", False)):
            with self.assertRaises(ValueError):
                self.session.prepare(0, *args)
        manual = self.session.prepare(0, "mm", "contact", "manual", False)
        self.assertIsNone(manual["advice"]["face"])
        for face, action in (("base", "print"), ("", "accept"), ("side", "")):
            with self.assertRaises(ValueError):
                self.session.review(1, face, action)
        self.assertEqual([], self.session.state()["history"])
        self.assertEqual(0, self.session.state()["requests"])

    def test_AT_26_HITL_02_HITL_06_AT_17_ACT_09_terminal_replay(self):
        answers = "mm\nheight\nscripted\nbase\nreject\nagain\nmm\ncontact\nmanual\nside\ndefer\ndone\n"
        output = io.StringIO()
        with patch("sys.argv", ["bracket", "--prepare"]), \
                patch("sys.stdin", io.StringIO(answers)), redirect_stdout(output):
            self.assertEqual(0, bracket.main())
        for text in ("Suggestion: side", "base: reject", "side: defer", "Fit: UNKNOWN",
                     "Print: BLOCKED", "Printer requests: 0"):
            self.assertIn(text, output.getvalue())
