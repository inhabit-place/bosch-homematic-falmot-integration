"""Valve regulator. Pure Python, no Home Assistant imports."""

from __future__ import annotations

from dataclasses import dataclass


def clamp(value: float, low: float, high: float) -> float:
    """Limit value to the range low..high."""
    return max(low, min(high, value))


@dataclass
class PiRegulator:
    """Turn a temperature error into a valve level between 0 and 100 %.

    level = base_level + error / proportional_band * 100 + slow correction
    """

    integral: float | None = None

    def compute(
        self,
        error: float,
        elapsed: float,
        *,
        proportional_band: float,
        base_level: float = 0.0,
        reset_time: float = 0.0,
        start_level: float | None = None,
        max_level: float = 100.0,
    ) -> float:
        """Return the level for an error in K, `elapsed` seconds after the last call.

        A positive error means the room is too cold.
        """
        proportional = error / proportional_band * 100
        direct = base_level + proportional
        if reset_time <= 0:
            self.integral = None
            return clamp(direct, 0, 100)

        if self.integral is None:
            # Take over smoothly from the level the valve has now.
            start = direct if start_level is None else start_level
            self.integral = clamp(start - direct, -100, 100)
        else:
            raw = direct + self.integral
            # Do not wind up while the valve already is at its limit.
            if not ((raw >= max_level and error > 0) or (raw <= 0 and error < 0)):
                self.integral = clamp(
                    self.integral + proportional * elapsed / (reset_time * 60),
                    -100,
                    100,
                )
        return clamp(direct + self.integral, 0, 100)
