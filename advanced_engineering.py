"""Additional engineering screening utilities for Spur Gear Toolkit.

These are first-pass estimates, not standards-compliant certification.
"""
import math

def load_spectrum(power_kw, rpm, duty_fractions, service_factor=1.0):
    """Compute time-weighted equivalent torque and RMS power for duty segments.

    duty_fractions is an iterable of (fraction_of_time, torque_multiplier).
    """
    if power_kw <= 0 or rpm <= 0 or service_factor <= 0:
        raise ValueError("power, rpm and service factor must be positive")
    rows = list(duty_fractions)
    if not rows or any(f < 0 or k < 0 for f, k in rows):
        raise ValueError("duty fractions and multipliers must be nonnegative")
    total = sum(f for f, _ in rows)
    if not math.isclose(total, 1.0, rel_tol=0, abs_tol=1e-6):
        raise ValueError("duty fractions must sum to 1.0")
    nominal = power_kw * 9550 / rpm
    eq = nominal * service_factor * math.sqrt(sum(f * k*k for f, k in rows))
    return {"nominal_torque_Nm": nominal, "equivalent_torque_Nm": eq,
            "equivalent_power_kw": eq * rpm / 9550,
            "peak_torque_Nm": nominal * service_factor * max(k for _, k in rows)}

def thermal_screen(power_kw, efficiency, cooling_area_m2, overall_ht_w_m2k=25.0,
                   ambient_c=25.0):
    """Simple steady-state heat rejection screen: ΔT = losses/(U*A)."""
    if power_kw <= 0 or not 0 < efficiency <= 1 or cooling_area_m2 <= 0 or overall_ht_w_m2k <= 0:
        raise ValueError("power/area/U must be positive and efficiency in (0, 1]")
    losses = power_kw * 1000 * (1-efficiency)
    rise = losses / (overall_ht_w_m2k * cooling_area_m2)
    return {"loss_heat_W": losses, "estimated_temp_rise_C": rise,
            "estimated_oil_or_housing_temp_C": ambient_c + rise,
            "warning": "Screening estimate only; actual gearbox heat transfer and oil limits require validation."}

def tolerance_stack(nominal_backlash_mm, gear_tol_mm, pinion_tol_mm,
                   centre_distance_tol_mm, pressure_angle_deg=20.0):
    """Worst-case backlash range estimate using simple geometric stack-up."""
    if nominal_backlash_mm < 0 or min(gear_tol_mm, pinion_tol_mm, centre_distance_tol_mm) < 0:
        raise ValueError("backlash and tolerances must be nonnegative")
    if not 0 < pressure_angle_deg < 45:
        raise ValueError("pressure angle must be between 0 and 45 degrees")
    centre_effect = 2 * centre_distance_tol_mm * math.tan(math.radians(pressure_angle_deg))
    stack = gear_tol_mm + pinion_tol_mm + centre_effect
    return {"nominal_backlash_mm": nominal_backlash_mm,
            "estimated_min_mm": max(0.0, nominal_backlash_mm-stack),
            "estimated_max_mm": nominal_backlash_mm+stack,
            "worst_case_stack_mm": stack}

def mesh_frequency_hz(teeth, rpm):
    if teeth <= 0 or rpm <= 0:
        raise ValueError("teeth and rpm must be positive")
    return teeth * rpm / 60.0
