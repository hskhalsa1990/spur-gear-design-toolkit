"""Adhesive / abrasive wear screening for gear flanks.

Uses a simplified Archard-type model with specific sliding from the
mesh path. Screening only — calibrated wear coefficients and measured
oil film are required for quantitative life prediction.
"""
from math import isfinite, pi


def archard_wear_volume_mm3(
    normal_load_N: float,
    sliding_distance_m: float,
    hardness_hv: float,
    wear_coeff_k: float = 1e-6,
) -> float:
    """Archard wear volume V = k * W * S / H (H in MPa approx from HV)."""
    vals = (normal_load_N, sliding_distance_m, hardness_hv, wear_coeff_k)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if min(normal_load_N, sliding_distance_m, hardness_hv) <= 0 or wear_coeff_k <= 0:
        raise ValueError("Load, distance, hardness and k must be positive")
    # HV ≈ MPa for steel order-of-magnitude (1 HV ≈ 9.81 MPa; use 10 for screening)
    hardness_mpa = hardness_hv * 10.0
    vol_m3 = wear_coeff_k * normal_load_N * sliding_distance_m / hardness_mpa
    return float(vol_m3 * 1e9)  # mm³


def specific_wear_rate(
    wear_volume_mm3: float,
    normal_load_N: float,
    sliding_distance_m: float,
) -> float:
    """mm³/(N·m) — common engineering specific wear rate."""
    if not all(isfinite(float(v)) for v in (wear_volume_mm3, normal_load_N, sliding_distance_m)):
        raise ValueError("Inputs must be finite")
    if normal_load_N <= 0 or sliding_distance_m <= 0:
        raise ValueError("Load and distance must be positive")
    return float(wear_volume_mm3 / (normal_load_N * sliding_distance_m))


def sliding_distance_per_hour_m(
    pitch_line_velocity_m_s: float,
    specific_sliding: float = 0.25,
) -> float:
    """Approximate sliding distance per operating hour from pitch velocity × sliding ratio."""
    if not isfinite(pitch_line_velocity_m_s) or not isfinite(specific_sliding):
        raise ValueError("Inputs must be finite")
    if pitch_line_velocity_m_s <= 0 or specific_sliding < 0:
        raise ValueError("Velocity must be positive; sliding ratio non-negative")
    return float(pitch_line_velocity_m_s * specific_sliding * 3600.0)


def wear_assessment(
    wear_depth_um_per_1000h: float,
    warning_um: float = 10.0,
    limit_um: float = 25.0,
) -> dict:
    """Status from estimated wear depth per 1000 h."""
    vals = (wear_depth_um_per_1000h, warning_um, limit_um)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if warning_um <= 0 or limit_um <= warning_um:
        raise ValueError("Limits must be positive and limit > warning")
    if wear_depth_um_per_1000h >= limit_um:
        status = "wear_limit_exceeded"
    elif wear_depth_um_per_1000h >= warning_um:
        status = "wear_elevated"
    else:
        status = "screening_ok"
    return {
        "wear_depth_um_per_1000h": float(wear_depth_um_per_1000h),
        "warning_um": float(warning_um),
        "limit_um": float(limit_um),
        "status": status,
        "disclaimer": "Archard screening only. Calibrate k and hardness for the lubricant/material pair.",
    }


def wear_from_design(
    normal_load_N: float,
    pitch_line_velocity_m_s: float,
    face_width_mm: float,
    hardness_hv: float = 300.0,
    wear_coeff_k: float = 5e-7,
    specific_sliding: float = 0.25,
    hours: float = 1000.0,
) -> dict:
    """Estimate wear volume and average depth over a service interval."""
    if face_width_mm <= 0 or hours <= 0:
        raise ValueError("Face width and hours must be positive")
    dist = sliding_distance_per_hour_m(pitch_line_velocity_m_s, specific_sliding) * (hours / 1000.0) * 1000.0 / 1000.0
    # distance for `hours`
    dist_h = sliding_distance_per_hour_m(pitch_line_velocity_m_s, specific_sliding) * hours
    vol = archard_wear_volume_mm3(normal_load_N, dist_h, hardness_hv, wear_coeff_k)
    # Spread over active face band ≈ face × 0.7 module path length proxy → use face × 1 mm strip
    area_mm2 = face_width_mm * 1.0  # conservative thin band
    depth_um = (vol / area_mm2) * 1000.0  # mm → µm
    rate = specific_wear_rate(vol, normal_load_N, dist_h)
    assess = wear_assessment(depth_um * (1000.0 / hours))
    return {
        "sliding_distance_m": float(dist_h),
        "wear_volume_mm3": float(vol),
        "wear_depth_um": float(depth_um),
        "specific_wear_mm3_per_Nm": float(rate),
        "hours": float(hours),
        **assess,
    }
