"""Rim and web thickness screening for solid and rimmed gear blanks.

Rules of thumb from common design handbooks (e.g. minimum rim ≈ 2–3 ×
module under the root). Not a substitute for FEA or AGMA rim-stress
analysis on thin-rim / high-power gears.
"""
from math import isfinite


def min_rim_thickness_mm(module_mm: float, factor: float = 2.5) -> float:
    """Recommended minimum radial rim thickness under the root circle."""
    if not isfinite(module_mm) or not isfinite(factor):
        raise ValueError("Inputs must be finite")
    if module_mm <= 0 or factor <= 0:
        raise ValueError("module and factor must be positive")
    return float(module_mm * factor)


def rim_status(
    root_dia_mm: float,
    bore_or_inner_dia_mm: float,
    module_mm: float,
    factor: float = 2.5,
) -> dict:
    """Compare available rim thickness against the recommended minimum."""
    vals = (root_dia_mm, bore_or_inner_dia_mm, module_mm, factor)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if root_dia_mm <= 0 or module_mm <= 0 or factor <= 0:
        raise ValueError("Positive geometry required")
    if bore_or_inner_dia_mm < 0:
        raise ValueError("Bore/inner diameter cannot be negative")
    if bore_or_inner_dia_mm >= root_dia_mm:
        raise ValueError("Bore/inner diameter must be smaller than root diameter")

    available = (root_dia_mm - bore_or_inner_dia_mm) / 2.0
    required = min_rim_thickness_mm(module_mm, factor)
    ratio = available / required if required > 0 else float("inf")
    if available < required:
        status = "rim_too_thin"
    elif available < 1.25 * required:
        status = "rim_marginal"
    else:
        status = "screening_ok"
    return {
        "available_rim_mm": float(available),
        "required_rim_mm": float(required),
        "ratio": float(ratio),
        "status": status,
        "factor_used": float(factor),
        "disclaimer": "Rule-of-thumb only. Thin rims need detailed stress analysis.",
    }


def blank_design_check(
    root_dia_pinion_mm: float,
    root_dia_gear_mm: float,
    pinion_bore_mm: float,
    gear_bore_mm: float,
    module_mm: float,
    factor: float = 2.5,
) -> dict:
    """Check both members of a pair."""
    p = rim_status(root_dia_pinion_mm, pinion_bore_mm, module_mm, factor)
    g = rim_status(root_dia_gear_mm, gear_bore_mm, module_mm, factor)
    overall = "screening_ok"
    if p["status"] == "rim_too_thin" or g["status"] == "rim_too_thin":
        overall = "rim_too_thin"
    elif p["status"] == "rim_marginal" or g["status"] == "rim_marginal":
        overall = "rim_marginal"
    return {
        "pinion": p,
        "gear": g,
        "pair_status": overall,
        "disclaimer": "Rule-of-thumb rim check only; confirm thin-rim designs with FEA.",
    }
