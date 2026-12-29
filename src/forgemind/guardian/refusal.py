"""M0-09: DEV reviews, with no approval or dispatch implementation."""
from dataclasses import dataclass, field
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class RecordingPrinter:
    requests: list[str] = field(default_factory=list)

    def send(self, operation: str) -> None:
        self.requests.append(operation)


@dataclass(frozen=True)
class Refusal:
    error: str
    reasons: tuple[str, ...]
    review_id: Optional[UUID] = None


class Guardian:
    def __init__(self, printer: RecordingPrinter):
        self._printer = printer

    def propose(self, operation: object) -> Refusal:
        if not isinstance(operation, str) or operation != "print":
            return Refusal("UNSUPPORTED", ("operation not available in development",))
        return Refusal("BLOCKED", ("no machine record", "no slice", "no validated G-code"),
                       uuid4())
