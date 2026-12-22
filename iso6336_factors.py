"""Simplified ISO 6336-style zone and geometry factors (screening).

These approximate ZH, ZE, Zε, Zβ and a Lewis-like YF. They are NOT a
full ISO 6336 rating and must not be used for certification.
"""
from math import isfinite, sqrt, cos, sin, radians, pi, tan, log


def zone_factor_zh(pressure_angle_deg: float = 20.0, helix_deg: float = 0.0) -> float:
    """ZH ≈ sqrt(2·cos(βb)·cos(αt) / (cos²(αn)·sin(αt)))."""
    if not isfinite(pressure_angle_deg) or not isfinite(helix_deg):
        raise ValueError("Angles must be finite")
    alpha = radians(pressure_angle_deg)
    beta = radians(helix_deg)
    # Transverse pressure angle
    try:
        alpha_t = alpha if abs(helix_deg) < 1e-9 else (
            # cos(αt) = cos(αn)/cos(β) relation simplified
            alpha
        )
    except Exception:
        alpha_t = alpha
    # Common simplified form for standard 20° spur
    if abs(helix_deg) < 1e-9:
        zh = sqrt(2.0 * cos(alpha) / sin(alpha))
    else:
        # Helical approximation
        zh = sqrt(2.0 * cos(beta) * cos(alpha) / (cos(alpha) ** 2 * sin(alpha) + 1e-15))
        zh = sqrt(2.0 * cos(alpha_t) / (cos(alpha) ** 2 * sin(alpha_t) / cos(beta) + 1e-15))
        # Cleaner practical form used in many textbooks for 20°:
        zh = sqrt(2.0 * cos(beta) / (cos(alpha) ** 2 * tan(alpha)))
    return float(zh)


def elasticity_factor_ze(young_gpa: float = 206.0, poisson: float = 0.3) -> float:
    """ZE = sqrt(E / (2π(1-ν²)))  [sqrt(MPa)]."""
    if not isfinite(young_gpa) or not isfinite(poisson):
        raise ValueError("Inputs must be finite")
    if young_gpa <= 0 or not (0 < poisson < 0.5):
        raise ValueError("Invalid E or Poisson")
    e = young_gpa * 1e3  # GPa → MPa
    ze = sqrt(e / (2.0 * pi * (1.0 - poisson ** 2)))
    return float(ze)


def contact_ratio_factor_zep(contact_ratio: float, helix_deg: float = 0.0) -> float:
    """Zε screening from transverse contact ratio."""
    if not isfinite(contact_ratio) or contact_ratio < 1.0:
        raise ValueError("Contact ratio must be >= 1")
    eps_alpha = float(contact_ratio)
    if abs(helix_deg) < 1e-9:
        if eps_alpha < 2.0:
            zeps = sqrt((4.0 - eps_alpha) / 3.0)
        else:
            zeps = sqrt(1.0 / eps_alpha)
    else:
        # With axial overlap, closer to 1
        zeps = sqrt(1.0 / min(eps_alpha, 2.0))
    return float(zeps)


def helix_factor_zb(helix_deg: float, face_mm: float, module_mm: float) -> float:
    """Zβ ≈ sqrt(cos(β)) style screening (ISO uses more detail)."""
    if not all(isfinite(float(v)) for v in (helix_deg, face_mm, module_mm)):
        raise ValueError("Inputs must be finite")
    if face_mm <= 0 or module_mm <= 0:
        raise ValueError("Face and module must be positive")
    beta = abs(helix_deg)
    if beta < 1e-9:
        return 1.0
    # Axial contact ratio proxy
    eps_beta = face_mm * sin(radians(beta)) / (pi * module_mm)
    zb = sqrt(cos(radians(beta)))
    if eps_beta > 1.0:
        zb = min(1.0, zb * 1.05)
    return float(zb)


def form_factor_yf(z: int, x: float = 0.0) -> float:
    """Very rough Lewis-like tooth form factor YF (screening)."""
    if not isfinite(z) or z < 6:
        raise ValueError("Tooth count must be >= 6")
    if not isfinite(x):
        raise ValueError("Profile shift must be finite")
    # Approximate YF decreases with fewer teeth; profile shift helps
    yf = 0.154 - 0.912 / float(z) + 0.2 * float(x)
    return float(max(0.08, yf))


def iso6336_screening_factors(
    z1: int,
    z2: int,
    module_mm: float,
    face_mm: float,
    contact_ratio: float,
    pressure_angle_deg: float = 20.0,
    helix_deg: float = 0.0,
    young_gpa: float = 206.0,
    x1: float = 0.0,
    x2: float = 0.0,
) -> dict:
    """Bundle of simplified factors for a pair."""
    return {
        "ZH": round(zone_factor_zh(pressure_angle_deg, helix_deg), 4),
        "ZE_sqrt_MPa": round(elasticity_factor_ze(young_gpa), 2),
        "Zeps": round(contact_ratio_factor_zep(contact_ratio, helix_deg), 4),
        "Zbeta": round(helix_factor_zb(helix_deg, face_mm, module_mm), 4),
        "YF_pinion": round(form_factor_yf(z1, x1), 4),
        "YF_gear": round(form_factor_yf(z2, x2), 4),
        "disclaimer": "Simplified ISO 6336-inspired factors only — not a full rating calculation.",
    }
