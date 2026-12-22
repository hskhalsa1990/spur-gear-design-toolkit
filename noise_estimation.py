"""Gear mesh noise screening helpers.

Approximate A-weighted sound-power / sound-pressure estimates based on
mesh frequency and transmitted power. These are order-of-magnitude
screening numbers only — not a substitute for ISO 8579 / measured
noise data or full dynamic transmission-error analysis.
"""
from math import isfinite, log10, pi


def mesh_frequency_hz(pinion_rpm: float, pinion_teeth: int) -> float:
    """Fundamental gear-mesh frequency (Hz)."""
    if not isfinite(pinion_rpm) or not isfinite(pinion_teeth):
        raise ValueError("Inputs must be finite")
    if pinion_rpm <= 0 or pinion_teeth < 1:
        raise ValueError("rpm must be positive and teeth >= 1")
    return float(pinion_rpm) * int(pinion_teeth) / 60.0


def harmonics(mesh_hz: float, n: int = 5) -> list:
    """Return the first n mesh harmonics (Hz)."""
    if not isfinite(mesh_hz) or mesh_hz <= 0 or n < 1:
        raise ValueError("mesh_hz must be positive and n >= 1")
    return [mesh_hz * k for k in range(1, int(n) + 1)]


def approximate_sound_power_dba(
    power_kw: float,
    pitch_line_velocity_m_s: float,
    quality_grade: int = 7,
    helix_deg: float = 0.0,
) -> dict:
    """Very rough A-weighted sound-power level (dB(A)) screening formula.

    Based on empirical industrial correlations of the form:
      Lw ≈ A + 10 log10(P) + 20 log10(v) + quality/helix corrections
    Typical constants give values in the 70–110 dB(A) range for industrial
    gearboxes. Use only for relative ranking of design options.
    """
    vals = (power_kw, pitch_line_velocity_m_s, quality_grade, helix_deg)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if power_kw <= 0 or pitch_line_velocity_m_s <= 0:
        raise ValueError("Power and velocity must be positive")
    if quality_grade < 1 or quality_grade > 12:
        raise ValueError("ISO quality grade should be 1–12")

    # Base empirical constants (order-of-magnitude industrial gears)
    A0 = 78.0
    quality_penalty = 1.5 * (quality_grade - 6)  # coarser → louder
    helix_bonus = -0.15 * min(abs(helix_deg), 25.0)  # helical quieter
    lw = (
        A0
        + 10.0 * log10(power_kw)
        + 20.0 * log10(max(pitch_line_velocity_m_s, 0.1))
        + quality_penalty
        + helix_bonus
    )
    # Rough free-field SPL at 1 m (spherical, reflective floor ≈ −8 dB)
    spl_1m = lw - 8.0
    return {
        "sound_power_dBA": float(lw),
        "spl_1m_dBA": float(spl_1m),
        "quality_grade": int(quality_grade),
        "helix_deg": float(helix_deg),
        "screening_note": "Empirical ranking estimate only; not ISO 8579 or measured data.",
    }


def noise_assessment(
    sound_power_dba: float,
    limit_dba: float = 95.0,
    warning_dba: float = 85.0,
) -> dict:
    """Status against user-set sound-power limits."""
    vals = (sound_power_dba, limit_dba, warning_dba)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if limit_dba <= warning_dba:
        raise ValueError("limit_dba must exceed warning_dba")
    if sound_power_dba >= limit_dba:
        status = "noise_limit_exceeded"
    elif sound_power_dba >= warning_dba:
        status = "noise_elevated"
    else:
        status = "screening_ok"
    return {
        "sound_power_dBA": float(sound_power_dba),
        "warning_dBA": float(warning_dba),
        "limit_dBA": float(limit_dba),
        "margin_dB": float(limit_dba - sound_power_dba),
        "status": status,
        "disclaimer": "Screening proxy only. Confirm with measurement and acoustic enclosure design.",
    }


def noise_from_design(
    power_kw: float,
    pinion_rpm: float,
    pinion_teeth: int,
    pitch_line_velocity_m_s: float,
    quality_grade: int = 7,
    helix_deg: float = 0.0,
    limit_dba: float = 95.0,
) -> dict:
    """Convenience: mesh frequency + sound power + status."""
    fm = mesh_frequency_hz(pinion_rpm, pinion_teeth)
    sp = approximate_sound_power_dba(
        power_kw, pitch_line_velocity_m_s, quality_grade, helix_deg
    )
    status = noise_assessment(sp["sound_power_dBA"], limit_dba=limit_dba)
    return {
        "mesh_frequency_Hz": fm,
        "harmonics_Hz": harmonics(fm, 4),
        **sp,
        **status,
    }
