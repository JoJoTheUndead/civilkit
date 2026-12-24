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


def test_shear_design_hand_checked():
    # b=300, d=540, fc=28: Vc = 0.17*sqrt(28)*300*540/1000 = 145.7 kN
    s = design.shear_design(vu_kn=200, b_mm=300, d_mm=540, fc_mpa=28,
                            fy_mpa=420, av_mm2=157)
    assert s.vc_kn == pytest.approx(145.7, rel=0.01)
    assert s.vs_required_kn == pytest.approx(200 / 0.75 - s.vc_kn)
    assert s.shear_reinforcement_required
    assert s.stirrup_spacing_mm <= s.max_spacing_mm


def test_shear_not_required_for_small_vu():
    s = design.shear_design(vu_kn=40, b_mm=300, d_mm=540, fc_mpa=28,
                            fy_mpa=420, av_mm2=157)
    assert not s.shear_reinforcement_required
    assert s.stirrup_spacing_mm is None


def test_diagrams_udl():
    from civilkit import diagrams
    xs, shear, moment = diagrams.simply_supported_udl(w=10, length=6, points=13)
    assert shear[0] == pytest.approx(30)
    assert max(moment) == pytest.approx(45)
    assert moment[0] == pytest.approx(0)


def test_manning_flow():
    from civilkit import hydraulics
    q = hydraulics.rectangular_channel_flow(width_m=2, depth_m=1, slope=0.001)
    # A=2, R=0.5, V=(1/0.013)*0.5^(2/3)*sqrt(0.001)=1.53, Q=3.07 m3/s
    assert q == pytest.approx(3.07, rel=0.02)


def test_short_column_capacity():
    # 400x400, Ast=8x25=3927 mm2, fc=28, fy=420
    cap = design.short_column_capacity(160000, 3927, 28, 420)
    po = (0.85 * 28 * (160000 - 3927) + 420 * 3927) / 1000
    assert cap.po_kn == pytest.approx(po)
    assert cap.phi_pn_max_kn == pytest.approx(0.52 * po)


def test_lrfd_governing():
    from civilkit import loads
    name, value = loads.governing_combination(dead=100, live=80)
    assert name == "1.2D+1.6L+0.5Lr" and value == pytest.approx(248)
    # Uplift: wind suction dominates the minimum combination
    combos = loads.lrfd_combinations(dead=100, wind=-150)
    assert combos["0.9D+1.0W"] == pytest.approx(-60)


def test_surveying():
    from civilkit import surveying
    assert surveying.azimuth_to_bearing(45) == "N 45 E"
    assert surveying.azimuth_to_bearing(225) == "S 45 W"
    e, n = surveying.next_point(0, 0, 100, 90)  # due east
    assert e == pytest.approx(100) and n == pytest.approx(0, abs=1e-9)


def test_bearing_capacity_phi_zero():
    from civilkit import geotech
    # phi=0: q_ult = 5.7c + gamma*Df
    q = geotech.ultimate_bearing_capacity_kpa(50, 18, 1.0, 2.0, 0)
    assert q == pytest.approx(5.7 * 50 + 18)


def test_bearing_factors_increase_with_phi():
    from civilkit import geotech
    nc30, nq30, _ = geotech.bearing_capacity_factors(30)
    assert nc30 > 25 and nq30 > 15  # Terzaghi table approx Nc=37, Nq=22


def test_horizontal_curve():
    from civilkit import transportation
    c = transportation.horizontal_curve(200, 40)
    assert c["curve_length_m"] == pytest.approx(200 * 40 * 3.14159265 / 180, rel=1e-6)


def test_stopping_sight_distance():
    from civilkit import transportation
    # 80 km/h level: reaction 55.6 m + braking 72.6 m = ~128 m (AASHTO ~130 m)
    assert transportation.stopping_sight_distance_m(80) == pytest.approx(128, rel=0.03)


def test_hazen_williams():
    from civilkit import hydraulics
    # 1000 m, Q=0.1 m3/s, d=0.3 m, C=130 -> hf approx 6.4 m
    hf = hydraulics.hazen_williams_headloss_m(1000, 0.1, 0.3)
    assert hf == pytest.approx(6.4, rel=0.05)


def test_earthwork():
    from civilkit import estimating
    assert estimating.earthwork_average_end_area(10, 20, 30) == pytest.approx(450)
    assert estimating.earthwork_prismoidal(10, 15, 20, 30) == pytest.approx(450)


def test_doubly_reinforced_capacity_exceeds_singly():
    from civilkit.design import doubly_reinforced_capacity, flexural_capacity
    singly = flexural_capacity(3000, 300, 550, 28, 420)
    doubly = doubly_reinforced_capacity(3000, 1000, 300, 550, 50, 28, 420)
    assert doubly.phi_mn_knm > singly.phi_mn_knm
    assert doubly.neutral_axis_mm < singly.neutral_axis_mm


def test_doubly_reinforced_steel_roundtrip():
    from civilkit.design import (doubly_reinforced_capacity,
                                 doubly_reinforced_steel)
    steel = doubly_reinforced_steel(600, 300, 550, 50, 28, 420)
    assert not steel.singly_reinforced_sufficient
    assert steel.as_compression_mm2 > 0
    cap = doubly_reinforced_capacity(steel.as_tension_mm2,
                                     steel.as_compression_mm2,
                                     300, 550, 50, 28, 420)
    assert abs(cap.phi_mn_knm - 600) < 1.0


def test_doubly_reinforced_steel_singly_sufficient():
    from civilkit.design import doubly_reinforced_steel
    steel = doubly_reinforced_steel(200, 300, 550, 50, 28, 420)
    assert steel.singly_reinforced_sufficient
    assert steel.as_compression_mm2 == 0.0


def test_column_pm_interaction_endpoints():
    from civilkit.design import column_pm_interaction, short_column_capacity
    pts = column_pm_interaction(400, 400, 1500, 1500, 50, 28, 420)
    cap = short_column_capacity(400 * 400, 3000, 28, 420)
    assert abs(pts[0].phi_pn_kn - cap.phi_pn_max_kn) < 1.0
    assert pts[0].phi_mn_knm == 0.0
    assert pts[-1].pn_kn < 0  # pure tension
    assert max(p.phi_mn_knm for p in pts) > 200


def test_column_pm_interaction_monotonic_pn():
    from civilkit.design import column_pm_interaction
    pts = column_pm_interaction(400, 400, 1500, 1500, 50, 28, 420)
    pns = [p.pn_kn for p in pts[1:]]
    assert all(a >= b for a, b in zip(pns, pns[1:]))


def test_plot_diagrams_saves_png(tmp_path):
    pytest.importorskip("matplotlib")
    from civilkit import diagrams
    xs, shear, moment = diagrams.simply_supported_udl(w=10, length=6, points=61)
    out = tmp_path / "diagrams.png"
    fig = diagrams.plot_diagrams(xs, shear, moment, path=str(out))
    assert out.exists() and out.stat().st_size > 0
    assert len(fig.axes) == 2
    with pytest.raises(ValueError):
        diagrams.plot_diagrams(xs, shear[:-1], moment)
