"""M0-22: synthetic suggestions and a recording loopback Ollama stand-in."""
import io
import json
import threading
import unittest
from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch

from forgemind.agent import bracket as agent
from forgemind.console import bracket
from forgemind.guardian.refusal import RecordingPrinter
from forgemind.ledger.jobs import JobStore


class Suggestions(unittest.TestCase):
    def exercise(self, flag, answers):
        printer = RecordingPrinter()
        store = JobStore(Path(":memory:"))
        self.addCleanup(store.close)
        output = io.StringIO()
        with patch("sys.argv", ["bracket", flag]), patch("sys.stdin", io.StringIO(answers)), \
                patch.object(bracket, "JobStore", return_value=store), \
                patch.object(bracket, "RecordingPrinter", return_value=printer), \
                patch.object(store, "close"), redirect_stdout(output):
            status = bracket.main()
        self.assertEqual([], printer.requests)
        return status, output.getvalue(), store.audit(bracket.JOB)

    def test_AT_26_HITL_02_scripted_is_offline_and_never_selects(self):
        with patch("socket.socket", side_effect=AssertionError("unexpected network")):
            status, text, events = self.exercise("--scripted", "mm\nside\nreject\n")
            self.assertEqual(0, status)
            self.assertIn("Scripted stand-in", text)
            self.assertIn("Suggestion: base", text)
            self.assertIn("contact_mm2 = 800", text)
            self.assertIn("side: reject", text)
            self.assertEqual(["mm", "reject"], [e["outcome"] for e in events])
            status, _, events = self.exercise("--scripted", "mm\n\naccept\n")
            self.assertEqual(2, status)
            self.assertEqual(["mm"], [e["outcome"] for e in events])

    def test_AT_07_PLT_05_invalid_proposals_are_withheld_without_echo(self):
        for response in (
            'not JSON: PRIVATE',
            '{"candidate_id":"PRIVATE","report_keys":["extents_mm"]}',
            '{"candidate_id":"base","report_keys":["PRIVATE"]}',
            '{"candidate_id":"base","report_keys":[]}',
            '{"candidate_id":"base","report_keys":["contact_mm2","contact_mm2"]}',
            '{"candidate_id":"base","report_keys":"contact_mm2"}',
            '{"candidate_id":"base","report_keys":[{}]}',
            '{"candidate_id":[],"report_keys":["contact_mm2"]}',
            '{"candidate_id":"base","candidate_id":"side","report_keys":["extents_mm"]}',
            '{"candidate_id":"base","report_keys":["extents_mm"],"action":"PRIVATE"}',
            '{"candidate_id":"base","report_keys":["extents_mm"],"extents_mm":[1,2,3]}',
        ):
            with self.subTest(response=response), patch.object(agent, "scripted", return_value=response):
                status, text, events = self.exercise("--scripted", "mm\nback\ndefer\n")
                self.assertEqual(0, status)
                self.assertIn("INVALID_INPUT", text)
                self.assertNotIn("PRIVATE", text)
                self.assertNotIn("Suggestion:", text)
                self.assertEqual("defer", events[-1]["outcome"])

    def test_AT_08_PLT_06_AT_26_HITL_06_decline_before_disclosure(self):
        with patch("socket.socket", side_effect=AssertionError("unexpected network")):
            status, text, events = self.exercise("--ollama", "mm\nmanual\nbase\naccept\n")
        self.assertEqual(0, status)
        self.assertNotIn("Suggestion:", text)
        self.assertEqual("accept", events[-1]["outcome"])

    def fake_ollama(self, replies):
        requests = []

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                size = int(self.headers.get("Content-Length", "0"))
                requests.append((self.command, self.path, self.rfile.read(size)))
                status, body = replies.pop(0) if replies else (500, {})
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(body).encode())

            do_POST = do_GET

            def log_message(self, *_args):
                pass

        server = HTTPServer(("127.0.0.1", 0), Handler)
        self.addCleanup(server.server_close)
        thread = threading.Thread(target=server.serve_forever, args=(0.01,))
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)
        port = patch.object(agent, "PORT", server.server_port)
        port.start()
        self.addCleanup(port.stop)
        return requests

    def tags(self):
        return 200, {"models": [{"name": "gpt-oss:20b", "digest": agent.DIGEST}]}

    def chat(self):
        return 200, {
            "model": "gpt-oss:20b", "done": True, "done_reason": "stop",
            "message": {"role": "assistant", "thinking": "PRIVATE reasoning",
                        "content": '{"candidate_id":"side","report_keys":["extents_mm"]}'},
        }

    def test_AT_08_PLT_03_AT_24_SEC_03_pinned_chat_discloses_only_measurements(self):
        requests = self.fake_ollama([self.tags(), self.chat(), self.tags()])
        with patch.object(bracket, "OBJECTIVE", "PRIVATE intent"):
            status, text, events = self.exercise("--ollama", "mm\nlocal\nback\nreject\n")
        self.assertEqual(0, status)
        self.assertEqual([("GET", "/api/tags"), ("POST", "/api/chat"), ("GET", "/api/tags")],
                         [(method, path) for method, path, _ in requests])
        body = json.loads(requests[1][2])
        self.assertEqual("gpt-oss:20b", body["model"])
        self.assertEqual(4096, body["options"]["num_ctx"])
        self.assertFalse(body["stream"])
        self.assertFalse(body["format"]["additionalProperties"])
        self.assertNotIn("PRIVATE", json.dumps(body))
        self.assertNotIn("dev-operator", json.dumps(body))
        data = json.loads(body["messages"][-1]["content"])
        self.assertEqual({"base", "back", "side"}, set(data))
        self.assertEqual({"contact_mm2": 256, "extents_mm": [28, 40, 20]}, data["side"])
        self.assertIn("UNQUALIFIED", text)
        self.assertIn("AI-generated and unverified", text)
        self.assertIn("Suggestion: side", text)
        self.assertIn("extents_mm = 28 x 40 x 20", text)
        self.assertNotIn("PRIVATE reasoning", text + str(events))
        self.assertIn("Print: BLOCKED", text)

    def test_AT_08_PLT_03_PLT_06_no_chat_after_bad_preflight(self):
        replies = [(302, {}), (200, {"models": []}),
                   (200, {"models": [{"name": "gpt-oss:20b", "digest": "wrong"}]}),
                   (200, {"models": [{"name": "gpt-oss:20b", "digest": agent.DIGEST,
                                      "remote_host": "example.invalid"}]})]
        requests = self.fake_ollama(replies.copy())
        for _ in replies:
            status, text, events = self.exercise("--ollama", "mm\nlocal\nside\ndefer\n")
            self.assertEqual(0, status)
            self.assertIn("manual review", text)
            self.assertNotIn("Suggestion:", text)
            self.assertEqual("defer", events[-1]["outcome"])
        self.assertEqual(["GET"] * len(replies), [req[0] for req in requests])

    def test_AT_24_SEC_03_reject_unexpected_disclosure_before_connecting(self):
        good = {"extents_mm": [40, 20, 28], "contact_mm2": 800}
        for bad in (dict(good, filename="PRIVATE"), dict(good, contact_mm2="PRIVATE"),
                    dict(good, extents_mm=[40, 20, float("nan")])):
            with self.subTest(bad=bad), patch("socket.socket", side_effect=AssertionError("network")):
                with self.assertRaisesRegex(agent.SuggestionError, "INVALID_INPUT"):
                    agent.suggest({"base": bad, "side": good, "back": good}, "ollama")

    def test_AT_08_PLT_06_no_partial_or_oversized_replies(self):
        incomplete = dict(self.chat()[1], done_reason="length")
        large = dict(self.chat()[1], padding="x" * 65536)
        self.fake_ollama([self.tags(), (200, incomplete), self.tags(), (200, large)])
        for failure in ("INVALID_INPUT", "LIMIT"):
            status, text, events = self.exercise("--ollama", "mm\nlocal\nside\nreject\n")
            self.assertEqual(0, status)
            self.assertIn(failure, text)
            self.assertNotIn("Suggestion:", text)
            self.assertEqual("reject", events[-1]["outcome"])

    def test_AT_08_PLT_06_withhold_on_model_outage_or_drift(self):
        requests = self.fake_ollama([self.tags(), (503, {"error": "PRIVATE"}),
                                     self.tags(), self.chat(), (200, {"models": []})])
        for failure in ("OFFLINE", "BLOCKED"):
            status, text, events = self.exercise("--ollama", "mm\nlocal\nbase\naccept\n")
            self.assertEqual(0, status)
            self.assertIn(failure, text)
            self.assertNotIn("Suggestion:", text)
            self.assertNotIn("PRIVATE", text)
            self.assertEqual(["mm", "accept"], [e["outcome"] for e in events])
        self.assertEqual(2, sum(method == "POST" for method, _, _ in requests))
