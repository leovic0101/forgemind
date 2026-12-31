"""M0-04 A/B · Guard the reviewed offline styles. See docs/agents/m0-04-remediation.md."""
import hashlib
import re
import unittest
from pathlib import Path

import test_m0_docs as docs


ROOT = Path(__file__).resolve().parents[1]
PAGES = ("overview", "architecture")
MUTATIONS = {
    "pause": "#pause:checked ~ .flow li { animation-play-state: running }",
    "reduce": "@media (prefers-reduced-motion: reduce) { .flow li { animation: trace 14s infinite } }",
    "register": "#evidence { display: none }",
    "quote": "#evidence q { visibility: hidden }",
    "extra": "#evidence li { opacity: 0 }",
}


def validate(name, page):
    root = docs.check_markup(page)
    docs.check_register(root, {p: (ROOT / p).read_text(encoding="utf-8") for p in docs.SOURCES})
    docs.check_motion(root)
    # Check raw CSS, since XML entity decoding differs from HTML style parsing.
    # Approve style changes only after repeating the offline browser controls.
    reviewed = {
        "overview": "99829569c86b47cbc97140277e0065616ad6b97b57ce9439b6d8576d5f8a185b",
        "architecture": "ffc94685f7becc4d3f5c391b819841d3b4ae5490eaf294693ff8c4300745568e",
    }
    styles = re.findall(r"<style>(.*?)</style>", page, re.DOTALL)
    if len(styles) != 1 or hashlib.sha256(styles[0].encode()).hexdigest() != reviewed[name]:
        raise ValueError("unreviewed offline stylesheet: " + name)


class TestReviewedStyles(unittest.TestCase):
    def test_M0_04_VER_02_NET_04_originals(self):
        for name in PAGES:
            with self.subTest(page=name):
                validate(name, (ROOT / "docs" / (name + ".html")).read_text(encoding="utf-8"))

    def test_M0_04_VER_02_NET_04_late_overrides(self):
        for name in PAGES:
            original = (ROOT / "docs" / (name + ".html")).read_text(encoding="utf-8")
            self.assertEqual(original.count("</style>"), 1)
            for case, rule in MUTATIONS.items():
                with self.subTest(page=name, mutation=case):
                    changed = original.replace("</style>", rule + "</style>", 1)
                    self.assertNotEqual(changed, original)
                    with self.assertRaisesRegex(ValueError, "unreviewed offline stylesheet"):
                        validate(name, changed)
