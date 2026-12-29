"""M0-09: refusal is the only device-facing outcome in development."""
import unittest
from uuid import UUID

from forgemind.guardian.refusal import Guardian, RecordingPrinter


class Refusal(unittest.TestCase):
    def setUp(self):
        self.printer = RecordingPrinter()
        self.guardian = Guardian(self.printer)

    def test_AT_17_MCP_03_ACT_09_print_returns_only_blocked_review(self):
        first = self.guardian.propose("print")
        self.assertEqual("BLOCKED", first.error)
        self.assertEqual(("no machine record", "no slice", "no validated G-code"),
                         first.reasons)
        self.assertIsInstance(first.review_id, UUID)
        second = self.guardian.propose("print")
        self.assertNotEqual(first.review_id, second.review_id)
        self.assertEqual("UNSUPPORTED", self.guardian.propose(str(first.review_id)).error)
        self.assertEqual([], self.printer.requests)

    def test_AT_17_ACT_09_unknown_and_device_operations_never_dispatch(self):
        for op in ("move", "jog", "heat", "extrude", "raw", "firmware", "power",
                   "upload", "start", "cancel", "unknown", "", {"print": "device"}):
            with self.subTest(op=op):
                refusal = self.guardian.propose(op)
                self.assertEqual("UNSUPPORTED", refusal.error)
                self.assertIsNone(refusal.review_id)
                self.assertEqual([], self.printer.requests)
