"""Internal M0 job references. Only the service chooses the job and actor."""
from dataclasses import dataclass


class Stale(ValueError):
    """The reviewed revision is no longer current."""


@dataclass(frozen=True)
class Revision:
    job: str
    number: int
    objective: str
    digest: str
    units: str
    actor: str
    time: str


@dataclass(frozen=True)
class Artifact:
    revision: Revision
    kind: str
    digest: str
    parent: str
