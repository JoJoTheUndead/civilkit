"""Beam analysis formulas for common load cases.

Units are the caller's responsibility, but must be consistent
(e.g. kN, m, kN/m, and E*I in kN*m^2 gives deflection in m).
"""
from dataclasses import dataclass


@dataclass
class BeamResult:
    reaction_left: float
    reaction_right: float
    max_shear: float
    max_moment: float
    max_deflection: float | None = None


def _check_positive(name, value):
    if value <= 0:
        raise ValueError(f"{name} must be positive")


def simply_supported_udl(w, length, ei=None):
    """Simply supported beam, uniformly distributed load w over full span."""
    _check_positive("length", length)
    r = w * length / 2
    deflection = 5 * w * length**4 / (384 * ei) if ei else None
    return BeamResult(r, r, abs(r), w * length**2 / 8, deflection)


def simply_supported_point_load(p, length, ei=None):
    """Simply supported beam, concentrated load p at midspan."""
    _check_positive("length", length)
    deflection = p * length**3 / (48 * ei) if ei else None
    return BeamResult(p / 2, p / 2, abs(p / 2), p * length / 4, deflection)


def cantilever_point_load(p, length, ei=None):
    """Cantilever beam, concentrated load p at the free end.

    Reactions are reported at the fixed support (left); right is 0.
    """
    _check_positive("length", length)
    deflection = p * length**3 / (3 * ei) if ei else None
    return BeamResult(p, 0.0, abs(p), p * length, deflection)


def cantilever_udl(w, length, ei=None):
    """Cantilever beam, uniformly distributed load w over full length."""
    _check_positive("length", length)
    deflection = w * length**4 / (8 * ei) if ei else None
    return BeamResult(w * length, 0.0, abs(w * length), w * length**2 / 2, deflection)
