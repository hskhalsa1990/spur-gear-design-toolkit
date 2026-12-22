"""AGMA-style dynamic factor (Kv) screening for spur/helical gears.

Simplified from AGMA 2001 / ISO 6336 Method B philosophy using pitch-line
velocity and transmission accuracy grade. Not a full standard calculation.
"""
from math import isfinite, sqrt, exp


def agma_dynamic_factor_kv(
    pitch_line_velocity_m_s: float,
    quality_grade: int = 7,
    method: str = "B",
) -> dict:
    """Estimate dynamic factor Kv (≥ 1).

    method 'A': conservative high-speed form
    method 'B': AGMA-like mid-range empirical curve
    """
    if not isfinite(pitch_line_velocity_m_s) or pitch_line_velocity_m_s < 0:
        raise ValueError("Velocity must be finite and non-negative")
    if quality_grade < 1 or quality_grade > 12:
        raise ValueError("Quality grade must be 1–12")
    v = float(pitch_line_velocity_m_s)
    # Accuracy parameter A — finer grade (lower number) → larger A → lower Kv
    # ISO grade 1 is finest; grade 12 is coarsest
    A = 50 + 56 * exp(-(quality_grade - 1) / 4.0)  # high A for fine grades
    # Convert m/s → ft/min for classic formula affinity: 1 m/s ≈ 197 ft/min
    v_fpm = v * 196.85

    if method.upper() == "A":
        # Simple: Kv = (A + sqrt(v)) / A
        kv = (A + sqrt(max(v_fpm, 0.0))) / A
    else:
        # Method B style
        B = 1.0 + 0.015 * (quality_grade - 1)
        kv = ((A + sqrt(max(v_fpm, 0.0))) / A) ** B

    kv = max(1.0, float(kv))
    return {
        "Kv": round(kv, 4),
        "pitch_line_velocity_m_s": v,
        "quality_grade": int(quality_grade),
        "method": method.upper(),
        "note": "AGMA-inspired screening Kv only. Use full AGMA 2001 / ISO 6336 for design approval.",
    }


def dynamic_load_N(tangential_load_N: float, kv: float) -> float:
    """Ft_dynamic = Ft * Kv."""
    if not isfinite(tangential_load_N) or not isfinite(kv):
        raise ValueError("Inputs must be finite")
    if tangential_load_N < 0 or kv < 1.0:
        raise ValueError("Load ≥ 0 and Kv ≥ 1 required")
    return float(tangential_load_N * kv)


def bending_stress_with_kv(
    nominal_bending_stress_mpa: float,
    kv: float,
) -> dict:
    """Scale nominal Lewis bending stress by Kv."""
    if not isfinite(nominal_bending_stress_mpa) or not isfinite(kv):
        raise ValueError("Inputs must be finite")
    if nominal_bending_stress_mpa < 0 or kv < 1.0:
        raise ValueError("Stress ≥ 0 and Kv ≥ 1 required")
    dyn = nominal_bending_stress_mpa * kv
    return {
        "nominal_bending_MPa": float(nominal_bending_stress_mpa),
        "Kv": float(kv),
        "dynamic_bending_MPa": float(dyn),
        "increase_pct": round((kv - 1.0) * 100.0, 2),
    }
