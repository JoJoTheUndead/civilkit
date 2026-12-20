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


@dataclass
class ShearDesign:
    vc_kn: float
    phi_vc_kn: float
    vs_required_kn: float
    stirrup_spacing_mm: float | None
    max_spacing_mm: float
    shear_reinforcement_required: bool


def shear_design(vu_kn, b_mm, d_mm, fc_mpa, fy_mpa, av_mm2, lambda_factor=1.0):
    """ACI 318 one-way shear: Vc, required Vs, and stirrup spacing.

    av_mm2 is the area of stirrup legs within spacing s (e.g. 2-legged
    10 mm stirrup = 157 mm2). phi = 0.75 for shear.
    """
    if min(vu_kn, b_mm, d_mm, fc_mpa, fy_mpa, av_mm2) <= 0:
        raise ValueError("all inputs must be positive")
    phi = 0.75
    vc = 0.17 * lambda_factor * math.sqrt(fc_mpa) * b_mm * d_mm / 1000  # kN
    vs_required = max(0.0, vu_kn / phi - vc)
    # Maximum spacing (ACI 318 Table 9.7.6.2.2)
    if vs_required * 1000 <= 0.33 * math.sqrt(fc_mpa) * b_mm * d_mm:
        max_spacing = min(d_mm / 2, 600)
    else:
        max_spacing = min(d_mm / 4, 300)
    if vu_kn <= phi * vc / 2:
        return ShearDesign(vc, phi * vc, 0.0, None, max_spacing, False)
    if vs_required > 0:
        spacing = av_mm2 * fy_mpa * d_mm / (vs_required * 1000)
    else:
        # Minimum shear reinforcement governs: Av/s = max(0.062*sqrt(fc), 0.35)*b/fy
        min_av_per_s = max(0.062 * math.sqrt(fc_mpa), 0.35) * b_mm / fy_mpa
        spacing = av_mm2 / min_av_per_s
    return ShearDesign(vc, phi * vc, vs_required, min(spacing, max_spacing),
                       max_spacing, True)


@dataclass
class ColumnCapacity:
    po_kn: float
    phi_pn_max_kn: float
    steel_ratio: float


def short_column_capacity(ag_mm2, ast_mm2, fc_mpa, fy_mpa, spiral=False):
    """ACI 318 maximum design axial strength of a short tied/spiral column.

    Po = 0.85 fc' (Ag - Ast) + fy Ast
    phi*Pn,max = 0.80*0.65*Po (tied) or 0.85*0.75*Po (spiral)
    """
    if min(ag_mm2, ast_mm2, fc_mpa, fy_mpa) <= 0 or ast_mm2 >= ag_mm2:
        raise ValueError("check section inputs")
    po = (0.85 * fc_mpa * (ag_mm2 - ast_mm2) + fy_mpa * ast_mm2) / 1000  # kN
    factor = 0.85 * 0.75 if spiral else 0.80 * 0.65
    return ColumnCapacity(po, factor * po, ast_mm2 / ag_mm2)
