import pytest

from civilkit import design, footings


def test_beta1():
    assert design.beta1(28) == pytest.approx(0.85)
    assert design.beta1(35) == pytest.approx(0.80)
    assert design.beta1(70) == pytest.approx(0.65)  # floor


def test_flexural_capacity_hand_checked():
    # b=300, d=540, fc=28, fy=420, As=3x25mm bars = 1473 mm2
    cap = design.flexural_capacity(1473, 300, 540, 28, 420)
    a = 1473 * 420 / (0.85 * 28 * 300)
    expected_mn = 1473 * 420 * (540 - a / 2) / 1e6
    assert cap.mn_knm == pytest.approx(expected_mn)
    assert cap.tension_controlled and cap.phi == pytest.approx(0.90)


def test_required_steel_round_trip():
    req = design.required_steel(mu_knm=200, b_mm=300, d_mm=540, fc_mpa=28, fy_mpa=420)
    cap = design.flexural_capacity(req.as_required_mm2, 300, 540, 28, 420)
    assert cap.phi_mn_knm == pytest.approx(200, rel=0.01)


def test_min_steel():
    # 1.4/420 * 300 * 540 = 540 mm2 governs over 0.25*sqrt(28)/420*b*d
    assert design.min_steel_mm2(28, 420, 300, 540) == pytest.approx(540)


def test_square_footing_sizing():
    f = footings.size_square_footing(1000, 200, factored_load_kn=1400)
    assert f.side_m == pytest.approx(2.25)  # sqrt(5)=2.236 -> round up
    assert f.service_pressure_kpa <= 200
    assert f.factored_pressure_kpa == pytest.approx(1400 / 2.25**2)


def test_footing_moment():
    # qu=280 kPa, cantilever (2.25-0.45)/2=0.9 m -> 280*0.81/2=113.4
    assert footings.moment_at_column_face(280, 2.25, 0.45) == pytest.approx(113.4)
