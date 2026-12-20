"""Nominal concrete mix proportions and material quantity estimates.

Nominal mixes (cement : sand : coarse aggregate, by volume) commonly
used for small works. For structural concrete, use a designed mix
per ACI 211 / local code instead.
"""
from dataclasses import dataclass

NOMINAL_MIXES = {
    "M5": (1, 5, 10),
    "M7.5": (1, 4, 8),
    "M10": (1, 3, 6),
    "M15": (1, 2, 4),
    "M20": (1, 1.5, 3),
    "M25": (1, 1, 2),
}

DRY_VOLUME_FACTOR = 1.54  # wet -> dry volume conversion
CEMENT_DENSITY_KG_M3 = 1440
CEMENT_BAG_KG = 50


@dataclass
class MixQuantities:
    grade: str
    wet_volume_m3: float
    cement_bags: float
    cement_kg: float
    sand_m3: float
    aggregate_m3: float


def nominal_mix_quantities(grade, wet_volume_m3):
    """Estimate material quantities for a nominal mix grade."""
    grade = grade.upper()
    if grade not in NOMINAL_MIXES:
        raise ValueError(f"unknown grade {grade}; choose from {sorted(NOMINAL_MIXES)}")
    if wet_volume_m3 <= 0:
        raise ValueError("wet_volume_m3 must be positive")
    cement, sand, aggregate = NOMINAL_MIXES[grade]
    total_parts = cement + sand + aggregate
    dry_volume = wet_volume_m3 * DRY_VOLUME_FACTOR
    cement_volume = dry_volume * cement / total_parts
    cement_kg = cement_volume * CEMENT_DENSITY_KG_M3
    return MixQuantities(
        grade=grade,
        wet_volume_m3=wet_volume_m3,
        cement_bags=cement_kg / CEMENT_BAG_KG,
        cement_kg=cement_kg,
        sand_m3=dry_volume * sand / total_parts,
        aggregate_m3=dry_volume * aggregate / total_parts,
    )
