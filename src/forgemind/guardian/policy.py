"""Synthetic single-process policy model. No authentication, transport or device access."""
from dataclasses import dataclass
from threading import Lock

ACTIONS = frozenset(("upload", "select", "start", "pause", "resume", "cancel"))

@dataclass(frozen=True)
class Request:
    session: str
    action: str
    printer: str
    revision: str
    evidence_digest: str

class Simulation:
    def __init__(self):
        self.pending = {}
        self.used = set()
        self.events = []
        self.lock = Lock()
        self.incident = False

    def grant(self, nonce, request, now):
        with self.lock:
            if (self.incident or not nonce or nonce in self.used or
                    request.action not in ACTIONS or not all(vars(request).values())):
                return False
            self.used.add(nonce)
            self.pending[nonce] = (request, now)
            return True

    def withdraw(self, nonce):
        with self.lock:
            return self.pending.pop(nonce, None) is not None

    def freeze(self):
        with self.lock:
            self.incident = True
            self.pending.clear()

    def simulate(self, nonce, request, now):
        with self.lock:
            item = self.pending.pop(nonce, None)
            if self.incident or not item or item[0] != request or not 0 <= now-item[1] < 60:
                return False
            self.events.append(request)
            return True
