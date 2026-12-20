"""Geotechnical helpers: Terzaghi bearing capacity (strip footing)."""
import math


def bearing_capacity_factors(phi_deg):
    """Terzaghi Nc, Nq, Ngamma for friction angle phi (degrees)."""
    if not 0 <= phi_deg < 45:
        raise ValueError("phi_deg must be in [0, 45)")
    if phi_deg == 0:
        return 5.7, 1.0, 0.0
    phi = math.radians(phi_deg)
    a = math.exp((3 * math.pi / 4 - phi / 2) * math.tan(phi))
    nq = a**2 / (2 * math.cos(math.radians(45) + phi / 2) ** 2)
    nc = (nq - 1) / math.tan(phi)
    ngamma = 1.8 * (nq - 1) * math.tan(phi)  # common approximation
    return nc, nq, ngamma


def ultimate_bearing_capacity_kpa(cohesion_kpa, unit_weight_kn_m3, depth_m,
                                  width_m, phi_deg):
    """Terzaghi ultimate bearing capacity for a strip footing, kPa."""
    if min(unit_weight_kn_m3, width_m) <= 0 or cohesion_kpa < 0 or depth_m < 0:
        raise ValueError("check inputs")
    nc, nq, ngamma = bearing_capacity_factors(phi_deg)
    surcharge = unit_weight_kn_m3 * depth_m
    return (cohesion_kpa * nc + surcharge * nq
            + 0.5 * unit_weight_kn_m3 * width_m * ngamma)


def allowable_bearing_capacity_kpa(*args, factor_of_safety=3.0, **kwargs):
    if factor_of_safety <= 0:
        raise ValueError("factor_of_safety must be positive")
    return ultimate_bearing_capacity_kpa(*args, **kwargs) / factor_of_safety
