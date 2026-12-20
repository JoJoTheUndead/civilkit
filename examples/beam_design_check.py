"""Worked example: check a simply supported beam under UDL."""
from civilkit import beams, sections

# 300 x 600 mm concrete beam, 6 m span, 25 kN/m total UDL
w, span = 25.0, 6.0  # kN/m, m
result = beams.simply_supported_udl(w, span)
print(f"Max moment: {result.max_moment:.1f} kN*m")
print(f"Max shear:  {result.max_shear:.1f} kN")

section = sections.rectangle(0.3, 0.6)
print(f"Section modulus: {section.section_modulus * 1e6:.0f} x10^3 mm3")
