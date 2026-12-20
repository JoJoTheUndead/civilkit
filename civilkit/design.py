"""Reinforced-concrete flexural design helpers (ACI 318, SI units).

Lengths in mm, strengths in MPa (N/mm2), moments in kN*m.
Singly reinforced rectangular sections only. Preliminary design aid;
verify against ACI 318 / SBC 304 and a licensed engineer.
"""
import math
from dataclasses import dataclass

ES_MPA = 200_000  # steel modulus


def beta1(fc_mpa):
    """ACI 318 stress-block factor beta1."""
    if fc_mpa <= 0:
        raise ValueError("fc_mpa must be positive")
    if fc_mpa <= 28:
        return 0.85
    return max(0.65, 0.85 - 0.05 * (fc_mpa - 28) / 7)


def balanced_rho(fc_mpa, fy_mpa):
    """Balanced reinforcement ratio."""
    return 0.85 * beta1(fc_mpa) * fc_mpa / fy_mpa * (600 / (600 + fy_mpa))


def min_steel_mm2(fc_mpa, fy_mpa, b_mm, d_mm):
    """ACI 318 minimum flexural reinforcement As,min."""
    return max(0.25 * math.sqrt(fc_mpa) / fy_mpa, 1.4 / fy_mpa) * b_mm * d_mm


@dataclass
class FlexureCapacity:
    mn_knm: float
    phi: float
    phi_mn_knm: float
    neutral_axis_mm: float
    epsilon_t: float
    tension_controlled: bool


def flexural_capacity(as_mm2, b_mm, d_mm, fc_mpa, fy_mpa):
    """Nominal and design moment capacity of a singly reinforced section."""
    if min(as_mm2, b_mm, d_mm, fc_mpa, fy_mpa) <= 0:
        raise ValueError("all inputs must be positive")
    a = as_mm2 * fy_mpa / (0.85 * fc_mpa * b_mm)
    c = a / beta1(fc_mpa)
    if c >= d_mm:
        raise ValueError("neutral axis beyond effective depth; section over-reinforced")
    epsilon_t = 0.003 * (d_mm - c) / c
    epsilon_ty = fy_mpa / ES_MPA
    if epsilon_t >= 0.005:
        phi = 0.90
    elif epsilon_t <= epsilon_ty:
        phi = 0.65  # tied section, compression-controlled
    else:
        phi = 0.65 + 0.25 * (epsilon_t - epsilon_ty) / (0.005 - epsilon_ty)
    mn = as_mm2 * fy_mpa * (d_mm - a / 2) / 1e6  # N*mm -> kN*m
    return FlexureCapacity(mn, phi, phi * mn, c, epsilon_t, epsilon_t >= 0.005)


@dataclass
class RequiredSteel:
    as_required_mm2: float
    as_min_mm2: float
    rho: float
    rho_balanced: float


def required_steel(mu_knm, b_mm, d_mm, fc_mpa, fy_mpa, phi=0.90):
    """Steel area required for a factored moment Mu (tension-controlled)."""
    if min(mu_knm, b_mm, d_mm, fc_mpa, fy_mpa) <= 0:
        raise ValueError("all inputs must be positive")
    rn = mu_knm * 1e6 / (phi * b_mm * d_mm**2)  # MPa
    term = 1 - 2 * rn / (0.85 * fc_mpa)
    if term < 0:
        raise ValueError("section too small for this moment; increase b, d, or fc")
    rho = 0.85 * fc_mpa / fy_mpa * (1 - math.sqrt(term))
    as_req = rho * b_mm * d_mm
    as_min = min_steel_mm2(fc_mpa, fy_mpa, b_mm, d_mm)
    return RequiredSteel(max(as_req, as_min), as_min, rho, balanced_rho(fc_mpa, fy_mpa))
