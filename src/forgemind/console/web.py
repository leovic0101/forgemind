"""M0-24: single-operator, synthetic-only loopback Console."""
import json
import secrets
import sys
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from time import monotonic
from typing import Optional

from forgemind.core.jobs import Stale
from forgemind.core.preparation import Preparation, encode


def _fields(pairs: list) -> dict:
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError("duplicate field")
        fields[key] = value
    return fields


def _matches(value: object, expected: Optional[str]) -> bool:
    return bool(expected and isinstance(value, str) and value.isascii()
                and secrets.compare_digest(value, expected))


class ConsoleServer(HTTPServer):
    def __init__(self, code: str):
        self.page = Path(__file__).with_name("preparation.html").read_text(encoding="utf-8")
        super().__init__(("127.0.0.1", 0), Handler)
        self.host = f"127.0.0.1:{self.server_port}"
        self.cookie = f"fm_dev_{self.server_port}"
        self.code: Optional[str] = code
        self.token: Optional[str] = None
        self.csrf: Optional[str] = None
        self.work: Optional[Preparation] = None
        self.last_activity = monotonic()

    def revoke(self) -> None:
        self.code = self.token = self.csrf = None
        if self.work is not None:
            self.work.close()
            self.work = None

    def service_actions(self) -> None:
        if monotonic() - self.last_activity >= 900:
            self.revoke()

    def server_close(self) -> None:
        self.revoke()
        super().server_close()


class Handler(BaseHTTPRequestHandler):
    server: ConsoleServer

    def setup(self) -> None:
        super().setup()
        self.connection.settimeout(5)

    def log_message(self, *_args) -> None:
        # Never record request lines, headers or sign-in material.
        pass

    def _reply(self, status: int, data: dict, *, cookie: str = "", page: bool = False) -> None:
        nonce = secrets.token_urlsafe(20)
        body = self.server.page.replace("__NONCE__", nonce).encode() if page else encode(data)
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8" if page else "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'nonce-{nonce}'; "
                         "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        if cookie:
            self.send_header("Set-Cookie", f"{self.server.cookie}={cookie}; Path=/; HttpOnly; SameSite=Strict")
        self.end_headers()
        self.wfile.write(body)

    def _deny(self, status: int, reason: str) -> None:
        self._reply(status, {"error": reason})

    def _only(self, header: str) -> Optional[str]:
        values = self.headers.get_all(header, [])
        return values[0] if len(values) == 1 else None

    def _body(self) -> dict:
        length = self._only("Content-Length") or ""
        if (not length.isdecimal() or not 0 < int(length) <= 1024
                or "Transfer-Encoding" in self.headers
                or self._only("Content-Type") != "application/json"):
            raise ValueError("invalid JSON envelope")
        data = self.rfile.read(int(length))
        if len(data) != int(length):
            raise ValueError("incomplete body")
        fields = json.loads(data.decode("utf-8"), object_pairs_hook=_fields)
        if not isinstance(fields, dict) or set(fields) != {
            "/login": {"code"}, "/logout": set(),
            "/prepare": {"version", "units", "priority", "mode", "local"},
            "/review": {"version", "face", "outcome"},
        }[self.path]:
            raise ValueError("unexpected fields")
        return fields

    def _handle(self) -> None:
        server = self.server
        if self._only("Host") != server.host:
            return self._deny(403, "Invalid host.")
        if self.command == "GET" and self.path == "/":
            return self._reply(200, {}, page=True)
        post = self.command == "POST"
        routes = ("/login", "/prepare", "/review", "/logout") if post else ("/state",)
        if self.path not in routes:
            return self._deny(404, "Unknown operation.")
        if (post or "Origin" in self.headers) and self._only("Origin") != f"http://{server.host}":
            return self._deny(403, "Invalid origin.")
        fields = self._body() if post else {}
        server.service_actions()
        if self.path == "/login":
            if not _matches(fields["code"], server.code):
                return self._deny(401, "Invalid or expired sign-in.")
            server.code = None
            server.work = Preparation()
            server.token = secrets.token_urlsafe(32)
            server.csrf = secrets.token_urlsafe(32)
            server.last_activity = monotonic()
            return self._reply(200, dict(server.work.state(), csrf=server.csrf), cookie=server.token)

        cookies = SimpleCookie()
        cookies.load(self._only("Cookie") or "")
        session = cookies.get(server.cookie)
        if server.work is None or not session or not _matches(session.value, server.token):
            return self._deny(401, "Session unavailable.")
        if post and not _matches(self._only("X-CSRF-Token"), server.csrf):
            return self._deny(403, "Invalid request token.")
        if self.path == "/logout":
            server.revoke()
            return self._reply(200, {}, cookie="; Max-Age=0")
        if self.path == "/prepare":
            result = server.work.prepare(**fields)
        elif self.path == "/review":
            result = server.work.review(**fields)
        else:
            result = server.work.state()
        server.last_activity = monotonic()
        self._reply(200, dict(result, csrf=server.csrf))

    def do_GET(self) -> None:
        try:
            self._handle()
        except Stale:
            self._deny(409, "Stale comparison.")
        except (ValueError, CookieError):
            self._deny(400, "Invalid input. Check the required choices.")

    do_POST = do_GET


def make_server(code: str) -> ConsoleServer:
    return ConsoleServer(code)


def main() -> int:
    if len(sys.argv) != 1 or not sys.stdin.isatty() or not sys.stdout.isatty():
        print("BLOCKED: start without arguments in a private interactive terminal.", file=sys.stderr)
        return 2
    with make_server(secrets.token_urlsafe(18)) as server:
        print(f"ForgeMind Console | DEV synthetic only | http://{server.host}/")
        print(f"One-time sign-in code: {server.code}")
        print("Keep this terminal private. Idle expiry: 15 minutes. Ctrl+C to stop.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("Console stopped. Session discarded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
