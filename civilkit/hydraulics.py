"""Open-channel hydraulics helpers (Manning equation, SI units)."""


def manning_velocity(n, hydraulic_radius_m, slope):
    """Mean velocity V = (1/n) * R^(2/3) * S^(1/2), in m/s."""
    if min(n, hydraulic_radius_m, slope) <= 0:
        raise ValueError("all inputs must be positive")
    return (1 / n) * hydraulic_radius_m ** (2 / 3) * slope**0.5


def rectangular_channel_flow(width_m, depth_m, slope, n=0.013):
    """Discharge Q (m3/s) in a rectangular channel; default n = finished concrete."""
    if min(width_m, depth_m, slope, n) <= 0:
        raise ValueError("all inputs must be positive")
    area = width_m * depth_m
    wetted_perimeter = width_m + 2 * depth_m
    hydraulic_radius = area / wetted_perimeter
    return area * manning_velocity(n, hydraulic_radius, slope)
