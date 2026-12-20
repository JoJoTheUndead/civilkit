"""Transportation engineering: horizontal and vertical curves."""
import math


def horizontal_curve(radius_m, deflection_angle_deg):
    """Return dict with tangent length, curve length, long chord, mid-ordinate."""
    if radius_m <= 0 or not 0 < deflection_angle_deg < 180:
        raise ValueError("check inputs")
    delta = math.radians(deflection_angle_deg)
    return {
        "tangent_length_m": radius_m * math.tan(delta / 2),
        "curve_length_m": radius_m * delta,
        "long_chord_m": 2 * radius_m * math.sin(delta / 2),
        "mid_ordinate_m": radius_m * (1 - math.cos(delta / 2)),
        "external_distance_m": radius_m * (1 / math.cos(delta / 2) - 1),
    }


def stopping_sight_distance_m(speed_kmh, perception_reaction_s=2.5,
                             deceleration_m_s2=3.4, grade_percent=0.0):
    """AASHTO stopping sight distance on grade (grade + = upgrade)."""
    if speed_kmh <= 0 or deceleration_m_s2 <= 0:
        raise ValueError("check inputs")
    v = speed_kmh / 3.6
    reaction = v * perception_reaction_s
    effective_decel = deceleration_m_s2 + 9.81 * grade_percent / 100
    if effective_decel <= 0:
        raise ValueError("grade too steep for given deceleration")
    braking = v**2 / (2 * effective_decel)
    return reaction + braking
