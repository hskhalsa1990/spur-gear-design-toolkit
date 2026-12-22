"""Assembly tolerance stack-up for centre distance and backlash.

Worst-case and RSS (root-sum-square) combination of contributing
tolerances. Screening aid for fit selection — not a full GD&T analysis.
"""
from math import isfinite, sqrt


def worst_case_stack(tolerances_mm: list) -> dict:
    """Arithmetic sum of absolute bilateral tolerances."""
    if not tolerances_mm:
        raise ValueError("tolerances_mm must be non-empty")
    vals = [float(t) for t in tolerances_mm]
    if any(not isfinite(t) or t < 0 for t in vals):
        raise ValueError("Tolerances must be finite and non-negative")
    total = sum(vals)
    return {"method": "worst_case", "contributors_mm": vals, "stack_mm": float(total)}


def rss_stack(tolerances_mm: list) -> dict:
    """Root-sum-square combination (independent random tolerances)."""
    if not tolerances_mm:
        raise ValueError("tolerances_mm must be non-empty")
    vals = [float(t) for t in tolerances_mm]
    if any(not isfinite(t) or t < 0 for t in vals):
        raise ValueError("Tolerances must be finite and non-negative")
    total = sqrt(sum(t * t for t in vals))
    return {"method": "rss", "contributors_mm": vals, "stack_mm": float(total)}


def backlash_stackup(
    tooth_thickness_tol_pinion_mm: float,
    tooth_thickness_tol_gear_mm: float,
    centre_distance_tol_mm: float,
    pressure_angle_deg: float = 20.0,
    method: str = "rss",
) -> dict:
    """Backlash variation from thickness and centre-distance tolerances.

    Δj ≈ Δs1 + Δs2 + 2·Δa·sin(φ)
    """
    from math import radians, sin

    vals = (
        tooth_thickness_tol_pinion_mm,
        tooth_thickness_tol_gear_mm,
        centre_distance_tol_mm,
        pressure_angle_deg,
    )
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if min(vals[:3]) < 0:
        raise ValueError("Tolerances cannot be negative")

    phi = radians(pressure_angle_deg)
    # Convert centre-distance tol into equivalent backlash contribution
    cd_as_backlash = 2.0 * centre_distance_tol_mm * sin(phi)
    contributors = [
        tooth_thickness_tol_pinion_mm,
        tooth_thickness_tol_gear_mm,
        cd_as_backlash,
    ]
    if method.lower() == "worst_case":
        stack = worst_case_stack(contributors)
    else:
        stack = rss_stack(contributors)
    return {
        **stack,
        "centre_distance_tol_mm": float(centre_distance_tol_mm),
        "cd_backlash_equiv_mm": float(cd_as_backlash),
        "pressure_angle_deg": float(pressure_angle_deg),
        "disclaimer": "Bilateral screening stack-up. Use process capability data for production limits.",
    }


def centre_distance_stackup(
    housing_bore_tol_mm: float,
    bearing_od_tol_mm: float,
    shaft_tol_mm: float,
    method: str = "rss",
) -> dict:
    """Simple housing + bearing + shaft contribution to centre distance."""
    contributors = [housing_bore_tol_mm, bearing_od_tol_mm, shaft_tol_mm]
    if method.lower() == "worst_case":
        return worst_case_stack(contributors)
    return rss_stack(contributors)
