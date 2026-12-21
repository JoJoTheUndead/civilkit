"""Quantity estimating: earthwork volumes and material take-off."""


def earthwork_average_end_area(area1_m2, area2_m2, distance_m):
    """Volume between two cross-sections, average end area method."""
    if min(area1_m2, area2_m2, distance_m) < 0:
        raise ValueError("inputs must be non-negative")
    return (area1_m2 + area2_m2) / 2 * distance_m


def earthwork_prismoidal(area1_m2, area_mid_m2, area2_m2, distance_m):
    """Prismoidal volume: V = L/6 * (A1 + 4Am + A2)."""
    if min(area1_m2, area_mid_m2, area2_m2, distance_m) < 0:
        raise ValueError("inputs must be non-negative")
    return distance_m / 6 * (area1_m2 + 4 * area_mid_m2 + area2_m2)


def bricks_required(wall_length_m, wall_height_m, wall_thickness_m,
                    brick=(0.2, 0.1, 0.05), mortar_joint_m=0.01, waste_factor=1.05):
    """Estimate brick count for a wall (brick dims in m, with mortar joints)."""
    if min(wall_length_m, wall_height_m, wall_thickness_m) <= 0:
        raise ValueError("dimensions must be positive")
    bl, bh, bt = brick
    brick_with_mortar = (bl + mortar_joint_m) * (bh + mortar_joint_m) * bt
    wall_volume = wall_length_m * wall_height_m * wall_thickness_m
    return wall_volume / brick_with_mortar * waste_factor
