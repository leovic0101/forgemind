"""M0-05: synthetic revision, dependency and DEV audit behavior."""
import sqlite3
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from forgemind.core.jobs import Stale
from forgemind.ledger.jobs import JobStore


class Jobs(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "dev.sqlite"
        self.store = self.open_store()
        self.original = b"synthetic cube"
        self.job = self.store.begin("cube", "measure", self.original, "operator")

    def open_store(self):
        store = JobStore(self.path)
        self.addCleanup(store.close)
        return store

    def test_AT_09_DAT_01_DAT_02_units_invalidate_all_derivatives(self):
        self.assertEqual("UNKNOWN", self.job.units)
        with self.assertRaises(ValueError):
            self.store.report(self.job, b"unscaled bounds")
        mm = self.store.set_units(self.job, "mm", "operator")
        report = self.store.report(mm, b"bounds in mm")
        draft = self.store.draft(report, b"rotate")
        self.store.review(draft, "operator", "accept", "synthetic review")
        inch = self.store.set_units(mm, "in", "operator")
        reopened = self.open_store()
        self.assertEqual(inch, reopened.current("cube"))
        self.assertEqual(self.original, reopened.original(inch))
        self.assertEqual(self.original, reopened.original(self.job))
        self.assertEqual(b"rotate", reopened.history_bytes(draft))
        for artifact in (report, draft):
            with self.assertRaises(Stale):
                reopened.current_bytes(artifact)
        with self.assertRaises(Stale):
            reopened.draft(report, b"new draft")
        reopened.set_units(inch, "mm", "operator")
        with self.assertRaises(Stale):
            reopened.review(draft, "operator", "accept")
        self.assertEqual(["mm", "accept", "in", "mm"],
                         [d["outcome"] for d in reopened.audit("cube")])

    def test_AT_09_DAT_01_DAT_02_identical_bytes_do_not_confer_scope(self):
        other = self.store.begin("other", "inspect", self.original, "operator")
        self.assertEqual(self.job.digest, other.digest)
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.begin("cube", "replace", b"changed", "operator")
        self.assertEqual(self.original, self.store.original(self.job))
        mm = self.store.set_units(self.job, "mm", "operator")
        second = self.store.set_units(other, "mm", "operator")
        report = self.store.report(mm, b"bounds")
        with self.assertRaises(LookupError):
            self.store.draft(replace(report, revision=second), b"rotate")
        with self.assertRaises(Stale):
            self.open_store().set_units(self.job, "in", "operator")
        self.assertEqual(mm, self.store.current("cube"))

    def test_AT_09_DAT_02_HITL_05_failure_rolls_back_revision(self):
        db = sqlite3.connect(self.path)
        self.addCleanup(db.close)
        with db:
            db.execute("""CREATE TRIGGER fail_log BEFORE INSERT ON decisions
                          BEGIN SELECT RAISE(ABORT, 'audit unavailable'); END""")
        with self.assertRaisesRegex(sqlite3.IntegrityError, "audit unavailable"):
            self.store.set_units(self.job, "in", "operator")
        self.assertEqual(self.job, self.store.current("cube"))
        self.assertEqual([], self.store.audit("cube"))

    def test_AT_09_DAT_01_DAT_02_reject_missing_report_dependency(self):
        mm = self.store.set_units(self.job, "mm", "operator")
        draft = self.store.draft(self.store.report(mm, b"bounds"), b"rotate")
        db = sqlite3.connect(self.path)
        self.addCleanup(db.close)
        with db:
            db.execute("DELETE FROM artifacts WHERE kind='report'")
        with self.assertRaises(LookupError):
            self.store.review(draft, "operator", "accept")
        self.assertEqual(1, len(self.store.audit("cube")))

    def test_AT_09_DAT_01_HITL_05_verify_decisions_against_original_head(self):
        mm = self.store.set_units(self.job, "mm", "operator")
        draft = self.store.draft(self.store.report(mm, b"bounds"), b"tilt")
        self.store.review(draft, "operator", "reject", "poor contact")
        events = self.store.audit("cube")
        self.assertTrue(self.store.verify_copy("cube", events))
        self.assertEqual(self.job.number, events[0]["revision"])
        self.assertEqual(self.job.digest, events[0]["evidence"])
        self.assertEqual(mm.number, events[1]["revision"])
        self.assertEqual(draft.digest, events[1]["evidence"])
        self.assertEqual("poor contact", events[1]["rationale"])
        for event in events:
            self.assertEqual("operator", event["actor"])
            self.assertEqual("DEV", event["label"])
            self.assertTrue(event["time"].endswith("+00:00"))
        for copy in (events[:-1], events[::-1], events + events,
                     [dict(events[0], actor="changed"), events[1]]):
            self.assertFalse(self.store.verify_copy("cube", copy))
        with self.assertRaises(ValueError):
            self.store.review(draft, "operator", "ACCEPTED")
        self.assertEqual(events, self.store.audit("cube"))
