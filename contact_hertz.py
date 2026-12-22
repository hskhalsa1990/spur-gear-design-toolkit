"""Hertz line-contact half-width and peak pressure screening.

Uses the same reduced radius / modulus framework as the toolkit's
pitting check, exposed explicitly for design review.
"""
from math import isfinite, sqrt, pi


def line_contact(
    normal_load_n: float,
    face_mm: float,
    reduced_radius_m: float,
    reduced_modulus_pa: float,
) -> dict:
    """Hertz line contact: half-width b and p0."""
    vals = (normal_load_n, face_mm, reduced_radius_m, reduced_modulus_pa)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if min(vals) <= 0:
        raise ValueError("All inputs must be positive")

    w = normal_load_n / (face_mm * 1e-3)  # N/m
    b = sqrt(4 * w * reduced_radius_m / (pi * reduced_modulus_pa))
    p0 = 2 * w / (pi * b)
    return {
        "half_width_mm": float(b * 1e3),
        "peak_pressure_MPa": float(p0 / 1e6),
        "load_per_width_N_m": float(w),
        "reduced_radius_m": float(reduced_radius_m),
    }


def reduced_radius_pitch(
    pitch_dia_pinion_mm: float,
    pitch_dia_gear_mm: float,
    pressure_angle_deg: float = 20.0,
    external: bool = True,
) -> float:
    """Pitch-point reduced radius of curvature (m)."""
    from math import radians, sin

    if min(pitch_dia_pinion_mm, pitch_dia_gear_mm) <= 0:
        raise ValueError("Pitch diameters must be positive")
    phi = radians(pressure_angle_deg)
    rho1 = pitch_dia_pinion_mm * 1e-3 * sin(phi) / 2.0
    rho2 = pitch_dia_gear_mm * 1e-3 * sin(phi) / 2.0
    if external:
        return float(rho1 * rho2 / (rho1 + rho2))
    # Internal: difference
    if rho2 <= rho1:
        raise ValueError("For internal mesh, ring curvature must exceed pinion")
    return float(rho1 * rho2 / (rho2 - rho1))


def reduced_modulus_pa(young_gpa: float = 206.0, poisson: float = 0.3) -> float:
    if young_gpa <= 0 or not (0 < poisson < 0.5):
        raise ValueError("Invalid E or Poisson")
    e = young_gpa * 1e9
    return float(e / (1.0 - poisson ** 2))


def hertz_from_design(
    normal_load_n: float,
    face_mm: float,
    pitch_dia_pinion_mm: float,
    pitch_dia_gear_mm: float,
    young_gpa: float = 206.0,
    pressure_angle_deg: float = 20.0,
) -> dict:
    """Convenience wrapper for a spur/helical pair at the pitch point."""
    R = reduced_radius_pitch(
        pitch_dia_pinion_mm, pitch_dia_gear_mm, pressure_angle_deg
    )
    E_star = reduced_modulus_pa(young_gpa)
    return {
        **line_contact(normal_load_n, face_mm, R, E_star),
        "young_gpa": float(young_gpa),
        "pressure_angle_deg": float(pressure_angle_deg),
        "disclaimer": "Pitch-point line-contact Hertz only. Edge loading and crowning omitted.",
    }
