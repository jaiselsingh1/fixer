"""Springs, for judging the theme."""
import math
from dataclasses import dataclass, field

MAX_STEPS = 1_000
PATTERN = r"^coil-(\d+)\s*$"


# Pull grows with distance, so the sign is always against x.
@dataclass
class Spring:
    stiffness: float = 120.0
    label: str = "coil"
    history: list[float] = field(default_factory=list)

    @property
    def period(self) -> float:
        return 2 * math.pi / math.sqrt(self.stiffness)

    def force(self, x: float | None, *, damped: bool = False) -> float:
        if x is None or not math.isfinite(x):
            raise ValueError(f"bad x: {x!r}\n")
        self.history.append(x)
        return -self.stiffness * x * (0.9 if damped else 1)


async def settle(springs: list[Spring]) -> dict[str, float]:
    return {s.label: s.force(0.5, damped=True) for s in springs[:MAX_STEPS]}
