"""M0-21: analytic faces of a fixed L bracket. No mesh input."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Bracket:
    length: int = 40
    width: int = 20
    base: int = 4
    upright: int = 24
    wall: int = 4


BRACKET = Bracket()


@dataclass(frozen=True)
class Pose:
    name: str
    axes: str
    extents_mm: tuple[float, float, float]
    contact_mm2: float


def orientations(units: str) -> tuple[Pose, ...]:
    if units not in ("mm", "in"):
        raise ValueError("explicit mm or in required")
    scale = 25.4 if units == "in" else 1.0
    x = BRACKET.length * scale
    y = BRACKET.width * scale
    z = (BRACKET.base + BRACKET.upright) * scale
    # The side is an L, not the full rectangle of its bounding box.
    side = (BRACKET.length * BRACKET.base + BRACKET.wall * BRACKET.upright) * scale**2
    return (
        Pose("base", "XYZ", (x, y, z), x * y),
        Pose("back", "YZX", (y, z, x), y * z),
        Pose("side", "ZXY", (z, x, y), side),
    )
