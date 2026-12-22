"""Power-density and compactness metrics for gear-pair screening.

Useful for ranking alternative modules / face widths / materials by
how much power is transmitted per unit mass or volume.
"""
from math import isfinite, pi


def pair_envelope_volume_cm3(
    tip_dia_pinion_mm: float,
    tip_dia_gear_mm: float,
    face_mm: float,
    centre_distance_mm: float = None,
) -> float:
    """Approximate rectangular envelope volume of the mesh pair (cm³)."""
    vals = (tip_dia_pinion_mm, tip_dia_gear_mm, face_mm)
    if not all(isfinite(float(v)) for v in vals) or min(vals) <= 0:
        raise ValueError("Tip diameters and face must be positive finite")
    if centre_distance_mm is None:
        centre_distance_mm = (tip_dia_pinion_mm + tip_dia_gear_mm) / 2.0 - (
            (tip_dia_pinion_mm + tip_dia_gear_mm) / 2.0
            - (tip_dia_pinion_mm + tip_dia_gear_mm) / 2.0
        )
        # default: use sum of pitch radii ≈ centre; use tip-based span
        span = (tip_dia_pinion_mm + tip_dia_gear_mm) / 2.0 + max(tip_dia_pinion_mm, tip_dia_gear_mm) / 2.0
        # simpler envelope: width = tip1/2 + tip2/2 + margin ≈ centre + tips/2
        width = tip_dia_pinion_mm / 2.0 + tip_dia_gear_mm / 2.0 + 5.0
        height = max(tip_dia_pinion_mm, tip_dia_gear_mm) + 5.0
    else:
        if not isfinite(centre_distance_mm) or centre_distance_mm <= 0:
            raise ValueError("Centre distance must be positive")
        width = centre_distance_mm + tip_dia_pinion_mm / 2.0 + tip_dia_gear_mm / 2.0
        height = max(tip_dia_pinion_mm, tip_dia_gear_mm)
    depth = face_mm
    return float(width * height * depth / 1000.0)  # mm³ → cm³


def pair_mass_kg(
    tip_dia_pinion_mm: float,
    tip_dia_gear_mm: float,
    face_mm: float,
    density_kg_m3: float = 7850.0,
    fill_factor: float = 0.7,
) -> float:
    """Solid-disk mass × fill factor (accounts for teeth/bore)."""
    if density_kg_m3 <= 0 or fill_factor <= 0 or fill_factor > 1:
        raise ValueError("Invalid density or fill factor")
    for d in (tip_dia_pinion_mm, tip_dia_gear_mm, face_mm):
        if not isfinite(d) or d <= 0:
            raise ValueError("Geometry must be positive")
    vol_m3 = (
        pi / 4.0
        * ((tip_dia_pinion_mm * 1e-3) ** 2 + (tip_dia_gear_mm * 1e-3) ** 2)
        * (face_mm * 1e-3)
        * fill_factor
    )
    return float(vol_m3 * density_kg_m3)


def power_density_metrics(
    power_kw: float,
    tip_dia_pinion_mm: float,
    tip_dia_gear_mm: float,
    face_mm: float,
    centre_distance_mm: float = None,
    density_kg_m3: float = 7850.0,
) -> dict:
    """kW/kg and kW/cm³ screening metrics."""
    if not isfinite(power_kw) or power_kw <= 0:
        raise ValueError("Power must be positive")
    mass = pair_mass_kg(tip_dia_pinion_mm, tip_dia_gear_mm, face_mm, density_kg_m3)
    vol = pair_envelope_volume_cm3(
        tip_dia_pinion_mm, tip_dia_gear_mm, face_mm, centre_distance_mm
    )
    return {
        "power_kw": float(power_kw),
        "pair_mass_kg": round(mass, 4),
        "envelope_volume_cm3": round(vol, 2),
        "power_per_mass_kW_per_kg": round(power_kw / mass, 3) if mass > 0 else 0.0,
        "power_per_volume_kW_per_cm3": round(power_kw / vol, 5) if vol > 0 else 0.0,
        "disclaimer": "Geometric screening only; ignores housing, bearings and lubrication system mass.",
    }


def rank_candidates(candidates: list) -> list:
    """Sort a list of power_density_metrics dicts by power/mass descending."""
    if not candidates:
        raise ValueError("candidates must be non-empty")
    for c in candidates:
        if "power_per_mass_kW_per_kg" not in c:
            raise ValueError("Each candidate needs power_per_mass_kW_per_kg")
    return sorted(candidates, key=lambda x: x["power_per_mass_kW_per_kg"], reverse=True)
