"""Thermal expansion effects on centre distance and backlash screening.

Linear expansion of gears and housing. Screening only — constrained
assemblies and non-uniform temperatures need detailed analysis.
"""
from math import isfinite


# Approximate linear expansion coefficients (1/K)
ALPHA = {
    "steel": 12e-6,
    "cast_iron": 11e-6,
    "aluminum": 23e-6,
    "bronze": 18e-6,
    "housing_steel": 12e-6,
    "housing_cast_iron": 11e-6,
    "housing_aluminum": 23e-6,
}


def expand_length_mm(length_mm: float, delta_t_k: float, material: str = "steel") -> float:
    """ΔL = α · L · ΔT."""
    if not isfinite(length_mm) or not isfinite(delta_t_k):
        raise ValueError("Inputs must be finite")
    if length_mm <= 0:
        raise ValueError("Length must be positive")
    key = material if material in ALPHA else "steel"
    return float(length_mm * ALPHA[key] * delta_t_k)


def centre_distance_shift(
    centre_distance_mm: float,
    delta_t_gears_k: float,
    delta_t_housing_k: float,
    gear_material: str = "steel",
    housing_material: str = "housing_cast_iron",
) -> dict:
    """Net change in operating centre distance from differential expansion."""
    vals = (centre_distance_mm, delta_t_gears_k, delta_t_housing_k)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if centre_distance_mm <= 0:
        raise ValueError("Centre distance must be positive")

    d_gears = expand_length_mm(centre_distance_mm, delta_t_gears_k, gear_material)
    # Housing expands along the same nominal span
    d_housing = expand_length_mm(centre_distance_mm, delta_t_housing_k, housing_material)
    # Positive net → more centre distance → more backlash
    net = d_housing - d_gears
    return {
        "gear_expansion_mm": float(d_gears),
        "housing_expansion_mm": float(d_housing),
        "net_centre_shift_mm": float(net),
        "delta_t_gears_K": float(delta_t_gears_k),
        "delta_t_housing_K": float(delta_t_housing_k),
        "note": "Positive net shift increases operating centre distance (more backlash).",
    }


def backlash_change(
    nominal_backlash_mm: float,
    net_centre_shift_mm: float,
    pressure_angle_deg: float = 20.0,
) -> dict:
    """Approximate backlash change ≈ 2 · Δa · sin(φ)."""
    from math import radians, sin
    if not isfinite(nominal_backlash_mm) or not isfinite(net_centre_shift_mm):
        raise ValueError("Inputs must be finite")
    if nominal_backlash_mm < 0:
        raise ValueError("Nominal backlash cannot be negative")
    phi = radians(pressure_angle_deg)
    delta_j = 2.0 * net_centre_shift_mm * sin(phi)
    operating = nominal_backlash_mm + delta_j
    status = "screening_ok"
    if operating < 0:
        status = "interference_risk"
    elif operating < 0.02:
        status = "tight_backlash"
    return {
        "nominal_backlash_mm": float(nominal_backlash_mm),
        "backlash_change_mm": float(delta_j),
        "operating_backlash_mm": float(operating),
        "status": status,
        "disclaimer": "Linear screening only. Confirm hot backlash with measured temperatures.",
    }


def thermal_mesh_assessment(
    centre_distance_mm: float,
    nominal_backlash_mm: float,
    gear_temp_rise_k: float,
    housing_temp_rise_k: float,
    gear_material: str = "steel",
    housing_material: str = "housing_cast_iron",
    pressure_angle_deg: float = 20.0,
) -> dict:
    """Combined centre-distance shift + backlash status."""
    shift = centre_distance_shift(
        centre_distance_mm, gear_temp_rise_k, housing_temp_rise_k,
        gear_material, housing_material,
    )
    bl = backlash_change(nominal_backlash_mm, shift["net_centre_shift_mm"], pressure_angle_deg)
    return {**shift, **bl}
