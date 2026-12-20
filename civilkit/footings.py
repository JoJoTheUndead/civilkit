"""Isolated footing sizing helpers.

Service loads in kN, allowable bearing pressure in kPa (kN/m2),
dimensions in m unless noted. Preliminary sizing only.
"""
import math
from dataclasses import dataclass


@dataclass
class SquareFooting:
    side_m: float
    area_m2: float
    service_pressure_kpa: float
    factored_pressure_kpa: float | None


def size_square_footing(service_load_kn, allowable_kpa, factored_load_kn=None,
                        round_up_to_m=0.05):
    """Size a square isolated footing from allowable bearing pressure."""
    if service_load_kn <= 0 or allowable_kpa <= 0:
        raise ValueError("load and allowable pressure must be positive")
    required_area = service_load_kn / allowable_kpa
    side = math.ceil(math.sqrt(required_area) / round_up_to_m) * round_up_to_m
    area = side**2
    factored = factored_load_kn / area if factored_load_kn else None
    return SquareFooting(round(side, 3), area, service_load_kn / area, factored)


def moment_at_column_face(factored_pressure_kpa, footing_side_m, column_side_m):
    """Factored moment per metre width at the column face, kN*m/m."""
    if min(factored_pressure_kpa, footing_side_m, column_side_m) <= 0:
        raise ValueError("all inputs must be positive")
    cantilever = (footing_side_m - column_side_m) / 2
    if cantilever <= 0:
        raise ValueError("footing must be wider than the column")
    return factored_pressure_kpa * cantilever**2 / 2
