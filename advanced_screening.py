"""v33 fatigue screening, operating envelope, and rule-based fault triage."""
import math
import csv

def fatigue_life_screening(bending_stress_mpa, allowable_stress_mpa, cycles_per_hour,
                           operating_hours=0, exponent=6.0):
    """Simple stress-life proxy using allowable stress as 1e7-cycle reference.
    Not a material-specific S-N curve or certified life prediction."""
    vals=(bending_stress_mpa,allowable_stress_mpa,cycles_per_hour,operating_hours,exponent)
    if any(not math.isfinite(v) or v<0 for v in vals) or allowable_stress_mpa<=0 or exponent<=0:
        raise ValueError("finite nonnegative inputs required; allowable stress and exponent positive")
    if bending_stress_mpa==0:
        estimated_cycles=float("inf")
    else:
        estimated_cycles=1e7*(allowable_stress_mpa/bending_stress_mpa)**exponent
    estimated_hours=estimated_cycles/cycles_per_hour if cycles_per_hour>0 else float("inf")
    consumed=operating_hours/estimated_hours if math.isfinite(estimated_hours) and estimated_hours>0 else 0.0
    return {"estimated_reference_cycles":estimated_cycles,"estimated_hours":estimated_hours,
            "screening_damage_fraction":consumed,"remaining_hours_proxy":max(0.0,estimated_hours-operating_hours),
            "status":"review" if consumed>=0.8 else "monitor" if consumed>=0.5 else "within screening range",
            "disclaimer":"Generic stress-life proxy only; use material-specific S-N data, load spectrum and validated standards for design life."}

def operating_envelope(power_kw, rpm, ambient_c, max_power_kw, min_rpm, max_rpm,
                       max_ambient_c):
    vals=(power_kw,rpm,ambient_c,max_power_kw,min_rpm,max_rpm,max_ambient_c)
    if any(not math.isfinite(v) for v in vals) or power_kw<0 or rpm<0 or max_power_kw<=0 or min_rpm<0 or max_rpm<=min_rpm:
        raise ValueError("invalid operating envelope values")
    checks={"power_ok":power_kw<=max_power_kw,"speed_ok":min_rpm<=rpm<=max_rpm,
            "ambient_ok":ambient_c<=max_ambient_c}
    return {"checks":checks,"within_envelope":all(checks.values()),
            "violations":[k.replace("_ok","") for k,v in checks.items() if not v]}

def fault_triage(vibration_rms_mm_s, bearing_temp_c, oil_debris_level,
                 vibration_limit=4.5, temperature_limit=90, debris_limit=1.0):
    """Transparent symptom-to-inspection suggestions; not automated diagnosis."""
    vals=(vibration_rms_mm_s,bearing_temp_c,oil_debris_level,vibration_limit,temperature_limit,debris_limit)
    if any(not math.isfinite(v) or v<0 for v in vals) or min(vibration_limit,temperature_limit,debris_limit)<=0:
        raise ValueError("sensor values nonnegative and limits positive")
    causes=[]
    if vibration_rms_mm_s>vibration_limit:
        causes.append({"symptom":"high_vibration","possible_sources":["misalignment","looseness","gear mesh wear","unbalance"],"action":"Check trend, alignment, mounting and mesh inspection."})
    if bearing_temp_c>temperature_limit:
        causes.append({"symptom":"high_bearing_temperature","possible_sources":["poor_lubrication","overload","bearing_damage"],"action":"Verify oil level/grade, load and bearing condition."})
    if oil_debris_level>debris_limit:
        causes.append({"symptom":"high_oil_debris","possible_sources":["gear_tooth_wear","bearing_wear","contamination"],"action":"Take oil sample and inspect filters and wear surfaces."})
    return {"alerts":causes,"priority":"urgent_inspection" if len(causes)>=2 else "inspect" if causes else "routine",
            "disclaimer":"Rule-based triage only; confirm with qualified inspection and sensor trends."}

def export_screening_csv(path, results):
    """Export a list of flat screening-result dictionaries to CSV."""
    if not results or any(not isinstance(r,dict) for r in results):
        raise ValueError("results must be a nonempty list of dictionaries")
    fields=list(dict.fromkeys(k for r in results for k in r))
    with open(path,"w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader(); writer.writerows(results)
    return path
