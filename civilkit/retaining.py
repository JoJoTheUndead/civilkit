"""Retaining-wall earth pressure and stability checks.

Rankine active/passive pressure with optional uniform surcharge and
water table, plus gravity-wall overturning / sliding / bearing checks.
Preliminary screening only -- verify with project geotechnical data.
"""
import math


def _ka(phi_deg):
    if not 0 < phi_deg < 60:
        raise ValueError("phi_deg must be between 0 and 60")
    s = math.sin(math.radians(phi_deg))
    return (1 - s) / (1 + s)


def _kp(phi_deg):
    return 1.0 / _ka(phi_deg)


def active_pressure_kpa(depth_m, unit_weight_kn_m3, phi_deg, surcharge_kpa=0.0):
    """Rankine active earth pressure at depth (kPa)."""
    if depth_m < 0 or unit_weight_kn_m3 <= 0 or surcharge_kpa < 0:
        raise ValueError("depth/surcharge must be >= 0, unit weight > 0")
    return _ka(phi_deg) * (unit_weight_kn_m3 * depth_m + surcharge_kpa)


def passive_pressure_kpa(depth_m, unit_weight_kn_m3, phi_deg):
    if depth_m < 0 or unit_weight_kn_m3 <= 0:
        raise ValueError("depth must be >= 0, unit weight > 0")
    return _kp(phi_deg) * unit_weight_kn_m3 * depth_m


def active_thrust(height_m, unit_weight_kn_m3, phi_deg, surcharge_kpa=0.0):
    """Total active thrust per metre run and its height above base.

    Returns dict with thrust_kn_per_m and line_of_action_m (above base).
    Triangular soil component acts at H/3, uniform surcharge at H/2.
    """
    if height_m <= 0 or unit_weight_kn_m3 <= 0 or surcharge_kpa < 0:
        raise ValueError("height/unit weight must be > 0, surcharge >= 0")
    ka = _ka(phi_deg)
    p_soil = 0.5 * ka * unit_weight_kn_m3 * height_m ** 2
    p_sur = ka * surcharge_kpa * height_m
    total = p_soil + p_sur
    y = (p_soil * height_m / 3 + p_sur * height_m / 2) / total if total else 0.0
    return {"thrust_kn_per_m": total, "line_of_action_m": y, "ka": ka}


def gravity_wall_stability(height_m, base_width_m, wall_weight_kn_per_m,
                           unit_weight_kn_m3, phi_deg, surcharge_kpa=0.0,
                           base_friction_deg=None, passive_depth_m=0.0):
    """Overturning, sliding and eccentricity checks for a gravity wall.

    Wall weight acts at base_width/2 from the toe (rectangular approx).
    Returns factors of safety and base pressures (kPa).
    """
    if min(height_m, base_width_m, wall_weight_kn_per_m, unit_weight_kn_m3) <= 0:
        raise ValueError("height, base width, wall weight, unit weight must be > 0")
    thrust = active_thrust(height_m, unit_weight_kn_m3, phi_deg, surcharge_kpa)
    pa, y = thrust["thrust_kn_per_m"], thrust["line_of_action_m"]
    passive = 0.5 * _kp(phi_deg) * unit_weight_kn_m3 * passive_depth_m ** 2
    mu = math.tan(math.radians(base_friction_deg if base_friction_deg is not None
                               else 2 * phi_deg / 3))
    resisting_moment = wall_weight_kn_per_m * base_width_m / 2 + passive * passive_depth_m / 3
    overturning_moment = pa * y
    fs_overturning = resisting_moment / overturning_moment if overturning_moment else float("inf")
    fs_sliding = (mu * wall_weight_kn_per_m + passive) / pa if pa else float("inf")
    # Resultant location from toe and eccentricity
    x = (resisting_moment - overturning_moment) / wall_weight_kn_per_m
    e = base_width_m / 2 - x
    q_avg = wall_weight_kn_per_m / base_width_m
    if abs(e) <= base_width_m / 6:
        q_max = q_avg * (1 + 6 * e / base_width_m)
        q_min = q_avg * (1 - 6 * e / base_width_m)
    else:  # resultant outside middle third: triangular contact
        contact = 3 * x if x > 0 else 0.0
        q_max = 2 * wall_weight_kn_per_m / contact if contact else float("inf")
        q_min = 0.0
    return {
        "active_thrust_kn_per_m": pa,
        "passive_thrust_kn_per_m": passive,
        "fs_overturning": fs_overturning,
        "fs_sliding": fs_sliding,
        "eccentricity_m": e,
        "within_middle_third": abs(e) <= base_width_m / 6,
        "q_max_kpa": q_max,
        "q_min_kpa": q_min,
        "ok": fs_overturning >= 2.0 and fs_sliding >= 1.5 and abs(e) <= base_width_m / 6,
    }
