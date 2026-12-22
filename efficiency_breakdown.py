"""Gearbox loss breakdown screening: mesh, bearings, seals, churning.

Order-of-magnitude split of input power into loss channels.
Not a substitute for measured efficiency maps or ISO/TR 14179.
"""
from math import isfinite


def mesh_loss_kw(power_kw: float, mesh_efficiency: float = 0.98) -> float:
    if not isfinite(power_kw) or not isfinite(mesh_efficiency):
        raise ValueError("Inputs must be finite")
    if power_kw < 0 or not (0.5 < mesh_efficiency <= 1.0):
        raise ValueError("Invalid power or efficiency")
    return float(power_kw * (1.0 - mesh_efficiency))


def bearing_loss_kw(
    rpm: float,
    radial_load_n: float,
    n_bearings: int = 2,
    mu: float = 0.0015,
    pitch_diameter_mm: float = 40.0,
) -> float:
    """Simple torque model: T ≈ mu * F * d/2 per bearing."""
    vals = (rpm, radial_load_n, n_bearings, mu, pitch_diameter_mm)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if rpm < 0 or radial_load_n < 0 or n_bearings < 1 or mu <= 0 or pitch_diameter_mm <= 0:
        raise ValueError("Invalid bearing loss inputs")
    t_nm = mu * radial_load_n * (pitch_diameter_mm * 1e-3 / 2.0)
    p = n_bearings * t_nm * rpm * 2.0 * 3.141592653589793 / 60.0 / 1000.0
    return float(p)


def seal_loss_kw(rpm: float, n_seals: int = 2, torque_per_seal_nm: float = 0.15) -> float:
    if not isfinite(rpm) or not isfinite(torque_per_seal_nm):
        raise ValueError("Inputs must be finite")
    if rpm < 0 or n_seals < 0 or torque_per_seal_nm < 0:
        raise ValueError("Invalid seal inputs")
    return float(n_seals * torque_per_seal_nm * rpm * 2.0 * 3.141592653589793 / 60.0 / 1000.0)


def churning_loss_kw(
    pitch_line_velocity_m_s: float,
    face_mm: float,
    oil_level_factor: float = 0.3,
) -> float:
    """Very rough dip-lubrication churning proxy ∝ b · v³."""
    vals = (pitch_line_velocity_m_s, face_mm, oil_level_factor)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if pitch_line_velocity_m_s < 0 or face_mm <= 0 or oil_level_factor < 0:
        raise ValueError("Invalid churning inputs")
    # Empirical coefficient tuned to give ~0.05–0.3 kW for industrial sizes
    k = 0.015 * oil_level_factor
    return float(k * (face_mm / 30.0) * (pitch_line_velocity_m_s ** 2.5) * 0.01)


def efficiency_breakdown(
    power_kw: float,
    rpm: float,
    mesh_efficiency: float,
    radial_load_n: float,
    pitch_line_velocity_m_s: float,
    face_mm: float,
    n_bearings: int = 2,
    n_seals: int = 2,
    oil_level_factor: float = 0.3,
) -> dict:
    """Combine loss channels and overall efficiency estimate."""
    if power_kw <= 0:
        raise ValueError("Power must be positive")
    m = mesh_loss_kw(power_kw, mesh_efficiency)
    b = bearing_loss_kw(rpm, radial_load_n, n_bearings)
    s = seal_loss_kw(rpm, n_seals)
    c = churning_loss_kw(pitch_line_velocity_m_s, face_mm, oil_level_factor)
    total_loss = m + b + s + c
    eta = max(0.0, 1.0 - total_loss / power_kw)
    return {
        "input_power_kw": float(power_kw),
        "mesh_loss_kw": round(m, 4),
        "bearing_loss_kw": round(b, 4),
        "seal_loss_kw": round(s, 4),
        "churning_loss_kw": round(c, 4),
        "total_loss_kw": round(total_loss, 4),
        "overall_efficiency": round(eta, 4),
        "output_power_kw": round(power_kw - total_loss, 4),
        "disclaimer": "Screening loss split only. Calibrate against measured gearbox efficiency.",
    }
