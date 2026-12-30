"""M0-04 / M0-16 · partial AT-01 NET-04, AT-29 VER-02, AT-04 OPS-05.

Check the two offline development documents, not browser behavior or acceptance.
"""
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
FEATURE = "specs/001-local-print/"
ADR = FEATURE + "decisions/0002-m0-demonstration-milestone.md"
SOURCES = (
    ADR, FEATURE + "tasks.md", FEATURE + "plan.md", FEATURE + "spec.md",
    FEATURE + "contracts/m0-interfaces.md", FEATURE + "contracts/m0-threat-model.md",
)
CSP = "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"
META = {
    "charset": {"charset": "utf-8"},
    "policy": {"http-equiv": "Content-Security-Policy", "content": CSP},
    "viewport": {"name": "viewport", "content": "width=device-width, initial-scale=1"},
}
TAGS = set("""
html head meta title style body header main section h1 h2 h3 p strong em span code
figure figcaption input label ol li a q
""".split())
ATTRIBUTES = {
    "html": {"lang"}, "a": {"href"}, "ol": {"id"}, "li": {"id"},
    "input": {"id", "type"}, "label": {"for"},
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_markup(page):
    # Only XML-compatible HTML. No custom DTD, processing instructions or
    # comments; nothing in the document selects a file to open.
    require(page.startswith("<!doctype html>"), "doctype")
    body = page[len("<!doctype html>"):]
    require("<!" not in body and "<?" not in body and "xmlns" not in body, "declaration")
    root = ET.fromstring(body)
    require(root.tag == "html" and [e.tag for e in root] == ["head", "body"], "structure")
    require([e.tag for e in root[0]] == ["meta", "meta", "meta", "title", "style"],
            "head order")
    require([e.attrib for e in root.iter("meta")] == list(META.values()), "metadata or CSP")
    require((root[0].findtext("title") or "").strip(), "missing page title")
    require((root[0].findtext("title") or "").strip(), "missing page title")
    ids = set()
    for el in root.iter():
        require(el.tag in TAGS, "unknown element: " + el.tag)
        if el.tag != "meta":
            allowed = ATTRIBUTES.get(el.tag, set()) | {"class"}
            require(set(el.attrib) <= allowed, "unknown attribute on " + el.tag)
        if "id" in el.attrib:
            name = el.get("id")
            require(name and name not in ids, "duplicate or empty id")
            ids.add(name)
        if el.tag in {"title", "style", "meta", "input"}:
            require(not len(el), "unexpected children")
    require(len(list(root.iter("style"))) == 1, "unexpected stylesheet")
    css = root[0].findtext("style")
    # Limit at-rules and functions as well as punctuation. No strings, comments,
    # escapes, URL functions, image-set or imports, even in unused rules.
    require(re.fullmatch(r"[a-zA-Z0-9\s.,:;#%{}()@~*>_-]+", css), "CSS characters")
    require("@" not in re.sub(r"@(media|keyframes)\s+", "", css), "CSS at-rule")
    require("(" not in re.sub(r"(?<![\w-])(?:repeat|minmax|@media )\(", "", css),
            "CSS function")
    return root


# Only reviewed action and observation pairs. New assumptions require review.
VERIFICATION_STEPS = {
    "E4": (
        'Action: Replay fixture',
        'Expected: The sample report shows one fixture result.',
    ),
    "E15": (
        'Action: Compare the recorded peak memory and termination time of the oversized synthetic worker trial with the M0-S2 limits.',
        'Expected: The trial records a peak of at most 2 GiB and termination within 60 seconds. Otherwise keep M0-S2 blocked, including when either measurement is absent.',
    ),
}


def check_register(root, sources):
    registers = root.findall(".//ol[@id='evidence']")
    require(len(registers) == 1 and len(registers[0]), "missing or empty register")
    rows = {}
    for row in registers[0]:
        key = row.get("id", "")
        require(row.tag == "li" and re.fullmatch(r"E[1-9]\d*", key), "invalid row")
        require(row.text == '[{}] '.format(key), "missing or mismatched evidence ID")
        # Nested content could change rendered evidence after the checked prefix.
        require(all(not len(field) and not (field.tail or "").strip() for field in row),
                "unexpected content in evidence row")
        kind = row.findtext("strong")
        fields = [child.tag for child in row]
        if kind in ("VERIFIED", "CONFIRMED"):
            require(fields == ["strong", "span", "code", "q"], "source fields")
            file, quote = row.findtext("code"), row.findtext("q")
            require(file in sources and quote.strip() and quote in sources[file],
                    "missing source or exact quote: " + key)
            if kind == "VERIFIED":
                # No archived runs in this register: only read evidence is supported.
                require(row.findtext("span") == "read", "unarchived method")
            else:
                require(file == ADR and row.findtext("span") == "Owner", "owner decision")
        elif kind == "INFERRED":
            require(len(fields) > 1 and fields == ["strong"] + ["a"] * (len(fields) - 1),
                    "missing inference basis")
        elif kind == "ASSUMED":
            require(fields == ["strong", "span", "span"], "action and observation required")
            require(key == ("E4" if sources is FIXTURES else "E15"), "unexpected assumption")
            require(tuple(el.text for el in row[1:]) == VERIFICATION_STEPS.get(key),
                    "unreviewed verification step")
        else:
            raise ValueError("unknown evidence label")
        rows[key] = kind
    for link in root.iter("a"):
        target = link.get("href", "")
        require(target.startswith("#") and target[1:] in rows, "unresolved citation")
        require(not len(link), "unexpected citation content")
        require(link.text == rows[target[1:]] + " " + target[1:], "citation label mismatch")
    for row in registers[0]:
        if rows[row.get("id")] == "INFERRED":
            for link in row.findall("a"):
                require(rows[link.get("href")[1:]] in ("VERIFIED", "CONFIRMED"),
                        "unsupported inference")
    for el in root.iter("p"):
        require(el.find("a") is not None, "uncited paragraph")
    for el in root.iter("li"):
        if el not in registers[0]:
            require(el.find("a") is not None, "uncited feature")


def check_motion(root):
    figure = root.find(".//figure")
    require(figure is not None and [node.tag for node in figure] ==
            ["figcaption", "input", "label", "ol"], "diagram structure")
    caption, control, label, steps = figure
    require(control.attrib == {"id": "pause", "type": "checkbox"}
            and label.get("for") == "pause" and label.text == "Pause animation", "pause")
    require(caption.find("a") is not None and steps.get("class") == "flow"
            and len(steps) >= 2, "diagram")
    for node in steps:
        require(node.tag == "li" and node.findtext("span") in ("Existing", "Proposed", "Later"),
                "diagram status")
    css = re.sub(r"\s*([{}:~;()])\s*", r"\1", root[0].findtext("style")).replace(";}", "}")
    require(".flow li{animation:" in css and "@keyframes" in css
            and "#pause:checked~.flow li{animation-play-state:paused}" in css
            and "@media(prefers-reduced-motion:reduce){.flow li{animation:none}}" in css,
            "motion controls")


CONTROL = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"/>
<meta http-equiv="Content-Security-Policy" content="{CSP}"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Fixture</title><style>p {{ color: navy }}</style></head><body>
<p>Example <a href="#E3">INFERRED E3</a></p>
<ol id="evidence">
<li id="E1">[E1] <strong>VERIFIED</strong><span>read</span><code>sample.md</code><q>Exact text</q></li>
<li id="E2">[E2] <strong>CONFIRMED</strong><span>Owner</span><code>{ADR}</code><q>Decision</q></li>
<li id="E3">[E3] <strong>INFERRED</strong><a href="#E1">VERIFIED E1</a><a href="#E2">CONFIRMED E2</a></li>
<li id="E4">[E4] <strong>ASSUMED</strong><span>Action: Replay fixture</span><span>Expected: The sample report shows one fixture result.</span></li>
</ol></body></html>"""
FIXTURES = {"sample.md": "Exact text", ADR: "Decision"}


class TestM0Docs(unittest.TestCase):
    def test_AT_29_VER_02_reject_unverifiable_steps(self):
        root = check_markup(CONTROL)
        row = root.find(".//li[@id='E4']")
        for text in ("banana", " ", "Do something", "Verify it"):
            with self.subTest(text=text):
                step = row.find("span")
                original = step.text
                try:
                    step.text = text
                    with self.assertRaises(ValueError):
                        check_register(root, FIXTURES)
                finally:
                    step.text = original

    def test_AT_29_VER_02_reject_hidden_evidence_changes(self):
        for tag, text in (("q", "Exact text"), ("code", "sample.md"),
                          ("strong", "VERIFIED"), ("a", "INFERRED E3"),
                          ("span", "read")):
            extra = "<em> fabricated</em>"
            with self.subTest(tag=tag):
                before = text + "</" + tag + ">"
                changed = CONTROL.replace(before, text + extra + "</" + tag + ">", 1)
                self.assertNotEqual(changed, CONTROL)
                with self.assertRaises(ValueError):
                    check_register(check_markup(changed), FIXTURES)
        with self.assertRaises(ValueError):
            check_register(check_markup(CONTROL.replace("</q>", "</q> invented", 1)), FIXTURES)

    def test_AT_29_VER_02_visible_ids(self):
        root = check_markup(CONTROL)
        row = root.find(".//li[@id='E1']")
        for label in ("", "E21 ", "E1 extra"):
            with self.subTest(label=label):
                row.text = label
                with self.assertRaises(ValueError):
                    check_register(root, FIXTURES)

    def test_AT_01_NET_04_reject_unrenderable_title(self):
        for title in ("<title/>", "<title></title>", "<title> </title>"):
            with self.subTest(title=title):
                changed = CONTROL.replace("<title>Fixture</title>", title)
                self.assertNotEqual(changed, CONTROL)
                with self.assertRaises(ValueError):
                    check_markup(changed)

    def test_AT_01_NET_04_AT_29_VER_02_AT_04_OPS_05_offline_pages(self):
        sources = {}
        for name in SOURCES:
            path = ROOT / name
            self.assertEqual(path.resolve(), path, "linked source: " + name)
            sources[name] = path.read_text(encoding="utf-8")
        for name in ("overview.html", "architecture.html"):
            with self.subTest(page=name):
                path = ROOT / "docs" / name
                self.assertTrue(path.resolve() == path and path.is_file(), "missing " + name)
                root = check_markup(path.read_text(encoding="utf-8"))
                check_register(root, sources)
                check_motion(root)

    def test_AT_01_NET_04_reject_external_and_active_content(self):
        check_markup(CONTROL)
        for addition in (
            '<script src="//example.invalid/x"></script>', '<script>fetch("/x")</script>',
            '<link rel="stylesheet" href="x.css"/>', '<iframe src="x"></iframe>',
            '<img src="data:,x"/>', '<svg/>', '<video poster="x"/>', '<base href="//x"/>',
            '<meta http-equiv="refresh" content="0;url=//x"/>', '<p onclick="fetch(1)"/>',
            '<p style="background:url(x)"/>', '<a href="#E1" ping="//x"/>',
        ):
            with self.subTest(addition=addition), self.assertRaises(ValueError):
                check_markup(CONTROL.replace("<body>", "<body>" + addition))
        for css in ("@import 'x';", "@font-face {src:url(x)}", "p{background:URL(x)}",
                    "p{background:image-set('x')}", r"p{background:u\72l(x)}", "@import x;"):
            with self.subTest(css=css), self.assertRaises(ValueError):
                check_markup(CONTROL.replace("</style>", css + "</style>"))
        for policy in ("", CSP + "; img-src *", CSP.replace("none", "self")):
            with self.subTest(policy=policy), self.assertRaises(ValueError):
                check_markup(CONTROL.replace(CSP, policy))
        with self.assertRaises(ValueError):
            check_markup(re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>', "", CONTROL))

    def test_AT_29_VER_02_register_rules(self):
        check_register(check_markup(CONTROL), FIXTURES)
        for before, after in (
            ('id="evidence"', ''), ('id="E2"', 'id="E1"'), ("VERIFIED", "UNKNOWN"),
            ("sample.md", "../other.md"), (ADR, "missing.md"), ("Exact text", "exact text"),
            ("Decision", ""), ("Owner", "Anonymous"), ("read", "run"),
            ('<a href="#E1">VERIFIED E1</a><a href="#E2">CONFIRMED E2</a>', ""),
            ('href="#E2">CONFIRMED E2', 'href="#E4">ASSUMED E4'),
            ('href="#E1">VERIFIED E1', 'href="#E3">INFERRED E3'),
            ("Replay fixture", " "), ("Action: Replay fixture", "banana"),
            ("Expected: The sample report shows one fixture result.", "Expected: banana"),
            ("<span>Expected: The sample report shows one fixture result.</span>", ""),
            ("Action: Replay fixture", "Action: <em>Replay fixture</em>"), ("#E3", "#E8"), ("#E3", "https://example.invalid"),
            ("INFERRED E3", "VERIFIED E3"), ('<a href="#E3">INFERRED E3</a>', ""),
        ):
            with self.subTest(before=before, after=after):
                mutated = CONTROL.replace(before, after, 1)
                self.assertNotEqual(mutated, CONTROL)
                with self.assertRaises(ValueError):
                    check_register(check_markup(mutated), FIXTURES)

    def test_AT_04_OPS_05_diagram_requires_text_and_motion_controls(self):
        page = CONTROL.replace("</style>", """
            .flow li { animation: trace 12s infinite }
            @keyframes trace { 0% { color: navy } 100% { color: black } }
            #pause:checked ~ .flow li { animation-play-state: paused }
            @media (prefers-reduced-motion: reduce) { .flow li { animation: none } }
            </style>""").replace("<body>", """
            <body><figure><figcaption>Demo <a href="#E1">VERIFIED E1</a></figcaption>
            <input type="checkbox" id="pause"/><label for="pause">Pause animation</label>
            <ol class="flow">
            <li><span>Existing</span> Design <a href="#E1">VERIFIED E1</a></li>
            <li><span>Later</span> Release <a href="#E4">ASSUMED E4</a></li>
            </ol></figure>""")
        check_motion(check_markup(page))
        for token in ("Existing", 'for="pause"', "animation-play-state: paused",
                      "prefers-reduced-motion", "animation: none"):
            with self.subTest(token=token), self.assertRaises(ValueError):
                check_motion(check_markup(page.replace(token, "")))
