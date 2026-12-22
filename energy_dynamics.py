"""v28 energy, thermal-cycle and torsional-response screening tools.

These simplified calculations support preliminary engineering only. Validate
loads, geometry, material properties and safety factors against applicable standards.
"""
import math

def gear_energy_and_carbon(power_kw, efficiency, annual_hours, grid_kg_co2_per_kwh=0.7,
                           baseline_efficiency=None):
    """Annual input/output/loss energy and estimated grid emissions."""
    if power_kw <= 0 or annual_hours < 0 or grid_kg_co2_per_kwh < 0:
        raise ValueError("power must be positive; hours and emissions factor nonnegative")
    if not 0 < efficiency <= 1:
        raise ValueError("efficiency must be in (0, 1]")
    input_kwh=power_kw*annual_hours
    output_kwh=input_kwh*efficiency
    loss_kwh=input_kwh-output_kwh
    result={"input_energy_kwh":input_kwh,"output_energy_kwh":output_kwh,
            "loss_energy_kwh":loss_kwh,"estimated_grid_emissions_kg":input_kwh*grid_kg_co2_per_kwh}
    if baseline_efficiency is not None:
        if not 0 < baseline_efficiency <= 1:
            raise ValueError("baseline efficiency must be in (0, 1]")
        saved=power_kw*annual_hours*(efficiency-baseline_efficiency)
        result["energy_saved_vs_baseline_kwh"]=saved
        result["emissions_avoided_vs_baseline_kg"]=saved*grid_kg_co2_per_kwh
    return result

def thermal_cycle_damage(temperature_cycles, reference_cycles, exponent=5.0):
    """Miner-like normalized thermal-fatigue screening contribution per cycle block."""
    if temperature_cycles < 0 or reference_cycles <= 0 or exponent <= 0:
        raise ValueError("cycles must be nonnegative; reference and exponent positive")
    damage=temperature_cycles/reference_cycles
    return {"damage_fraction":damage,"remaining_fraction":max(0.0,1.0-damage),
            "warning":"Linear cycle ratio is a screening proxy; not a validated thermal-fatigue model."}

def torsional_natural_frequency_hz(stiffness_nm_per_rad, inertia_kg_m2):
    """Single-degree-of-freedom torsional natural frequency estimate."""
    if stiffness_nm_per_rad <= 0 or inertia_kg_m2 <= 0:
        raise ValueError("torsional stiffness and inertia must be positive")
    return math.sqrt(stiffness_nm_per_rad/inertia_kg_m2)/(2*math.pi)

def resonance_margin_percent(natural_frequency_hz, excitation_frequency_hz):
    """Absolute frequency separation relative to natural frequency."""
    if natural_frequency_hz <= 0 or excitation_frequency_hz < 0:
        raise ValueError("natural frequency must be positive and excitation nonnegative")
    return 100*abs(natural_frequency_hz-excitation_frequency_hz)/natural_frequency_hz

def gear_oil_change_interval(hours_per_year, severity_factor=1.0, base_interval_hours=4000):
    """Conservative configurable interval suggestion based on duty severity."""
    if hours_per_year < 0 or severity_factor <= 0 or base_interval_hours <= 0:
        raise ValueError("hours/year nonnegative; severity and base interval positive")
    interval=base_interval_hours/severity_factor
    return {"suggested_hours":interval,"suggested_months":12*interval/hours_per_year if hours_per_year else None,
            "note":"Planning suggestion only; follow lubricant OEM and gearbox manufacturer requirements."}
