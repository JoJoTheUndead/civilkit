"""Surveying helpers: bearings, azimuths, and traverse coordinates."""
import math


def azimuth_to_bearing(azimuth_deg):
    """Convert azimuth (0-360 from north, clockwise) to quadrant bearing text."""
    az = azimuth_deg % 360
    if az == 0:
        return "N"
    if az == 90:
        return "E"
    if az == 180:
        return "S"
    if az == 270:
        return "W"
    if az < 90:
        return f"N {az:g} E"
    if az < 180:
        return f"S {180 - az:g} E"
    if az < 270:
        return f"S {az - 180:g} W"
    return f"N {360 - az:g} W"


def next_point(easting, northing, distance_m, azimuth_deg):
    """Coordinates of the next traverse point from distance + azimuth."""
    if distance_m < 0:
        raise ValueError("distance_m must be non-negative")
    az = math.radians(azimuth_deg)
    return (easting + distance_m * math.sin(az),
            northing + distance_m * math.cos(az))


def latitude_departure(distance_m, azimuth_deg):
    """(latitude, departure) = (northing change, easting change)."""
    az = math.radians(azimuth_deg)
    return distance_m * math.cos(az), distance_m * math.sin(az)


def slope_distance_to_horizontal(slope_distance_m, slope_angle_deg):
    return slope_distance_m * math.cos(math.radians(slope_angle_deg))
