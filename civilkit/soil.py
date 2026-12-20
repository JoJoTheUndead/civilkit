"""Basic soil mechanics / earth pressure helpers (Rankine theory)."""
import math


def rankine_active_coefficient(phi_deg):
    """Rankine active earth pressure coefficient Ka for friction angle phi."""
    if not 0 <= phi_deg < 90:
        raise ValueError("phi_deg must be in [0, 90)")
    s = math.sin(math.radians(phi_deg))
    return (1 - s) / (1 + s)


def rankine_passive_coefficient(phi_deg):
    """Rankine passive earth pressure coefficient Kp."""
    if not 0 <= phi_deg < 90:
        raise ValueError("phi_deg must be in [0, 90)")
    s = math.sin(math.radians(phi_deg))
    return (1 + s) / (1 - s)


def active_thrust_kn_per_m(unit_weight_kn_m3, height_m, phi_deg):
    """Total active thrust per metre run of wall, triangular distribution."""
    if unit_weight_kn_m3 <= 0 or height_m <= 0:
        raise ValueError("unit weight and height must be positive")
    ka = rankine_active_coefficient(phi_deg)
    return 0.5 * ka * unit_weight_kn_m3 * height_m**2
