"""Cross-section properties for common shapes."""
import math
from dataclasses import dataclass


@dataclass
class SectionProperties:
    area: float
    moment_of_inertia: float
    section_modulus: float


def rectangle(width, height):
    """Solid rectangle; inertia about the horizontal centroidal axis."""
    if width <= 0 or height <= 0:
        raise ValueError("width and height must be positive")
    area = width * height
    inertia = width * height**3 / 12
    return SectionProperties(area, inertia, inertia / (height / 2))


def circle(diameter):
    """Solid circle; inertia about a centroidal diameter."""
    if diameter <= 0:
        raise ValueError("diameter must be positive")
    r = diameter / 2
    area = math.pi * r**2
    inertia = math.pi * r**4 / 4
    return SectionProperties(area, inertia, inertia / r)


def hollow_rectangle(outer_width, outer_height, thickness):
    """Rectangular tube with uniform wall thickness."""
    if min(outer_width, outer_height, thickness) <= 0:
        raise ValueError("dimensions must be positive")
    inner_w = outer_width - 2 * thickness
    inner_h = outer_height - 2 * thickness
    if inner_w <= 0 or inner_h <= 0:
        raise ValueError("thickness too large for outer dimensions")
    outer = rectangle(outer_width, outer_height)
    inner = rectangle(inner_w, inner_h)
    area = outer.area - inner.area
    inertia = outer.moment_of_inertia - inner.moment_of_inertia
    return SectionProperties(area, inertia, inertia / (outer_height / 2))
