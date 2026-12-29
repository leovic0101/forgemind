"""M0-03 · AT-29 subset · VER-01/02. Development coverage only, never acceptance."""
import copy
import json
import re
import unittest
from pathlib import Path

FEATURE = Path(__file__).resolve().parents[1] / "specs/001-local-print"
MANIFEST = FEATURE / "contracts/m0-scope.json"


def distinct(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate field: " + key)
        result[key] = value
    return result


def header_links(tasks, spec):
    """Use explicit task header links only. Do not infer coverage from nearby prose."""
    known = set(re.findall(r"^- \*\*([A-Z]+-\d+)\*\*", spec, re.M))
    known.update(re.findall(r"^\| (AT-\d+) ", spec, re.M))
    rows = {}
    section = tasks.split("## M0 ·", 1)[1].split("\n## ", 1)[0]
    for line in section.splitlines():
        if not line.startswith("- ["):
            continue
        match = re.fullmatch(r"- \[[ xX]\] \*\*(M0-(?:\d{2}|S\d+))\*\* · (.+)", line)
        if not match or match[1] in rows:
            raise ValueError("invalid or duplicate M0 task")
        task = match[1]
        refs = re.findall(r"\b[A-Z]{2,}-\d+\b", match[2])
        if not refs or len(refs) != len(set(refs)) or not set(refs) <= known:
            raise ValueError("invalid task references: " + task)
        rows[task] = set(refs)
    if not rows:
        raise ValueError("empty task set")
    return rows


def validate_scope(raw, required):
    data = json.loads(raw, object_pairs_hook=distinct)
    if (not isinstance(data, dict) or set(data) != {"version", "tasks"}
            or type(data["version"]) is not int or data["version"] != 1):
        raise ValueError("invalid manifest header")
    tasks = data["tasks"]
    if not isinstance(tasks, dict) or set(tasks) != set(required):
        raise ValueError("task coverage mismatch")
    for task, expected in required.items():
        row = tasks[task]
        if not isinstance(row, dict):
            raise ValueError("invalid mappings: " + task)
        for ref in sorted(expected - set(row)):
            raise ValueError("missing mapping: " + task + " " + ref)
        if set(row) != expected:
            raise ValueError("unexpected mapping: " + task)
        if any(value != "partial" for value in row.values()):
            raise ValueError("only partial scope is allowed: " + task)


class TestM0Scope(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = (FEATURE / "tasks.md").read_text(encoding="utf-8")
        cls.spec = (FEATURE / "spec.md").read_text(encoding="utf-8")
        cls.required = header_links(cls.tasks, cls.spec)
        cls.valid = {"version": 1, "tasks": {
            k: dict.fromkeys(sorted(v), "partial") for k, v in cls.required.items()
        }}

    def test_AT_29_VER_01_VER_02_manifest_matches_reviewed_headers(self):
        self.assertTrue(MANIFEST.is_file() and not MANIFEST.is_symlink(),
                        "Missing M0 development scope manifest")
        validate_scope(MANIFEST.read_text(encoding="utf-8"), self.required)

    def test_AT_29_VER_02_missing_mapping_and_valid_control(self):
        # Probe's independent example, forwarded by Compass to Forge.
        fixture = copy.deepcopy(self.valid)
        self.assertIn("NET-04", self.required["M0-04"])
        del fixture["tasks"]["M0-04"]["NET-04"]
        with self.assertRaisesRegex(ValueError, r"^missing mapping: M0-04 NET-04$"):
            validate_scope(json.dumps(fixture), self.required)
        fixture["tasks"]["M0-04"]["NET-04"] = "partial"
        validate_scope(json.dumps(fixture), self.required)

    def test_AT_29_VER_01_VER_02_each_mapping_is_required(self):
        for task, refs in self.required.items():
            for ref in refs:
                with self.subTest(task=task, ref=ref):
                    fixture = copy.deepcopy(self.valid)
                    del fixture["tasks"][task][ref]
                    with self.assertRaisesRegex(ValueError, "missing mapping"):
                        validate_scope(json.dumps(fixture), self.required)

    def test_AT_29_VER_02_no_promotion_or_inferred_links(self):
        for value in ("PASS", "ACCEPTED", "Partial", True, None, {"state": "partial"}):
            fixture = copy.deepcopy(self.valid)
            fixture["tasks"]["M0-03"]["VER-01"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_scope(json.dumps(fixture), self.required)
        for key in ("AT-99", "VER-99", "AT-01"):
            fixture = copy.deepcopy(self.valid)
            fixture["tasks"]["M0-03"][key] = "partial"
            with self.subTest(extra=key), self.assertRaises(ValueError):
                validate_scope(json.dumps(fixture), self.required)

    def test_AT_29_VER_02_unknown_reference_in_source(self):
        for ref in ("VER-01", "AT-29"):
            invalid = self.tasks.replace(ref, "BAD-99")
            with self.subTest(ref=ref), self.assertRaisesRegex(ValueError, "invalid task references"):
                header_links(invalid, self.spec)

    def test_AT_29_VER_02_reject_structural_drift(self):
        fixture = copy.deepcopy(self.valid)
        del fixture["tasks"]["M0-01"]
        raw = json.dumps(self.valid)
        for item in (json.dumps(fixture), raw.replace('"version": 1', '"version": true'),
                     raw.replace('"version": 1', '"version": 1, "version": 1'),
                     raw.replace('"version": 1', '"version": 1, "approval": "ACCEPTED"'),
                     raw.replace('"NET-04": "partial"', '"NET-04":"PASS","NET-04":"partial"', 1)):
            with self.assertRaises(ValueError):
                validate_scope(item, self.required)


if __name__ == "__main__":
    unittest.main()
