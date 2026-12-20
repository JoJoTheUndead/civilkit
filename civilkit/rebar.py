"""Reinforcing steel helpers."""
import math

STEEL_DENSITY_KG_M3 = 7850


def bar_area_mm2(diameter_mm):
    """Cross-sectional area of one bar, in mm^2."""
    if diameter_mm <= 0:
        raise ValueError("diameter_mm must be positive")
    return math.pi * diameter_mm**2 / 4


def bar_weight_kg_per_m(diameter_mm):
    """Unit weight of a reinforcing bar, in kg/m (d^2/162.2 rule)."""
    if diameter_mm <= 0:
        raise ValueError("diameter_mm must be positive")
    return diameter_mm**2 / 162.2


def bars_required(required_area_mm2, diameter_mm):
    """Number of bars of a given diameter to provide a required area."""
    if required_area_mm2 <= 0:
        raise ValueError("required_area_mm2 must be positive")
    return math.ceil(required_area_mm2 / bar_area_mm2(diameter_mm))


def spacing_mm(bar_diameter_mm, area_per_m_mm2):
    """Centre-to-centre spacing (mm) to provide an area per metre width."""
    if area_per_m_mm2 <= 0:
        raise ValueError("area_per_m_mm2 must be positive")
    return bar_area_mm2(bar_diameter_mm) * 1000 / area_per_m_mm2
