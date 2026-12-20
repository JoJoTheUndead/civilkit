"""Shear-force and bending-moment diagram data (no plotting dependency).

Returns (x, shear, moment) sample lists you can plot with matplotlib
or export to a spreadsheet. Consistent units, e.g. kN and m.
"""


def simply_supported_udl(w, length, points=21):
    """V(x) = w(L/2 - x); M(x) = w*x*(L - x)/2."""
    if length <= 0 or points < 2:
        raise ValueError("length must be positive and points >= 2")
    xs = [length * i / (points - 1) for i in range(points)]
    shear = [w * (length / 2 - x) for x in xs]
    moment = [w * x * (length - x) / 2 for x in xs]
    return xs, shear, moment


def simply_supported_point_load(p, length, points=21):
    """Central point load: constant shear magnitude P/2, triangular moment."""
    if length <= 0 or points < 2:
        raise ValueError("length must be positive and points >= 2")
    xs = [length * i / (points - 1) for i in range(points)]
    shear = [p / 2 if x < length / 2 else -p / 2 for x in xs]
    moment = [p * min(x, length - x) / 2 for x in xs]
    return xs, shear, moment


def ascii_diagram(values, width=40):
    """Render a tiny horizontal bar diagram as text (for terminals/logs)."""
    peak = max(abs(v) for v in values) or 1.0
    lines = []
    for v in values:
        bars = int(abs(v) / peak * width)
        lines.append(f"{v:9.2f} |" + "#" * bars)
    return "\n".join(lines)
