"""Unit conversions commonly needed in civil engineering practice."""

CONVERSIONS = {
    # length -> metres
    "mm": ("m", 0.001),
    "cm": ("m", 0.01),
    "ft": ("m", 0.3048),
    "in": ("m", 0.0254),
    # force -> kN
    "N": ("kN", 0.001),
    "kip": ("kN", 4.4482216152605),
    "kgf": ("kN", 0.00980665),
    # pressure/stress -> MPa
    "psi": ("MPa", 0.006894757),
    "ksi": ("MPa", 6.894757),
    "kg/cm2": ("MPa", 0.0980665),
}


def convert(value, from_unit):
    """Convert a value to its SI counterpart; returns (value, unit)."""
    if from_unit not in CONVERSIONS:
        raise ValueError(f"unsupported unit {from_unit!r}; supported: {sorted(CONVERSIONS)}")
    to_unit, factor = CONVERSIONS[from_unit]
    return value * factor, to_unit
