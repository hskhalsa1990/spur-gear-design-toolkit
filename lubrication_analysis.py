"""Lubricant viscosity and lubrication-regime screening helpers.

These simple empirical proxies are for preliminary engineering checks only.
They are not an EHL solver and do not replace lubricant supplier data.
"""
from math import exp, isfinite


def viscosity_at_temperature(nu_ref_cst: float, reference_temp_c: float,
                             operating_temp_c: float, beta_per_c: float = 0.025) -> float:
    """Estimate kinematic viscosity (cSt) using a single-point exponential proxy."""
    vals = (nu_ref_cst, reference_temp_c, operating_temp_c, beta_per_c)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if nu_ref_cst <= 0 or beta_per_c <= 0:
        raise ValueError("Reference viscosity and beta must be positive")
    return float(nu_ref_cst) * exp(-float(beta_per_c) *
                                  (float(operating_temp_c) - float(reference_temp_c)))


def film_parameter(lambda_ratio: float) -> dict:
    """Classify a supplied dimensionless lambda = film thickness / composite roughness."""
    if not isfinite(float(lambda_ratio)) or lambda_ratio < 0:
        raise ValueError("lambda_ratio must be finite and non-negative")
    value = float(lambda_ratio)
    if value < 1:
        regime = "boundary"
    elif value < 3:
        regime = "mixed"
    else:
        regime = "full_film"
    return {"lambda_ratio": value, "regime": regime,
            "screening_note": "Regime thresholds are approximate; verify with application-specific EHL data."}


def lubrication_assessment(viscosity_cst: float, lambda_ratio: float,
                           oil_temp_c: float, warning_temp_c: float = 90.0,
                           limit_temp_c: float = 110.0) -> dict:
    """Combine viscosity, film regime and user-set temperature thresholds into a status."""
    values = (viscosity_cst, lambda_ratio, oil_temp_c, warning_temp_c, limit_temp_c)
    if not all(isfinite(float(v)) for v in values):
        raise ValueError("Inputs must be finite")
    if viscosity_cst <= 0 or lambda_ratio < 0 or warning_temp_c >= limit_temp_c:
        raise ValueError("Invalid viscosity, lambda, or temperature thresholds")
    film = film_parameter(lambda_ratio)
    if oil_temp_c >= limit_temp_c:
        status = "limit_exceeded"
    elif oil_temp_c >= warning_temp_c or film["regime"] == "boundary":
        status = "inspect"
    else:
        status = "screening_ok"
    return {"viscosity_cst": float(viscosity_cst), "oil_temp_c": float(oil_temp_c),
            "status": status, **film}
