"""Rectangular key sizing and shear/crush stress screening (metric).

Based on common machine-design handbook proportions (key width ≈ d/4).
Not a full DIN 6885 / ISO 2491 certification calculation.
"""
from math import isfinite, ceil


def suggest_key_size(shaft_diameter_mm: float) -> dict:
    """Suggest width × height (mm) from shaft diameter bands."""
    if not isfinite(shaft_diameter_mm) or shaft_diameter_mm <= 0:
        raise ValueError("Shaft diameter must be positive")
    d = float(shaft_diameter_mm)
    # Simplified DIN-like bands
    bands = [
        (6, 2, 2), (8, 3, 3), (10, 4, 4), (12, 4, 4), (17, 5, 5),
        (22, 6, 6), (30, 8, 7), (38, 10, 8), (44, 12, 8), (50, 14, 9),
        (58, 16, 10), (65, 18, 11), (75, 20, 12), (85, 22, 14),
        (95, 25, 14), (110, 28, 16), (130, 32, 18), (150, 36, 20),
        (170, 40, 22), (200, 45, 25), (230, 50, 28), (260, 56, 32),
        (290, 63, 32), (330, 70, 36), (380, 80, 40), (440, 90, 45),
        (500, 100, 50),
    ]
    for dmax, w, h in bands:
        if d <= dmax:
            return {"width_mm": w, "height_mm": h, "shaft_diameter_mm": d}
    return {"width_mm": 100, "height_mm": 50, "shaft_diameter_mm": d}


def key_stresses(
    torque_nm: float,
    shaft_diameter_mm: float,
    key_width_mm: float,
    key_height_mm: float,
    key_length_mm: float,
    allow_shear_mpa: float = 60.0,
    allow_crush_mpa: float = 120.0,
) -> dict:
    """Shear and compressive (crush) stress on a rectangular key."""
    vals = (torque_nm, shaft_diameter_mm, key_width_mm, key_height_mm, key_length_mm,
            allow_shear_mpa, allow_crush_mpa)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if min(shaft_diameter_mm, key_width_mm, key_height_mm, key_length_mm,
           allow_shear_mpa, allow_crush_mpa) <= 0:
        raise ValueError("Dimensions and allowables must be positive")
    if torque_nm < 0:
        raise ValueError("Torque cannot be negative")

    d = shaft_diameter_mm
    # Force at shaft surface
    F = (torque_nm * 1e3) / (d / 2.0)  # N  (torque in N·mm / radius mm)
    # Shear area ≈ width × length
    tau = F / (key_width_mm * key_length_mm)  # N/mm² = MPa
    # Crush on half height
    sigma_c = F / ((key_height_mm / 2.0) * key_length_mm)
    sf_shear = allow_shear_mpa / tau if tau > 0 else float("inf")
    sf_crush = allow_crush_mpa / sigma_c if sigma_c > 0 else float("inf")
    status = "screening_ok"
    if sf_shear < 1.0 or sf_crush < 1.0:
        status = "overstressed"
    elif sf_shear < 1.5 or sf_crush < 1.5:
        status = "marginal"
    return {
        "force_N": float(F),
        "shear_stress_MPa": float(tau),
        "crush_stress_MPa": float(sigma_c),
        "sf_shear": float(sf_shear),
        "sf_crush": float(sf_crush),
        "status": status,
        "key_mm": f"{key_width_mm}×{key_height_mm}×{key_length_mm}",
        "disclaimer": "Handbook screening only. Confirm with DIN 6885 / application standards.",
    }


def key_from_shaft(
    torque_nm: float,
    shaft_diameter_mm: float,
    key_length_mm: float = None,
    allow_shear_mpa: float = 60.0,
    allow_crush_mpa: float = 120.0,
) -> dict:
    """Suggest key size then compute stresses."""
    sug = suggest_key_size(shaft_diameter_mm)
    L = key_length_mm if key_length_mm is not None else max(sug["width_mm"] * 1.5, shaft_diameter_mm * 1.2)
    if L <= 0:
        raise ValueError("Key length must be positive")
    stresses = key_stresses(
        torque_nm, shaft_diameter_mm, sug["width_mm"], sug["height_mm"], L,
        allow_shear_mpa, allow_crush_mpa,
    )
    return {**sug, "key_length_mm": float(L), **stresses}
