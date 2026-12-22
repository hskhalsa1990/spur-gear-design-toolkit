"""ISO VG oil grade recommendation from pitch-line speed and load intensity.

Based on common industrial charts (AGMA / ISO viscosity selection tables)
simplified into a screening lookup. Always confirm with lubricant supplier
and operating temperature.
"""
from math import isfinite


# (vmax_m_s exclusive upper, light_load VG, medium_load VG, heavy_load VG)
_VG_TABLE = [
    (0.5, 460, 680, 1000),
    (1.0, 320, 460, 680),
    (2.5, 220, 320, 460),
    (5.0, 150, 220, 320),
    (10.0, 100, 150, 220),
    (15.0, 68, 100, 150),
    (25.0, 46, 68, 100),
    (1e9, 32, 46, 68),
]


def load_intensity_class(unit_load_N_per_mm: float) -> str:
    """Classify load intensity for viscosity selection."""
    if not isfinite(unit_load_N_per_mm) or unit_load_N_per_mm < 0:
        raise ValueError("Unit load must be finite and non-negative")
    if unit_load_N_per_mm < 50:
        return "light"
    if unit_load_N_per_mm < 150:
        return "medium"
    return "heavy"


def recommend_iso_vg(
    pitch_line_velocity_m_s: float,
    tangential_load_N: float,
    face_width_mm: float,
    ambient_or_oil_temp_c: float = 60.0,
) -> dict:
    """Recommend an ISO VG grade from speed and unit load."""
    vals = (pitch_line_velocity_m_s, tangential_load_N, face_width_mm, ambient_or_oil_temp_c)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if pitch_line_velocity_m_s <= 0 or face_width_mm <= 0:
        raise ValueError("Velocity and face width must be positive")
    if tangential_load_N < 0:
        raise ValueError("Load cannot be negative")

    unit_load = tangential_load_N / face_width_mm
    intensity = load_intensity_class(unit_load)
    col = {"light": 1, "medium": 2, "heavy": 3}[intensity]
    vg = None
    for vmax, *grades in _VG_TABLE:
        if pitch_line_velocity_m_s < vmax:
            vg = grades[col - 1]
            break
    # Temperature nudge: hotter → higher VG
    if ambient_or_oil_temp_c > 80:
        vg = _bump_vg(vg, +1)
    elif ambient_or_oil_temp_c < 20:
        vg = _bump_vg(vg, -1)

    return {
        "recommended_iso_vg": int(vg),
        "unit_load_N_per_mm": float(unit_load),
        "load_intensity": intensity,
        "pitch_line_velocity_m_s": float(pitch_line_velocity_m_s),
        "oil_temp_c": float(ambient_or_oil_temp_c),
        "alternatives": _neighbours(vg),
        "note": "Screening recommendation from simplified AGMA/ISO charts. Confirm with supplier data sheets.",
    }


_VG_SERIES = [32, 46, 68, 100, 150, 220, 320, 460, 680, 1000]


def _bump_vg(vg: int, steps: int) -> int:
    try:
        i = _VG_SERIES.index(vg)
    except ValueError:
        return vg
    return _VG_SERIES[max(0, min(len(_VG_SERIES) - 1, i + steps))]


def _neighbours(vg: int) -> list:
    try:
        i = _VG_SERIES.index(vg)
    except ValueError:
        return [vg]
    lo = _VG_SERIES[max(0, i - 1)]
    hi = _VG_SERIES[min(len(_VG_SERIES) - 1, i + 1)]
    return sorted({lo, vg, hi})
