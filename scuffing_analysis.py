"""Scuffing (scoring) risk screening using a Blok flash-temperature proxy.

These are first-pass engineering estimates only. They are not a full
ISO 14635 / AGMA 925 calculation and do not replace measured oil film
or validated scuffing limits for the lubricant and materials in use.
"""
from math import isfinite, sqrt, pi


def blok_flash_temperature(
    tangential_velocity_m_s: float,
    normal_load_N: float,
    face_width_mm: float,
    reduced_radius_m: float,
    reduced_modulus_pa: float,
    friction_coeff: float = 0.06,
    thermal_effusivity: float = 1.4e4,
) -> dict:
    """Estimate maximum flash temperature rise (K) with a Blok line-contact form.

    thermal_effusivity default ~ steel (sqrt(k*rho*c) in SI units).
    Returns flash rise and contact half-width.
    """
    vals = (
        tangential_velocity_m_s,
        normal_load_N,
        face_width_mm,
        reduced_radius_m,
        reduced_modulus_pa,
        friction_coeff,
        thermal_effusivity,
    )
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if min(vals) <= 0:
        raise ValueError("All inputs must be positive")

    w = normal_load_N / (face_width_mm * 1e-3)  # N/m
    # Hertz half-width for line contact
    b_h = sqrt(4 * w * reduced_radius_m / (pi * reduced_modulus_pa))
    # Sliding speed approximation: for spur at pitch ~ small; use entrainment scale
    # Conservative: take sliding ~ 0.3 * tangential for screening away from pitch
    v_slide = 0.3 * tangential_velocity_m_s
    # Blok flash temperature (K)
    # ΔT_f ≈ 1.11 * μ * w * |v_s| / (b * √(2π) * β * √v_e)  simplified
    # Use common engineering form: ΔT ≈ 0.62 * μ * w^{0.75} * |Vs|^{0.5} / (b^{0.5} * β)
    # Prefer the classic Blok:
    # ΔT_max = 0.83 * μ * Fn' * |Vs| / (b * (√(β1*v1) + √(β2*v2)))
    # With equal bodies and ve ≈ vtang/2:
    beta = thermal_effusivity
    ve = max(tangential_velocity_m_s * 0.5, 1e-6)
    flash_k = (
        0.83
        * friction_coeff
        * w
        * v_slide
        / (b_h * (2.0 * sqrt(beta * ve)))
    )
    return {
        "flash_temp_rise_K": float(flash_k),
        "hertz_half_width_mm": float(b_h * 1e3),
        "sliding_speed_m_s": float(v_slide),
        "load_per_width_N_m": float(w),
        "screening_note": "Blok proxy only; real flash depends on exact contact path and oil cooling.",
    }


def scuffing_assessment(
    bulk_temp_c: float,
    flash_rise_k: float,
    oil_scuffing_limit_c: float = 180.0,
    warning_margin_c: float = 30.0,
) -> dict:
    """Combine bulk + flash temperature against a user-set scuffing limit."""
    vals = (bulk_temp_c, flash_rise_k, oil_scuffing_limit_c, warning_margin_c)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if flash_rise_k < 0 or oil_scuffing_limit_c <= 0 or warning_margin_c < 0:
        raise ValueError("Invalid temperature or limit values")

    contact_temp_c = float(bulk_temp_c) + float(flash_rise_k)
    limit = float(oil_scuffing_limit_c)
    margin = limit - contact_temp_c
    if contact_temp_c >= limit:
        status = "scuffing_risk_high"
    elif contact_temp_c >= limit - warning_margin_c:
        status = "scuffing_risk_elevated"
    else:
        status = "screening_ok"
    return {
        "bulk_temp_c": float(bulk_temp_c),
        "flash_rise_K": float(flash_rise_k),
        "contact_temp_c": contact_temp_c,
        "scuffing_limit_c": limit,
        "margin_c": margin,
        "status": status,
        "disclaimer": "Screening estimate only. Confirm with ISO 14635 / lubricant data and application tests.",
    }


def scuffing_from_design(
    velocity_m_s: float,
    normal_load_N: float,
    face_mm: float,
    pitch_dia_pinion_mm: float,
    pitch_dia_gear_mm: float,
    pressure_angle_deg: float = 20.0,
    young_gpa: float = 206.0,
    poisson: float = 0.3,
    bulk_temp_c: float = 70.0,
    friction_coeff: float = 0.06,
    oil_scuffing_limit_c: float = 180.0,
) -> dict:
    """Convenience wrapper: geometry + loads → flash + assessment."""
    from math import radians, sin

    if min(velocity_m_s, normal_load_N, face_mm, pitch_dia_pinion_mm, pitch_dia_gear_mm, young_gpa) <= 0:
        raise ValueError("Positive geometry and load inputs required")
    phi = radians(pressure_angle_deg)
    rho1 = pitch_dia_pinion_mm * 1e-3 * sin(phi) / 2
    rho2 = pitch_dia_gear_mm * 1e-3 * sin(phi) / 2
    R = rho1 * rho2 / (rho1 + rho2)
    Ep = young_gpa * 1e9 / (1 - poisson ** 2)
    flash = blok_flash_temperature(
        velocity_m_s, normal_load_N, face_mm, R, Ep, friction_coeff=friction_coeff
    )
    assess = scuffing_assessment(bulk_temp_c, flash["flash_temp_rise_K"], oil_scuffing_limit_c)
    return {**flash, **assess}
