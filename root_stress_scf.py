"""Tooth-root stress concentration factor (Kt) screening.

Empirical fillet SCF from root radius / tooth thickness ratios.
Complements Lewis bending stress; not a full FEA root analysis.
"""
from math import isfinite, sqrt


def fillet_radius_mm(module_mm: float, factor: float = 0.38) -> float:
    """Typical tool fillet radius ≈ 0.38 × module for full-depth."""
    if not isfinite(module_mm) or module_mm <= 0:
        raise ValueError("Module must be positive")
    if factor <= 0:
        raise ValueError("Factor must be positive")
    return float(module_mm * factor)


def stress_concentration_kt(
    tooth_thickness_mm: float,
    fillet_radius_mm: float,
    bending_angle_proxy: float = 1.0,
) -> dict:
    """Kt from Peterson-style chart approximation for gear fillets.

    Kt ≈ 1.0 + sqrt(t / (2 ρ)) style, clamped to practical range.
    """
    vals = (tooth_thickness_mm, fillet_radius_mm, bending_angle_proxy)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if tooth_thickness_mm <= 0 or fillet_radius_mm <= 0:
        raise ValueError("Thickness and fillet radius must be positive")

    ratio = tooth_thickness_mm / (2.0 * fillet_radius_mm)
    kt = 1.0 + 0.5 * sqrt(max(ratio, 0.1)) * float(bending_angle_proxy)
    kt = max(1.2, min(3.5, kt))
    return {
        "Kt": round(kt, 3),
        "thickness_over_2rho": round(ratio, 3),
        "fillet_radius_mm": float(fillet_radius_mm),
        "tooth_thickness_mm": float(tooth_thickness_mm),
    }


def root_stress_with_scf(
    nominal_bending_mpa: float,
    module_mm: float,
    z: int,
    x: float = 0.0,
    fillet_factor: float = 0.38,
) -> dict:
    """Apply Kt to nominal Lewis-type bending stress."""
    if not isfinite(nominal_bending_mpa) or nominal_bending_mpa < 0:
        raise ValueError("Nominal stress invalid")
    if z < 6:
        raise ValueError("z must be >= 6")
    # Chordal / circular thickness at pitch ≈ π m / 2 + 2 x m tan α ≈ π m / 2
    s = 0.5 * 3.141592653589793 * module_mm + 2.0 * x * module_mm * 0.364  # tan20≈0.364
    rho = fillet_radius_mm(module_mm, fillet_factor)
    scf = stress_concentration_kt(s, rho)
    local = nominal_bending_mpa * scf["Kt"]
    return {
        **scf,
        "nominal_bending_MPa": float(nominal_bending_mpa),
        "local_root_stress_MPa": round(local, 2),
        "disclaimer": "Fillet SCF screening only. Use FEA for critical roots and shot-peened parts.",
    }
