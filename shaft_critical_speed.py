"""Approximate shaft first critical (whirling) speed screening.

Simple Rayleigh / Rankine forms for a uniform shaft with a mid-span
gear mass. Not a full rotordynamic model — ignore for final shaft design
without FEA or detailed bearing stiffness data.
"""
from math import isfinite, pi, sqrt


def shaft_mass_kg(diameter_mm: float, length_mm: float, density_kg_m3: float = 7850.0) -> float:
    if not all(isfinite(float(v)) for v in (diameter_mm, length_mm, density_kg_m3)):
        raise ValueError("Inputs must be finite")
    if min(diameter_mm, length_mm, density_kg_m3) <= 0:
        raise ValueError("Dimensions and density must be positive")
    r = diameter_mm * 0.5e-3
    return float(pi * r * r * (length_mm * 1e-3) * density_kg_m3)


def second_moment_m4(diameter_mm: float) -> float:
    if not isfinite(diameter_mm) or diameter_mm <= 0:
        raise ValueError("Diameter must be positive")
    d = diameter_mm * 1e-3
    return float(pi * d ** 4 / 64.0)


def simply_supported_critical_rpm(
    shaft_diameter_mm: float,
    bearing_span_mm: float,
    gear_mass_kg: float,
    e_gpa: float = 206.0,
    shaft_density: float = 7850.0,
) -> dict:
    """First critical speed for simply-supported shaft with central mass.

    Uses δ = W L³ / (48 EI) then Nc = 30/π * sqrt(g/δ) (rpm).
    Adds shaft distributed mass as 0.5 * m_shaft effective at centre.
    """
    vals = (shaft_diameter_mm, bearing_span_mm, gear_mass_kg, e_gpa)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if min(shaft_diameter_mm, bearing_span_mm, e_gpa) <= 0 or gear_mass_kg < 0:
        raise ValueError("Invalid geometry, mass or modulus")

    L = bearing_span_mm * 1e-3
    E = e_gpa * 1e9
    I = second_moment_m4(shaft_diameter_mm)
    m_shaft = shaft_mass_kg(shaft_diameter_mm, bearing_span_mm, shaft_density)
    m_eff = gear_mass_kg + 0.5 * m_shaft
    if m_eff <= 0:
        raise ValueError("Effective mass must be positive")
    # Static deflection under effective weight
    g = 9.81
    delta = (m_eff * g) * L ** 3 / (48.0 * E * I)
    if delta <= 0:
        raise ValueError("Deflection calculation failed")
    omega = sqrt(g / delta)  # rad/s
    rpm = omega * 60.0 / (2.0 * pi)
    return {
        "critical_rpm": float(rpm),
        "static_deflection_um": float(delta * 1e6),
        "effective_mass_kg": float(m_eff),
        "shaft_mass_kg": float(m_shaft),
        "I_m4": float(I),
        "disclaimer": "Simple central-mass model only. Bearing stiffness, overhung loads and gyroscopics omitted.",
    }


def critical_speed_margin(operating_rpm: float, critical_rpm: float) -> dict:
    """Margin relative to first critical; warn if operating near resonance."""
    if not isfinite(operating_rpm) or not isfinite(critical_rpm):
        raise ValueError("Inputs must be finite")
    if operating_rpm <= 0 or critical_rpm <= 0:
        raise ValueError("Speeds must be positive")
    ratio = operating_rpm / critical_rpm
    if ratio < 0.7:
        status = "subcritical_ok"
    elif ratio < 0.85:
        status = "approaching_critical"
    elif ratio < 1.15:
        status = "near_resonance"
    elif ratio < 1.4:
        status = "just_supercritical"
    else:
        status = "supercritical_ok"
    return {
        "operating_rpm": float(operating_rpm),
        "critical_rpm": float(critical_rpm),
        "ratio": float(ratio),
        "margin_pct": float((critical_rpm - operating_rpm) / critical_rpm * 100.0),
        "status": status,
        "note": "Keep continuous operation outside ~0.85–1.15 × Nc when possible.",
    }
