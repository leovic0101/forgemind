"""M0-21: a closed synthetic exercise, not an STL or hardware test."""
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from forgemind.console import bracket
from forgemind.guardian.refusal import RecordingPrinter
from forgemind.ledger.jobs import JobStore
from forgemind.print.bracket import orientations


class BracketRehearsal(unittest.TestCase):
    def exercise(self, answers):
        store = JobStore(Path(":memory:"))
        self.addCleanup(store.close)
        printer = RecordingPrinter()
        output = io.StringIO()
        with patch("sys.stdin", io.StringIO(answers)), redirect_stdout(output), \
                patch("builtins.open", side_effect=AssertionError("unexpected file")), \
                patch("socket.socket", side_effect=AssertionError("unexpected network")):
            status = bracket.rehearse(store, printer)
        self.assertEqual([], printer.requests)
        return status, output.getvalue(), store.audit("synthetic-bracket")

    def test_AT_11_GEO_04_GEO_05_face_areas_rotations_and_scale(self):
        mm = orientations("mm")
        self.assertEqual(
            [("base", (40, 20, 28), 800), ("back", (20, 28, 40), 560),
             ("side", (28, 40, 20), 256)],
            [(p.name, p.extents_mm, p.contact_mm2) for p in mm])
        for pose, inches in zip(mm, orientations("in")):
            self.assertEqual(pose.name, inches.name)
            for dim, scaled in zip(pose.extents_mm, inches.extents_mm):
                self.assertAlmostEqual(dim * 25.4, scaled)
            self.assertAlmostEqual(pose.contact_mm2 * 25.4**2, inches.contact_mm2)
        with self.assertRaises(ValueError):
            orientations("UNKNOWN")

    def test_AT_09_DAT_01_AT_26_HITL_02_HITL_05_edit_requires_fresh_choice(self):
        status, text, events = self.exercise("mm\nbase\nedit\nside\naccept\n")
        self.assertEqual(0, status)
        self.assertEqual(["mm", "edit", "accept"], [e["outcome"] for e in events])
        self.assertNotEqual(events[1]["evidence"], events[2]["evidence"])
        self.assertEqual(2, events[2]["revision"])
        self.assertEqual("DEV", events[2]["label"])
        self.assertIn("side: accept", text)
        self.assertIn(events[2]["evidence"], text)

    def test_AT_26_HITL_02_edit_only_offers_unreviewed_faces(self):
        status, text, events = self.exercise("mm\nbase\nedit\nback\nedit\nside\ndefer\n")
        self.assertEqual(0, status)
        self.assertIn("Face down (back / side)", text)
        self.assertIn("Review side (accept / reject / defer)", text)
        self.assertEqual(["mm", "edit", "edit", "defer"], [e["outcome"] for e in events])

    def test_AT_17_ACT_09_AT_26_HITL_01_HITL_02_no_decision_can_print(self):
        for outcome in ("accept", "reject", "defer"):
            with self.subTest(outcome=outcome):
                status, text, events = self.exercise(f"in\nback\n{outcome}\n")
                self.assertEqual(0, status)
                self.assertLess(text.index("DEV"), text.index("Units"))
                self.assertIn("508 x 711.2 x 1016 mm", text)
                self.assertIn("Fit: UNKNOWN", text)
                self.assertEqual(["in", outcome], [e["outcome"] for e in events])
                self.assertIn("Print: BLOCKED", text)
                self.assertIn("no machine record, no slice, no validated G-code", text)
                self.assertIn("Printer requests: 0", text)

    def test_AT_26_HITL_01_HITL_02_refuse_unknown_or_incomplete_input(self):
        for answers in ("", "unknown\n", "file.stl\n", "mm\n../file.stl\n",
                        "mm\nside\n", "mm\nside\n\n", "mm\nside\nprint\n",
                        "mm\nside\naccept" + " " * 50 + "\n"):
            with self.subTest(answers=answers):
                status, text, events = self.exercise(answers)
                self.assertNotEqual(0, status)
                self.assertIn("BLOCKED", text)
                self.assertFalse(any(e["action"] == "orientation" for e in events))
                if not answers.startswith("mm\n"):
                    self.assertNotIn("mm^2", text)

    def test_AT_26_HITL_01_no_path_argument(self):
        output = io.StringIO()
        with patch("sys.argv", ["bracket", "example.stl"]), redirect_stdout(output), \
                patch.object(bracket, "JobStore") as store:
            self.assertNotEqual(0, bracket.main())
        store.assert_not_called()
        self.assertIn("BLOCKED", output.getvalue())
        self.assertNotIn("example.stl", output.getvalue())
