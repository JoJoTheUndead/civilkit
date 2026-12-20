import math

import pytest

from civilkit import beams, concrete, rebar, sections, soil, units


def test_simply_supported_udl():
    r = beams.simply_supported_udl(w=10, length=6)
    assert r.reaction_left == pytest.approx(30)
    assert r.max_moment == pytest.approx(45)  # wL^2/8


def test_simply_supported_point_load_deflection():
    r = beams.simply_supported_point_load(p=48, length=2, ei=1)
    assert r.max_deflection == pytest.approx(48 * 8 / 48)


def test_cantilever_udl_moment():
    r = beams.cantilever_udl(w=5, length=4)
    assert r.max_moment == pytest.approx(40)  # wL^2/2


def test_rectangle_section():
    s = sections.rectangle(0.3, 0.6)
    assert s.area == pytest.approx(0.18)
    assert s.moment_of_inertia == pytest.approx(0.3 * 0.6**3 / 12)


def test_circle_section():
    s = sections.circle(1.0)
    assert s.area == pytest.approx(math.pi / 4)


def test_nominal_mix_m20():
    q = concrete.nominal_mix_quantities("M20", 1.0)
    # 1 m3 M20 nominal mix is roughly 8 bags of cement.
    assert 7.5 < q.cement_bags < 8.5
    assert q.sand_m3 > 0 and q.aggregate_m3 > q.sand_m3


def test_rebar_weight_rule():
    assert rebar.bar_weight_kg_per_m(16) == pytest.approx(256 / 162.2)
    assert rebar.bars_required(1000, 16) == 5  # 5*201 = 1005 mm2


def test_rankine_coefficients():
    assert soil.rankine_active_coefficient(30) == pytest.approx(1 / 3)
    assert soil.rankine_passive_coefficient(30) == pytest.approx(3.0)


def test_active_thrust():
    # 0.5 * (1/3) * 18 * 3^2 = 27 kN/m
    assert soil.active_thrust_kn_per_m(18, 3, 30) == pytest.approx(27)


def test_unit_conversion():
    value, unit = units.convert(12, "in")
    assert unit == "m" and value == pytest.approx(0.3048)


def test_invalid_inputs():
    with pytest.raises(ValueError):
        beams.simply_supported_udl(10, 0)
    with pytest.raises(ValueError):
        concrete.nominal_mix_quantities("M99", 1)
