import math
import pytest
from civilkit import retaining


def test_ka_phi30():
    # phi=30 -> Ka=1/3, pressure at 3 m, gamma=18 -> 18 kPa
    assert retaining.active_pressure_kpa(3, 18, 30) == pytest.approx(18.0)


def test_passive_phi30():
    # Kp=3 -> 3*18*1 = 54 kPa at 1 m
    assert retaining.passive_pressure_kpa(1, 18, 30) == pytest.approx(54.0)


def test_thrust_no_surcharge():
    r = retaining.active_thrust(4, 18, 30)
    assert r["thrust_kn_per_m"] == pytest.approx(0.5 * (1/3) * 18 * 16)
    assert r["line_of_action_m"] == pytest.approx(4/3)


def test_thrust_with_surcharge():
    r = retaining.active_thrust(4, 18, 30, surcharge_kpa=10)
    soil = 0.5 * (1/3) * 18 * 16
    sur = (1/3) * 10 * 4
    assert r["thrust_kn_per_m"] == pytest.approx(soil + sur)
    assert 4/3 < r["line_of_action_m"] < 2.0


def test_stable_wall():
    # Heavy wide wall should pass all checks
    r = retaining.gravity_wall_stability(3, 2.5, 180, 18, 30)
    assert r["fs_overturning"] >= 2.0
    assert r["fs_sliding"] >= 1.5
    assert r["within_middle_third"]
    assert r["ok"]


def test_unstable_wall():
    # Light narrow tall wall should fail
    r = retaining.gravity_wall_stability(6, 1.0, 60, 18, 30)
    assert not r["ok"]
    assert r["fs_overturning"] < 2.0


def test_q_max_min_average():
    r = retaining.gravity_wall_stability(3, 2.5, 180, 18, 30)
    assert (r["q_max_kpa"] + r["q_min_kpa"]) / 2 == pytest.approx(180 / 2.5)


def test_invalid_phi():
    with pytest.raises(ValueError):
        retaining.active_pressure_kpa(1, 18, 0)
