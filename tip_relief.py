"""Tip relief / profile modification screening recommendations.

Empirical magnitude and start-of-relief guidance for spur/helical gears.
Not a substitute for loaded tooth contact analysis (LTCA) or OEM charts.
"""
from math import isfinite, sqrt


def tip_relief_magnitude_um(
    module_mm: float,
    tangential_load_n: float,
    face_mm: float,
    young_gpa: float = 206.0,
    factor: float = 1.0,
) -> dict:
    """Recommend Ca (tip relief depth) from elastic deflection proxy.

    Rough form: Ca ≈ k * (Ft / (b E)) scaled to micrometres, clamped to
    typical 5–40 µm industrial range for module 1–8.
    """
    vals = (module_mm, tangential_load_n, face_mm, young_gpa, factor)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if min(module_mm, face_mm, young_gpa, factor) <= 0 or tangential_load_n < 0:
        raise ValueError("Invalid geometry, load or modulus")

    # Line-load deflection scale (µm)
    w = tangential_load_n / face_mm  # N/mm
    raw = factor * 0.35 * w / young_gpa * 1000.0  # empirical µm
    # Module influence: larger teeth tolerate / need slightly more
    raw *= sqrt(module_mm / 3.0)
    ca = max(5.0, min(40.0, raw))
    return {
        "tip_relief_Ca_um": round(ca, 1),
        "unit_load_N_per_mm": round(w, 2),
        "note": "Symmetric linear tip relief screening value only.",
    }


def relief_start_roll_angle(
    contact_ratio: float,
    transverse_contact_ratio: float = None,
) -> dict:
    """Suggest start of tip relief as fraction of path of contact."""
    cr = float(contact_ratio)
    if not isfinite(cr) or cr < 1.0:
        raise ValueError("Contact ratio must be finite and >= 1")
    # Start relief near end of single-pair region ≈ 1/CR from tip
    start_fraction = max(0.55, min(0.85, 1.0 - 0.5 / cr))
    return {
        "start_of_relief_path_fraction": round(start_fraction, 3),
        "contact_ratio": cr,
        "transverse_contact_ratio": (
            float(transverse_contact_ratio)
            if transverse_contact_ratio is not None
            else None
        ),
        "guidance": "Apply relief on the tip portion beyond single-pair contact when possible.",
    }


def tip_relief_recommendation(
    module_mm: float,
    tangential_load_n: float,
    face_mm: float,
    contact_ratio: float,
    young_gpa: float = 206.0,
    helix_deg: float = 0.0,
) -> dict:
    """Combined magnitude + start recommendation."""
    mag = tip_relief_magnitude_um(module_mm, tangential_load_n, face_mm, young_gpa)
    # Helical: slightly less profile relief (lead crowning often preferred)
    if helix_deg and abs(helix_deg) > 1e-6:
        mag["tip_relief_Ca_um"] = round(mag["tip_relief_Ca_um"] * 0.75, 1)
        mag["helix_note"] = "Reduced profile relief; consider lead crowning for helical."
    start = relief_start_roll_angle(contact_ratio)
    return {
        **mag,
        **start,
        "disclaimer": "Empirical screening only. Confirm with LTCA / manufacturer modification charts.",
    }
