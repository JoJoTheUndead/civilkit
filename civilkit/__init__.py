"""CivilKit: small, tested civil-engineering calculation helpers.

For education and preliminary estimates. Always verify designs
against the governing code and a licensed engineer.
"""
from . import beams, concrete, design, footings, rebar, sections, soil, units

__version__ = "0.2.0"
__all__ = ["beams", "concrete", "design", "footings", "rebar", "sections", "soil", "units", "__version__"]
