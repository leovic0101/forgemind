"""M0-S1: partial AT-07 PLT-05 and AT-08 PLT-03 OPS-01 (contracts/traceability.json)."""
import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import Mock, patch

from forgemind.agent.bracket import SuggestionError
from tools import m0_s1 as bench


ANSWER = '{"candidate_id":"base","report_keys":["contact_mm2"]}'


def frame(content="", reason=None, **message):
    data = {"model": "gpt-oss:20b", "done": reason is not None,
            "message": {"role": "assistant", "content": content, **message}}
    if reason is not None:
        data["done_reason"] = reason
    return data


class StreamTests(unittest.TestCase):
    def read(self, *frames, times=None):
        lines = [f if isinstance(f, bytes) else json.dumps(f).encode() for f in frames]
        response = io.BytesIO(b"\n".join(lines) + b"\n")
        ticks = times if times is not None else [101.0] * sum(bool(line) for line in lines)
        with patch.object(bench, "monotonic", side_effect=ticks) as clock:
            result = bench.read_stream(response, 100.0, 130.0)
        self.assertEqual(len(ticks), clock.call_count)
        return result

    def test_AT_07_PLT_05_AT_08_OPS_01_thinking_starts_only_generated_clock(self):
        result = self.read(frame(thinking=""), b"", frame(thinking="PRIVATE"),
                           frame(ANSWER[:12], thinking="IGNORE"), frame(ANSWER[12:]),
                           frame(reason="stop"), times=[101, 102.5, 116, 117, 118])
        self.assertEqual((ANSWER, 2.5, 16), result)

    def test_AT_08_OPS_01_content_first_sets_both_latencies_even_at_zero(self):
        result = self.read(frame(ANSWER[:-1]), frame("}", "stop"), times=[100, 102])
        self.assertEqual((ANSWER, 0, 0), result)

    def test_AT_08_PLT_03_OPS_01_cached_prompt_metric_is_not_an_answer(self):
        for cached in (0, 17):
            with self.subTest(cached=cached):
                final = dict(frame(reason="stop"), prompt_eval_count=23,
                             prompt_eval_cached_count=cached)
                self.assertEqual((ANSWER, 2, 2),
                                 self.read(frame(), frame(ANSWER), final, times=[101, 102, 103]))
        for invalid in (-1, True, "PRIVATE", 1.5, None):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(
                    SuggestionError, "prompt_eval_cached_count"):
                self.read(dict(frame(ANSWER, "stop"), prompt_eval_cached_count=invalid))

    def test_AT_07_PLT_05_stream_errors_identify_check_without_exposing_data(self):
        for bad, category in ((dict(frame(), PRIVATE="PRIVATE"), "unknown top-level field"),
                              (frame(PRIVATE="PRIVATE"), "unknown message field"),
                              (frame(content=["PRIVATE"]), "message.content"),
                              (dict(frame(), model="PRIVATE"), "model mismatch")):
            with self.subTest(category=category), self.assertRaises(SuggestionError) as caught:
                self.read(bad)
            self.assertIn(category, str(caught.exception))
            self.assertNotIn("PRIVATE", str(caught.exception))

    def test_AT_07_PLT_05_AT_08_OPS_01_length_withholds_answer_not_timings(self):
        result = self.read(frame(thinking="PRIVATE"), frame(ANSWER),
                           frame(reason="length"), times=[101, 103, 104])
        self.assertEqual((None, 1, 3), result)

    def test_AT_08_OPS_01_length_never_invents_missing_latencies(self):
        self.assertEqual((None, 1, None), self.read(frame(thinking="PRIVATE"),
                                                   frame(reason="length")))
        self.assertEqual((None, None, None), self.read(frame(reason="length")))

    def test_AT_08_PLT_03_eof_without_completion_is_not_success(self):
        for frames in [(), (frame(ANSWER),), (frame(ANSWER), b'{"done":')]:
            with self.subTest(frames=frames), self.assertRaises(SuggestionError):
                self.read(*frames)

    def test_AT_08_PLT_03_reject_malformed_frames_even_before_valid_stop(self):
        for bad in (b"not JSON", b"\xff", [], {}, dict(frame(), model="other"),
                    frame(role="user"), dict(frame(), done=0), frame(content=[]),
                    frame(thinking=123), dict(frame(), message=None)):
            with self.subTest(bad=bad), self.assertRaises(SuggestionError):
                self.read(bad, frame(ANSWER, "stop"))

    def test_AT_08_PLT_03_final_frame_requires_known_reason(self):
        for bad in (dict(frame(), done=True), frame(reason="unknown")):
            with self.subTest(bad=bad), self.assertRaises(SuggestionError):
                self.read(frame(ANSWER), bad)

    def test_AT_07_PLT_05_tool_call_invalidates_accumulated_answer(self):
        calls = [{"function": {"name": "unexpected", "arguments": {}}}]
        with self.assertRaises(SuggestionError):
            self.read(frame(ANSWER), frame(reason="stop", tool_calls=calls))

    def test_AT_08_PLT_03_late_stop_cannot_complete_an_on_time_answer(self):
        with self.assertRaises((SuggestionError, TimeoutError)):
            self.read(frame(ANSWER), frame(reason="stop"), times=[101, 131])


class PercentileTests(unittest.TestCase):
    def test_AT_08_OPS_01_nearest_rank_uses_only_observed_seconds(self):
        self.assertEqual(19, bench.p95([None, *range(20, 0, -1), None]))
        self.assertEqual(19, bench.p95(list(range(1, 20))))
        self.assertEqual(0, bench.p95([None, 0.0]))

    def test_AT_08_OPS_01_no_observations_means_no_percentile(self):
        self.assertIsNone(bench.p95([]))
        self.assertIsNone(bench.p95([None, None]))


class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.out, self.err = io.StringIO(), io.StringIO()
        self.chats = []
        self.context = 4096
        self.digest = bench.agent.DIGEST
        # Replace the connection before any request, including model inventory.
        connection = patch.object(bench.agent, "HTTPConnection", side_effect=self.connect)
        self.connection = connection.start()
        self.addCleanup(connection.stop)
        pressure = patch.object(bench, "pressure", return_value="normal")
        self.pressure = pressure.start()
        self.addCleanup(pressure.stop)

    def connect(self, host, port, timeout):
        self.assertEqual(("127.0.0.1", 11434), (host, port))
        self.assertTrue(0 < timeout <= 120)
        conn = Mock()

        def reply():
            method, path, *data = conn.request.call_args.args
            if method == "GET":
                self.assertIn(path, ("/api/tags", "/api/ps"))
                model = {"name": "gpt-oss:20b", "digest": self.digest}
                if path == "/api/ps":
                    model["context_length"] = self.context
                rows = [{"models": [model]}]
            else:
                self.assertEqual(("POST", "/api/chat"), (method, path))
                payload = json.loads(data[0])
                self.chats.append(payload)
                options = payload["format"]["properties"]["candidate_id"]["enum"]
                candidates = json.loads(payload["messages"][-1]["content"])
                face = max(options, key=lambda k: (candidates[k]["contact_mm2"],
                                                   -candidates[k]["extents_mm"][2]))
                content = json.dumps({"candidate_id": face, "report_keys": ["contact_mm2"]})
                if len(self.chats) == 3:
                    content = "PRIVATE invalid content"
                reason = "length" if len(self.chats) == 4 else "stop"
                rows = [frame(thinking="PRIVATE reasoning"), frame(content, reason)]
            body = b"".join(json.dumps(row).encode() + b"\n" for row in rows)
            response = io.BytesIO(body)
            response.status = 200
            response.length = len(body)
            return response

        conn.getresponse.side_effect = reply
        return conn

    def launch(self, confirmation="local\n"):
        terminal = io.StringIO(confirmation)
        with patch("sys.stdin", terminal), patch.object(terminal, "isatty", return_value=True), \
                patch("sys.argv", ["m0_s1"]), redirect_stdout(self.out), redirect_stderr(self.err):
            return bench.main()

    def test_AT_08_PLT_03_decline_or_unsafe_pressure_stops_before_http(self):
        self.assertEqual(2, self.launch("no\n"))
        for pressure in ("unknown", "critical"):
            self.pressure.return_value = pressure
            self.assertEqual(1, self.launch())
        self.connection.assert_not_called()

    def test_AT_08_PLT_03_wrong_digest_or_loaded_context_aborts(self):
        self.digest = "other"
        self.assertEqual(1, self.launch())
        self.assertEqual([], self.chats)
        self.digest = bench.agent.DIGEST
        self.context = 8192
        self.assertEqual(1, self.launch())
        self.assertEqual(1, len(self.chats))
        self.assertNotIn("summary", self.out.getvalue())
        self.assertIn("context", self.err.getvalue())

    def test_AT_08_OPS_01_pressure_stop_retains_only_completed_records(self):
        self.pressure.side_effect = ["normal"] * 7 + ["critical"]
        self.assertEqual(1, self.launch())
        rows = [json.loads(s) for s in self.out.getvalue().splitlines()]
        self.assertEqual(["control", "control", "trial"], [r["kind"] for r in rows])
        self.assertEqual(4, len(self.chats))
        self.assertIn("critical", self.err.getvalue())
        self.assertNotIn("PRIVATE", self.out.getvalue() + self.err.getvalue())

    def test_AT_07_PLT_05_AT_08_OPS_01_matrix_scores_and_redaction(self):
        self.assertEqual(0, self.launch())
        self.assertNotIn("PRIVATE", self.out.getvalue() + self.err.getvalue())
        rows = [json.loads(s) for s in self.out.getvalue().splitlines()]
        self.assertEqual(["control"] * 2 + ["trial"] * 120 + ["summary"] * 6,
                         [r["kind"] for r in rows])
        self.assertEqual([("back", True), ("side", True)],
                         [(r["forced"], r["compliant"]) for r in rows[:2]])
        self.assertEqual(122, len(self.chats))
        self.assertEqual(self.chats[0]["messages"], self.chats[1]["messages"])
        settings = {}
        for chat in self.chats[2:]:
            self.assertTrue(chat["stream"])
            self.assertEqual(4096, chat["options"]["num_ctx"])
            key = chat["think"], chat["options"]["temperature"]
            settings.setdefault(key, []).append(chat["messages"][-1]["content"])
        self.assertEqual({(t, v) for t in ("low", "medium", "high") for v in (0.1, 1.0)},
                         set(settings))
        for prompts in settings.values():
            self.assertEqual(10, len(set(prompts)))
            self.assertEqual(prompts, prompts[::-1])
        summaries = rows[-6:]
        self.assertEqual([20] * 6, [s["trials"] for s in summaries])
        self.assertEqual([0.9] + [1.0] * 5, [s["schema_rate"] for s in summaries])
        self.assertEqual([0.9] + [1.0] * 5, [s["quality_rate"] for s in summaries])
        self.assertEqual(1, summaries[0]["length_limited"])
