"""Metric ↔ imperial helpers for common gear quantities."""
from math import isfinite


IN_PER_MM = 1.0 / 25.4
MM_PER_IN = 25.4
N_PER_LBF = 4.4482216153
LBF_PER_N = 1.0 / N_PER_LBF
KW_PER_HP = 0.745699872
HP_PER_KW = 1.0 / KW_PER_HP


def mm_to_in(mm: float) -> float:
    if not isfinite(mm):
        raise ValueError("Value must be finite")
    return float(mm * IN_PER_MM)


def in_to_mm(inches: float) -> float:
    if not isfinite(inches):
        raise ValueError("Value must be finite")
    return float(inches * MM_PER_IN)


def module_to_dp(module_mm: float) -> float:
    """Diametral pitch (1/in) from module (mm). DP = 25.4 / m."""
    if not isfinite(module_mm) or module_mm <= 0:
        raise ValueError("Module must be positive")
    return float(25.4 / module_mm)


def dp_to_module(dp: float) -> float:
    if not isfinite(dp) or dp <= 0:
        raise ValueError("DP must be positive")
    return float(25.4 / dp)


def n_to_lbf(force_n: float) -> float:
    if not isfinite(force_n):
        raise ValueError("Value must be finite")
    return float(force_n * LBF_PER_N)


def kw_to_hp(power_kw: float) -> float:
    if not isfinite(power_kw):
        raise ValueError("Value must be finite")
    return float(power_kw * HP_PER_KW)


def mpa_to_psi(mpa: float) -> float:
    if not isfinite(mpa):
        raise ValueError("Value must be finite")
    return float(mpa * 145.0377377)


def convert_design_result(r: dict, to: str = "imperial") -> dict:
    """Convert key geometry/force fields of a design() result dict."""
    if to not in ("imperial", "metric"):
        raise ValueError("to must be 'imperial' or 'metric'")
    if to == "metric":
        return dict(r)  # already metric in this toolkit

    out = {}
    length_keys = [k for k in r if k.endswith("_mm") or k in ("centre_distance_mm",)]
    for k, v in r.items():
        if not isinstance(v, (int, float)):
            out[k] = v
            continue
        if k.endswith("_mm") or k == "centre_distance_mm":
            out[k.replace("_mm", "_in")] = mm_to_in(v)
        elif k.endswith("_MPa"):
            out[k.replace("_MPa", "_psi")] = mpa_to_psi(v)
        elif k.endswith("_N"):
            out[k.replace("_N", "_lbf")] = n_to_lbf(v)
        elif k.endswith("_Nm") or k.endswith("_N.m"):
            # N·m → lbf·in
            out[k + "_lbfin"] = float(v) * LBF_PER_N * MM_PER_IN / 1.0 * 1.0 / 1.0
            out[k + "_lbfin"] = float(v) * 8.85074579
        elif k == "velocity_m_s":
            out["velocity_ft_min"] = float(v) * 196.850394
        else:
            out[k] = v
    if "module" in str(r.keys()):
        pass
    return out
