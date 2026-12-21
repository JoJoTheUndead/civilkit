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


def hazen_williams_headloss_m(length_m, flow_m3_s, diameter_m, c_factor=130):
    """Hazen-Williams friction head loss in a full pipe (SI).

    hf = 10.67 * L * Q^1.852 / (C^1.852 * d^4.87)
    C ~ 130 for new ductile iron / PVC.
    """
    if min(length_m, flow_m3_s, diameter_m, c_factor) <= 0:
        raise ValueError("all inputs must be positive")
    return 10.67 * length_m * flow_m3_s**1.852 / (c_factor**1.852 * diameter_m**4.87)


def pipe_velocity_m_s(flow_m3_s, diameter_m):
    import math
    if min(flow_m3_s, diameter_m) <= 0:
        raise ValueError("all inputs must be positive")
    return flow_m3_s / (math.pi * diameter_m**2 / 4)
