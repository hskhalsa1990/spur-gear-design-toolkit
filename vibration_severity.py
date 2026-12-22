"""Vibration severity screening inspired by ISO 10816 zone philosophy.

Uses overall RMS velocity (mm/s) against class-based zone boundaries.
Not a full ISO 10816 evaluation — machine class and measurement point
must match the standard for formal assessment.
"""
from math import isfinite


# Zone boundaries (mm/s RMS) for four machine classes (simplified)
# Class I small machines, II medium, III large rigid, IV large soft
_ZONES = {
    "I":  (0.71, 1.8, 4.5),
    "II": (1.12, 2.8, 7.1),
    "III": (1.8, 4.5, 11.2),
    "IV": (2.8, 7.1, 18.0),
}


def severity_zone(rms_velocity_mm_s: float, machine_class: str = "II") -> dict:
    """Map RMS vibration velocity to ISO-style zone A/B/C/D."""
    if not isfinite(rms_velocity_mm_s) or rms_velocity_mm_s < 0:
        raise ValueError("RMS velocity must be finite and non-negative")
    cls = machine_class.upper()
    if cls not in _ZONES:
        raise ValueError("machine_class must be I, II, III or IV")
    a, b, c = _ZONES[cls]
    v = float(rms_velocity_mm_s)
    if v <= a:
        zone = "A"
        meaning = "Good — newly commissioned condition"
    elif v <= b:
        zone = "B"
        meaning = "Acceptable for unrestricted long-term operation"
    elif v <= c:
        zone = "C"
        meaning = "Restricted operation — plan investigation"
    else:
        zone = "D"
        meaning = "Damage possible — reduce load or stop"
    return {
        "rms_mm_s": v,
        "machine_class": cls,
        "zone": zone,
        "meaning": meaning,
        "boundaries_mm_s": {"A_max": a, "B_max": b, "C_max": c},
        "disclaimer": "Simplified ISO 10816-style zones. Formal assessment needs correct class and measurement procedure.",
    }


def estimate_mesh_vibration_rms(
    pitch_line_velocity_m_s: float,
    quality_grade: int = 7,
    load_factor: float = 1.0,
) -> float:
    """Very rough predicted mesh-induced RMS velocity (mm/s) from speed & quality.

    Empirical screening: higher speed and coarser quality → more vibration.
    """
    if not isfinite(pitch_line_velocity_m_s) or not isfinite(load_factor):
        raise ValueError("Inputs must be finite")
    if pitch_line_velocity_m_s <= 0 or load_factor <= 0:
        raise ValueError("Velocity and load factor must be positive")
    if quality_grade < 1 or quality_grade > 12:
        raise ValueError("Quality grade 1–12")
    # Base ~0.4 mm/s at 3 m/s, grade 6
    base = 0.35 * (pitch_line_velocity_m_s / 3.0) ** 0.8
    quality_mult = 1.0 + 0.12 * (quality_grade - 6)
    return float(max(0.1, base * quality_mult * (load_factor ** 0.5)))


def vibration_from_design(
    pitch_line_velocity_m_s: float,
    quality_grade: int = 7,
    machine_class: str = "II",
    load_factor: float = 1.0,
    measured_rms_mm_s: float = None,
) -> dict:
    """Predicted or measured RMS → zone assessment."""
    if measured_rms_mm_s is not None:
        rms = float(measured_rms_mm_s)
        source = "measured"
    else:
        rms = estimate_mesh_vibration_rms(pitch_line_velocity_m_s, quality_grade, load_factor)
        source = "predicted"
    zone = severity_zone(rms, machine_class)
    return {"source": source, "quality_grade": int(quality_grade), **zone}
