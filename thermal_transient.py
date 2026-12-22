"""Transient gearbox thermal and operating-condition screening utilities.

These lumped-parameter models are educational screening estimates, not validated
thermal FEA or OEM limits. SI units are used unless noted.
"""
from __future__ import annotations
import math
from typing import Iterable, Dict, Any

def transient_temperature(initial_c: float, ambient_c: float, heat_w: float,
                         thermal_resistance_k_per_w: float,
                         thermal_capacitance_j_per_k: float,
                         duration_s: float, steps: int = 100) -> Dict[str, Any]:
    """Integrate one-node thermal RC model with constant heat input using exact steps."""
    vals = (initial_c, ambient_c, heat_w, thermal_resistance_k_per_w,
            thermal_capacitance_j_per_k, duration_s)
    if not all(math.isfinite(v) for v in vals):
        raise ValueError("Inputs must be finite")
    if heat_w < 0 or thermal_resistance_k_per_w <= 0 or thermal_capacitance_j_per_k <= 0 or duration_s < 0:
        raise ValueError("Heat and duration must be nonnegative; Rth and Cth must be positive")
    if not isinstance(steps, int) or steps < 1:
        raise ValueError("steps must be a positive integer")
    tau = thermal_resistance_k_per_w * thermal_capacitance_j_per_k
    equilibrium = ambient_c + heat_w * thermal_resistance_k_per_w
    dt = duration_s / steps
    temps = [float(initial_c)]
    t = float(initial_c)
    for _ in range(steps):
        t = equilibrium + (t - equilibrium) * math.exp(-dt / tau)
        temps.append(t)
    return {"time_s": [i * dt for i in range(steps + 1)],
            "temperature_c": temps, "final_c": temps[-1],
            "peak_c": max(temps), "equilibrium_c": equilibrium,
            "time_constant_s": tau}

def thermal_limit_status(temperature_c: float, warning_c: float,
                         limit_c: float) -> Dict[str, Any]:
    """Classify temperature against user-supplied thresholds."""
    if not all(math.isfinite(x) for x in (temperature_c, warning_c, limit_c)):
        raise ValueError("Thresholds must be finite")
    if warning_c >= limit_c:
        raise ValueError("warning threshold must be below limit")
    status = "NORMAL" if temperature_c < warning_c else (
        "WARNING" if temperature_c < limit_c else "LIMIT_EXCEEDED")
    return {"status": status, "temperature_c": temperature_c,
            "warning_c": warning_c, "limit_c": limit_c,
            "margin_to_limit_c": limit_c - temperature_c}

def duty_cycle_thermal_load(loads: Iterable[Dict[str, float]]) -> Dict[str, float]:
    """Return time-weighted mean and peak heat from {'heat_w','duration_s'} blocks."""
    blocks = list(loads)
    if not blocks:
        raise ValueError("At least one load block is required")
    total_t = total_energy = peak = 0.0
    for b in blocks:
        q, t = float(b["heat_w"]), float(b["duration_s"])
        if not math.isfinite(q) or not math.isfinite(t) or q < 0 or t <= 0:
            raise ValueError("heat_w must be finite/nonnegative and duration_s positive")
        total_energy += q * t
        total_t += t
        peak = max(peak, q)
    return {"total_duration_s": total_t, "total_heat_energy_j": total_energy,
            "average_heat_w": total_energy / total_t, "peak_heat_w": peak}
