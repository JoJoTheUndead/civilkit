"""CivilKit: small, tested civil-engineering calculation helpers.

For education and preliminary estimates. Always verify designs
against the governing code and a licensed engineer.
"""
from . import beams, concrete, design, diagrams, estimating, footings, geotech, hydraulics, loads, rebar, sections, soil, surveying, transportation, units

__version__ = "0.9.0"
__all__ = ["beams", "concrete", "design", "diagrams", "estimating", "footings", "geotech", "hydraulics", "loads", "rebar", "retaining", "sections", "soil", "surveying", "transportation", "units", "__version__"]
