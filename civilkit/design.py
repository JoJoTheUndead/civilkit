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


@dataclass
class DoublyReinforcedCapacity:
    mn_knm: float
    phi: float
    phi_mn_knm: float
    neutral_axis_mm: float
    epsilon_t: float
    compression_steel_stress_mpa: float
    compression_steel_yielded: bool


def doubly_reinforced_capacity(as_mm2, as_comp_mm2, b_mm, d_mm, d_comp_mm,
                               fc_mpa, fy_mpa):
    """ACI 318 moment capacity of a doubly reinforced rectangular section.

    as_comp_mm2 is compression steel at depth d_comp_mm from the
    compression face. Displaced concrete at the compression steel is
    neglected. Equilibrium is solved for the neutral axis by bisection.
    """
    if min(as_mm2, as_comp_mm2, b_mm, d_mm, d_comp_mm, fc_mpa, fy_mpa) <= 0:
        raise ValueError("all inputs must be positive")
    if d_comp_mm >= d_mm:
        raise ValueError("d_comp_mm must be less than d_mm")
    b1 = beta1(fc_mpa)

    def steel_stress(strain):
        return max(-fy_mpa, min(fy_mpa, ES_MPA * strain))

    def residual(c):
        cc = 0.85 * fc_mpa * b_mm * b1 * c
        fs_comp = steel_stress(0.003 * (c - d_comp_mm) / c)
        cs = as_comp_mm2 * fs_comp
        fs_tens = steel_stress(0.003 * (d_mm - c) / c)
        t = as_mm2 * fs_tens
        return cc + cs - t

    lo, hi = 1e-6, 10 * d_mm
    if residual(lo) > 0 or residual(hi) < 0:
        raise ValueError("could not bracket neutral axis")
    for _ in range(200):
        mid = (lo + hi) / 2
        if residual(mid) < 0:
            lo = mid
        else:
            hi = mid
    c = (lo + hi) / 2
    a = b1 * c
    cc = 0.85 * fc_mpa * b_mm * a
    fs_comp = steel_stress(0.003 * (c - d_comp_mm) / c)
    cs = as_comp_mm2 * fs_comp
    epsilon_t = 0.003 * (d_mm - c) / c
    epsilon_ty = fy_mpa / ES_MPA
    if epsilon_t >= 0.005:
        phi = 0.90
    elif epsilon_t <= epsilon_ty:
        phi = 0.65
    else:
        phi = 0.65 + 0.25 * (epsilon_t - epsilon_ty) / (0.005 - epsilon_ty)
    mn = (cc * (d_mm - a / 2) + cs * (d_mm - d_comp_mm)) / 1e6  # kN*m
    return DoublyReinforcedCapacity(
        mn, phi, phi * mn, c, epsilon_t, fs_comp,
        abs(fs_comp) >= fy_mpa - 1e-9)


@dataclass
class DoublyReinforcedSteel:
    as_tension_mm2: float
    as_compression_mm2: float
    singly_reinforced_sufficient: bool
    compression_steel_yielded: bool


def doubly_reinforced_steel(mu_knm, b_mm, d_mm, d_comp_mm, fc_mpa, fy_mpa,
                            phi=0.90):
    """Steel required for Mu, adding compression steel beyond the
    tension-controlled (epsilon_t = 0.005) singly reinforced limit."""
    if min(mu_knm, b_mm, d_mm, d_comp_mm, fc_mpa, fy_mpa) <= 0:
        raise ValueError("all inputs must be positive")
    if d_comp_mm >= d_mm:
        raise ValueError("d_comp_mm must be less than d_mm")
    # Tension-controlled limit: c = 0.375 d
    c_lim = 0.375 * d_mm
    a_lim = beta1(fc_mpa) * c_lim
    cc = 0.85 * fc_mpa * b_mm * a_lim
    mn_lim = cc * (d_mm - a_lim / 2) / 1e6
    if mu_knm <= phi * mn_lim:
        req = required_steel(mu_knm, b_mm, d_mm, fc_mpa, fy_mpa, phi)
        return DoublyReinforcedSteel(req.as_required_mm2, 0.0, True, False)
    as1 = cc / fy_mpa
    mn2 = mu_knm / phi - mn_lim
    fs_comp = min(fy_mpa, ES_MPA * 0.003 * (c_lim - d_comp_mm) / c_lim)
    if fs_comp <= 0:
        raise ValueError("compression steel too deep to help; reduce d_comp_mm")
    as_comp = mn2 * 1e6 / (fs_comp * (d_mm - d_comp_mm))
    as2 = mn2 * 1e6 / (fy_mpa * (d_mm - d_comp_mm))
    return DoublyReinforcedSteel(as1 + as2, as_comp, False,
                                 fs_comp >= fy_mpa - 1e-9)


@dataclass
class InteractionPoint:
    neutral_axis_mm: float | None  # None for pure compression/tension
    pn_kn: float
    mn_knm: float
    phi: float
    phi_pn_kn: float
    phi_mn_knm: float


def column_pm_interaction(b_mm, h_mm, as_comp_mm2, as_tens_mm2, d_comp_mm,
                          fc_mpa, fy_mpa, spiral=False, points=25):
    """ACI 318 P-M interaction diagram data for a rectangular column.

    Steel is lumped in two layers: as_comp_mm2 at d_comp_mm from the
    compression face and as_tens_mm2 at h_mm - d_comp_mm. Returns points
    from the phi*Pn,max cap through pure tension, moments about the
    section centroid. Tied columns unless spiral=True.
    """
    if min(b_mm, h_mm, as_comp_mm2, as_tens_mm2, d_comp_mm,
           fc_mpa, fy_mpa) <= 0:
        raise ValueError("all inputs must be positive")
    if d_comp_mm >= h_mm / 2:
        raise ValueError("d_comp_mm must be less than h_mm / 2")
    d_mm = h_mm - d_comp_mm
    b1 = beta1(fc_mpa)
    ag = b_mm * h_mm
    ast = as_comp_mm2 + as_tens_mm2
    po = (0.85 * fc_mpa * (ag - ast) + fy_mpa * ast) / 1000  # kN
    phi_comp = 0.75 if spiral else 0.65
    pn_max = (0.85 if spiral else 0.80) * po

    def phi_from_epsilon_t(epsilon_t):
        epsilon_ty = fy_mpa / ES_MPA
        if epsilon_t >= 0.005:
            return 0.90
        if epsilon_t <= epsilon_ty:
            return phi_comp
        return phi_comp + (0.90 - phi_comp) * (
            epsilon_t - epsilon_ty) / (0.005 - epsilon_ty)

    def steel_force(as_mm2, strain):
        stress = max(-fy_mpa, min(fy_mpa, ES_MPA * strain))
        return as_mm2 * stress / 1000  # kN, compression positive

    results = [InteractionPoint(None, pn_max, 0.0, phi_comp,
                                phi_comp * pn_max, 0.0)]
    # Neutral axis depths from deep (compression) to shallow (tension)
    c_values = [h_mm * f for f in
                (3.0, 2.0, 1.5, 1.2, 1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.45,
                 0.4, 0.375, 0.35, 0.3, 0.25, 0.2, 0.15, 0.1)]
    for c in c_values[:max(1, points)]:
        a = min(b1 * c, h_mm)
        cc = 0.85 * fc_mpa * b_mm * a / 1000  # kN
        f_comp = steel_force(as_comp_mm2, 0.003 * (c - d_comp_mm) / c)
        f_tens = steel_force(as_tens_mm2, 0.003 * (c - d_mm) / c)
        pn = cc + f_comp + f_tens
        mn = (cc * (h_mm / 2 - a / 2)
              + f_comp * (h_mm / 2 - d_comp_mm)
              - f_tens * (d_mm - h_mm / 2)) / 1000  # kN*m
        epsilon_t = 0.003 * (d_mm - c) / c
        phi = phi_from_epsilon_t(epsilon_t)
        phi_pn = min(phi * pn, phi_comp * pn_max)
        results.append(InteractionPoint(c, pn, abs(mn), phi,
                                        phi_pn, phi * abs(mn)))
    pt = -ast * fy_mpa / 1000  # pure tension, kN
    results.append(InteractionPoint(None, pt, 0.0, 0.90, 0.90 * pt, 0.0))
    return results
