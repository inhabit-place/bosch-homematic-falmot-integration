"""Tests for the regulator."""

import pytest

from custom_components.floor_heating_rooms.const import DEFAULT_SETTINGS
from custom_components.floor_heating_rooms.regulator import PiRegulator

PI = {"proportional_band": 5.0, "reset_time": 240}
DEFAULT = {
    key: DEFAULT_SETTINGS[key] for key in ("proportional_band", "base_level", "reset_time")
}


@pytest.mark.parametrize(
    ("error", "level"), [(2, 100), (0.8, 100), (0.3, 50), (0, 20), (-0.2, 0), (-1, 0)]
)
def test_defaults_behave_like_homematic(error, level):
    assert PiRegulator().compute(error, 60, **DEFAULT) == pytest.approx(level)


def test_integral_adds_proportional_part_once_per_reset_time():
    regulator = PiRegulator(integral=0.0)
    for _ in range(240):
        level = regulator.compute(1.0, 60, **PI)
    assert level == pytest.approx(40)


def test_takes_over_current_level_without_jump():
    assert PiRegulator().compute(1.0, 0, start_level=45, **PI) == pytest.approx(45)


def test_no_windup_at_limits():
    regulator = PiRegulator(integral=50.0)
    for _ in range(1000):
        regulator.compute(5.0, 60, **PI)
    assert regulator.integral == 50.0


@pytest.mark.parametrize("reset_time", [0, 720])
def test_closed_loop_settles_near_set_temperature(reset_time):
    """Simple slow room: 20 K above outside at full opening, 10 h time constant."""
    regulator, temperature, history = PiRegulator(), 18.0, []
    for _ in range(96 * 60):
        level = regulator.compute(
            21.0 - temperature, 60, **{**DEFAULT, "reset_time": reset_time}
        )
        temperature += (5 + 20 * level / 100 - temperature) / 600
        history.append(temperature)
    assert history[-1] == pytest.approx(21.0, abs=0.6 if reset_time == 0 else 0.1)
    assert max(history) < 22.0
