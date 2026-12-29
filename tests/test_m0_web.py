"""M0-24: synthetic loopback sessions; partial scenarios in contracts/traceability.json."""
import json
import unittest
from http.client import HTTPConnection
from http.cookies import SimpleCookie
from queue import Queue
from threading import Thread
from unittest.mock import patch

from forgemind.console.web import make_server


LOGIN = {"code": "synthetic-code"}
PREPARE = {"version": 0, "units": "mm", "priority": "height",
           "mode": "scripted", "local": False}
REVIEW = {"version": 1, "face": "base", "outcome": "reject"}


class WebSession(unittest.TestCase):
    def setUp(self):
        # The one-time sign-in code and the authenticated session share this clock.
        clock = patch("forgemind.console.web.monotonic", return_value=1000)
        self.clock = clock.start()
        self.addCleanup(clock.stop)
        ready = Queue()

        def serve():
            try:
                # Create, use and close the SQLite store on the same thread.
                with make_server("synthetic-code") as server:
                    ready.put(server)
                    server.serve_forever(0.01)
            except Exception as error:
                ready.put(error)

        worker = Thread(target=serve, daemon=True)
        worker.start()
        server = ready.get(timeout=3)
        if isinstance(server, Exception):
            raise server

        def stop():
            # shutdown() itself can block if the request handler stalls.
            closer = Thread(target=server.shutdown, daemon=True)
            closer.start()
            closer.join(3)
            worker.join(3)
            self.assertFalse(closer.is_alive() or worker.is_alive(), "server did not stop")
            if not ready.empty():
                raise ready.get_nowait()

        self.addCleanup(stop)
        host, self.port = server.server_address
        self.assertEqual("127.0.0.1", host)
        self.origin = f"http://127.0.0.1:{self.port}"
        self.auth = {}

    def request(self, path, data=None, **overrides):
        headers = {} if path == "/login" else self.auth.copy()
        if data is not None:
            headers.update({"Origin": self.origin, "Content-Type": "application/json"})
            if not isinstance(data, bytes):
                data = json.dumps(data).encode()
        headers.update(overrides)
        headers = {k: v for k, v in headers.items() if v is not None}
        conn = HTTPConnection("127.0.0.1", self.port, timeout=3)
        try:
            conn.request("GET" if data is None else "POST", path, data, headers)
            with conn.getresponse() as response:
                return response.status, response.headers, response.read()
        finally:
            conn.close()

    def denied(self, path, data=None, **headers):
        status, _, body = self.request(path, data, **headers)
        self.assertIn(status, range(400, 500), path)
        if path == "/state":
            self.assertNotIn(b'"csrf"', body)

    def state(self, path="/state", data=None):
        status, headers, body = self.request(path, data)
        self.assertEqual(200, status, path)
        self.assertEqual("application/json", headers.get_content_type())
        state = json.loads(body)
        if path == "/login":
            cookie, = SimpleCookie(headers["Set-Cookie"]).values()
            self.assertTrue(cookie.value)
            self.assertTrue(cookie["httponly"])
            self.assertEqual("strict", cookie["samesite"].lower())
            self.auth["Cookie"] = cookie.OutputString(attrs=[])
        if path in ("/login", "/state"):
            self.assertIsInstance(state["csrf"], str)
            self.assertTrue(state["csrf"])
        if "csrf" in state:
            self.auth["X-CSRF-Token"] = state["csrf"]
        return state

    def login(self):
        self.assertEqual(0, self.state("/login", LOGIN)["version"])

    def test_AT_03_NET_03_only_login_page_is_public(self):
        status, headers, page = self.request("/")
        self.assertEqual(200, status)
        self.assertEqual("text/html", headers.get_content_type())
        self.assertTrue(page)
        self.assertNotIn(b"synthetic-code", page)
        self.denied("/state")
        self.denied("/login", {"code": "wrong"})
        self.denied("/login", LOGIN, Origin="http://foreign.invalid")
        self.denied("/login", LOGIN, Origin=None)
        self.login()
        self.assertEqual(0, self.state()["version"])
        self.denied("/login", LOGIN)

    def test_AT_03_NET_03_mutation_requires_exact_origin_host_cookie_and_csrf(self):
        self.login()
        self.denied("/state", Host="foreign.invalid")
        self.denied("/state", Cookie=None)
        for change in ({"Host": "foreign.invalid"}, {"Host": "127.0.0.1"},
                       {"Origin": "http://foreign.invalid"}, {"Origin": None},
                       {"Origin": "http://127.0.0.1"}, {"Cookie": None},
                       {"X-CSRF-Token": None}, {"X-CSRF-Token": "wrong"},
                       {"Content-Type": "text/plain"}):
            with self.subTest(change=change):
                self.denied("/prepare", PREPARE, **change)
                self.assertEqual(0, self.state()["version"])
        self.assertEqual(1, self.state("/prepare", PREPARE)["version"])

    def test_AT_03_NET_03_AT_27_HITL_05_only_explicit_unambiguous_reviews(self):
        self.login()
        self.state("/prepare", PREPARE)
        for data in (dict(REVIEW, actor="synthetic"), dict(REVIEW, version=True),
                     {"version": 1, "face": "base"},
                     b'{"version":1,"face":"side","face":"base","outcome":"reject"}'):
            with self.subTest(data=data):
                self.denied("/review", data)
                state = self.state()
                self.assertEqual(1, state["version"])
                self.assertEqual([], state["history"])
                self.assertEqual(0, state["requests"])

    def test_AT_26_HITL_02_HITL_06_AT_27_HITL_05_AT_17_ACT_09_review_not_advice(self):
        self.login()
        draft = self.state("/prepare", PREPARE)
        self.assertEqual(1, draft["version"])
        self.assertEqual("side", draft["advice"]["face"])
        self.assertEqual(3, len(draft["poses"]))
        self.assertEqual([], draft["history"])
        reviewed = self.state("/review", REVIEW)
        self.assertEqual(2, reviewed["version"])
        self.assertEqual([("base", "reject")],
                         [(e["face"], e["outcome"]) for e in reviewed["history"]])
        self.assertEqual(0, reviewed["requests"])

    def test_AT_09_DAT_01_DAT_02_stale_review_after_units_change(self):
        self.login()
        self.state("/prepare", PREPARE)
        revised = self.state("/prepare", dict(PREPARE, version=1, units="in"))
        self.assertEqual(2, revised["version"])
        self.denied("/review", REVIEW)
        current = self.state()
        self.assertEqual(2, current["version"])
        self.assertEqual([], current["history"])

    def test_AT_09_DAT_02_AT_27_HITL_05_replay_cannot_append_another_decision(self):
        self.login()
        self.state("/prepare", PREPARE)
        reviewed = self.state("/review", REVIEW)
        self.denied("/review", REVIEW)
        current = self.state()
        self.assertEqual(2, current["version"])
        self.assertEqual(reviewed["history"], current["history"])
        self.assertEqual(0, current["requests"])

    def test_AT_03_NET_03_logout_revokes_cookie_and_does_not_reset_code(self):
        self.login()
        self.denied("/logout", {}, **{"X-CSRF-Token": None})
        self.assertIn(self.request("/logout", {})[0], range(200, 300))
        self.denied("/state")
        self.denied("/prepare", PREPARE)
        self.denied("/login", LOGIN)

    def test_AT_03_NET_03_unused_code_expires_before_login(self):
        self.clock.return_value += 900
        self.denied("/login", LOGIN)

    def test_AT_03_NET_03_fifteen_minutes_idle_since_last_activity(self):
        self.login()
        self.clock.return_value += 899
        self.state()
        self.clock.return_value += 899
        self.state()
        self.clock.return_value += 900
        self.denied("/prepare", PREPARE)
        self.denied("/state")
        self.denied("/login", LOGIN)

    def test_AT_26_HITL_06_live_advice_requires_fresh_confirmation(self):
        self.login()
        with patch("forgemind.agent.bracket.suggest") as suggest:
            for value in (False, 1, "true"):
                self.denied("/prepare", dict(PREPARE, mode="ollama", local=value))
            self.denied("/print", {})
            self.denied("/prepare", dict(PREPARE, path="file.stl"))
            suggest.assert_not_called()
            self.assertEqual(0, self.state()["requests"])
