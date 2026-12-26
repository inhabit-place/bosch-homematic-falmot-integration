"""Tests for the PI regulator."""

import pytest

from custom_components.floor_heating_rooms.regulator import PiRegulator

PI = {"proportional_band": 5.0, "reset_time": 240}


def test_proportional_only():
    regulator = PiRegulator()
    options = {"proportional_band": 5.0, "reset_time": 0}
    assert regulator.compute(1.0, 60, **options) == pytest.approx(20)
    assert regulator.compute(9.0, 60, **options) == 100
    assert regulator.compute(-1.0, 60, **options) == 0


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


def test_closed_loop_settles_at_set_temperature():
    """Simple slow room: 20 K above outside at full opening, 10 h time constant."""
    regulator, temperature, history = PiRegulator(integral=0.0), 18.0, []
    for _ in range(72 * 60):
        level = regulator.compute(21.0 - temperature, 60, **PI)
        temperature += (5 + 20 * level / 100 - temperature) / 600
        history.append(temperature)
    assert history[-1] == pytest.approx(21.0, abs=0.1)
    assert max(history) < 22.0
