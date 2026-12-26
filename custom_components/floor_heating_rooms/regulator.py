"""PI regulator. Pure Python, no Home Assistant imports."""

from __future__ import annotations

from dataclasses import dataclass


def clamp(value: float, low: float, high: float) -> float:
    """Limit value to the range low..high."""
    return max(low, min(high, value))


@dataclass
class PiRegulator:
    """Turn a temperature error into a valve level between 0 and 100 %."""

    integral: float | None = None

    def compute(
        self,
        error: float,
        elapsed: float,
        *,
        proportional_band: float,
        reset_time: float,
        start_level: float | None = None,
        max_level: float = 100.0,
    ) -> float:
        """Return the level for an error in K, `elapsed` seconds after the last call.

        A positive error means the room is too cold.
        """
        proportional = error / proportional_band * 100
        if reset_time <= 0:
            self.integral = 0.0
            return clamp(proportional, 0, 100)

        if self.integral is None:
            # Take over smoothly from the level the valve has now.
            self.integral = clamp((start_level or 0.0) - proportional, 0, 100)
        else:
            raw = proportional + self.integral
            # Do not wind up while the valve already is at its limit.
            if not ((raw >= max_level and error > 0) or (raw <= 0 and error < 0)):
                self.integral = clamp(
                    self.integral + proportional * elapsed / (reset_time * 60), 0, 100
                )
        return clamp(proportional + self.integral, 0, 100)
