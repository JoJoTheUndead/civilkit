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


def plot_diagrams(xs, shear, moment, path=None, title=None):
    """Plot shear-force and bending-moment diagrams with matplotlib.

    Matplotlib is an optional dependency (``pip install civilkit[plot]``);
    it is imported lazily so the rest of civilkit stays dependency-free.
    Returns the matplotlib Figure. If ``path`` is given, the figure is
    also saved there (format inferred from the extension, e.g. .png).
    """
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise ImportError(
            "plot_diagrams needs matplotlib: pip install civilkit[plot]"
        ) from exc
    if not (len(xs) == len(shear) == len(moment)) or len(xs) < 2:
        raise ValueError("xs, shear and moment must have equal length >= 2")

    fig, (ax_v, ax_m) = plt.subplots(2, 1, sharex=True, figsize=(8, 5))
    ax_v.plot(xs, shear, color="#c0392b")
    ax_v.fill_between(xs, shear, 0, color="#c0392b", alpha=0.15)
    ax_v.axhline(0, color="black", linewidth=0.8)
    ax_v.set_ylabel("Shear V (kN)")
    ax_v.grid(True, alpha=0.3)

    ax_m.plot(xs, moment, color="#2471a3")
    ax_m.fill_between(xs, moment, 0, color="#2471a3", alpha=0.15)
    ax_m.axhline(0, color="black", linewidth=0.8)
    ax_m.set_ylabel("Moment M (kN·m)")
    ax_m.set_xlabel("x along beam (m)")
    ax_m.grid(True, alpha=0.3)

    if title:
        fig.suptitle(title)
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=150)
    return fig
