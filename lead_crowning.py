"""Lead (face) crowning magnitude screening for helical and wide spur gears.

Crowning reduces edge loading from misalignment. Values are empirical
micrometre recommendations, not LTCA results.
"""
from math import isfinite, sqrt


def crowning_magnitude_um(
    face_mm: float,
    module_mm: float,
    misalignment_mrad: float = 0.5,
    unit_load_n_per_mm: float = 50.0,
) -> dict:
    """Recommend total crown drop (end-to-centre) in micrometres."""
    vals = (face_mm, module_mm, misalignment_mrad, unit_load_n_per_mm)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if face_mm <= 0 or module_mm <= 0:
        raise ValueError("Face and module must be positive")
    if misalignment_mrad < 0 or unit_load_n_per_mm < 0:
        raise ValueError("Misalignment and load cannot be negative")

    # Geometric component from assumed angular misalignment
    geo_um = misalignment_mrad * 1e-3 * (face_mm / 2.0) * 1e3  # mrad→rad, half-face, m→µm
    # Elastic component scales with load and width
    elastic_um = 0.08 * unit_load_n_per_mm * sqrt(face_mm / 30.0)
    total = max(3.0, min(40.0, geo_um + elastic_um))
    return {
        "crown_drop_um": round(total, 1),
        "geometric_um": round(geo_um, 1),
        "elastic_um": round(elastic_um, 1),
        "face_mm": float(face_mm),
        "misalignment_mrad": float(misalignment_mrad),
        "note": "Barrel lead crown, apex near face centre. Confirm with contact pattern checks.",
    }


def crowning_recommendation(
    face_mm: float,
    module_mm: float,
    tangential_load_n: float,
    helix_deg: float = 0.0,
    misalignment_mrad: float = 0.5,
) -> dict:
    """Full recommendation with helical preference flag."""
    if face_mm <= 0:
        raise ValueError("Face must be positive")
    unit = tangential_load_n / face_mm if face_mm else 0.0
    base = crowning_magnitude_um(face_mm, module_mm, misalignment_mrad, unit)
    prefer = abs(helix_deg) > 5.0 or face_mm > 12.0 * module_mm
    return {
        **base,
        "recommended": prefer,
        "reason": (
            "Wide face or helical mesh — crowning advised"
            if prefer
            else "Narrow spur — crowning optional"
        ),
        "disclaimer": "Empirical screening only. Validate with loaded contact analysis.",
    }
