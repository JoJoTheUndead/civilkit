"""CivilKit: small, tested civil-engineering calculation helpers.

For education and preliminary estimates. Always verify designs
against the governing code and a licensed engineer.
"""
from . import beams, concrete, design, diagrams, footings, hydraulics, loads, rebar, sections, soil, surveying, units

__version__ = "0.4.0"
__all__ = ["beams", "concrete", "design", "diagrams", "footings", "hydraulics", "loads", "rebar", "sections", "soil", "surveying", "units", "__version__"]
