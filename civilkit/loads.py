"""ASCE 7 strength (LRFD) load combinations.

Simplified set covering D, L, Lr, W, E. All loads in the same units;
signs matter for W/E (uplift/overturning checks).
"""


def lrfd_combinations(dead=0.0, live=0.0, roof_live=0.0, wind=0.0, seismic=0.0):
    """Return dict of factored load for each ASCE 7 combination."""
    d, l, lr, w, e = dead, live, roof_live, wind, seismic
    return {
        "1.4D": 1.4 * d,
        "1.2D+1.6L+0.5Lr": 1.2 * d + 1.6 * l + 0.5 * lr,
        "1.2D+1.6Lr+L": 1.2 * d + 1.6 * lr + l,
        "1.2D+1.6Lr+0.5W": 1.2 * d + 1.6 * lr + 0.5 * w,
        "1.2D+1.0W+L+0.5Lr": 1.2 * d + w + l + 0.5 * lr,
        "1.2D+1.0E+L": 1.2 * d + e + l,
        "0.9D+1.0W": 0.9 * d + w,
        "0.9D+1.0E": 0.9 * d + e,
    }


def governing_combination(**loads):
    """Return (combination_name, factored_load) with max absolute value."""
    combos = lrfd_combinations(**loads)
    name = max(combos, key=lambda k: abs(combos[k]))
    return name, combos[name]
