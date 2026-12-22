"""v27 reliability, vibration and maintenance screening utilities."""
import math
from datetime import date

def bearing_l10_hours(dynamic_rating_kn, equivalent_load_kn, rpm, exponent=3.0):
    """Basic bearing L10 life in hours; exponent 3 for ball, 10/3 for roller."""
    if min(dynamic_rating_kn, equivalent_load_kn, rpm, exponent) <= 0:
        raise ValueError("rating, load, rpm and exponent must be positive")
    return (dynamic_rating_kn/equivalent_load_kn)**exponent * 1e6/(60*rpm)

def shaft_critical_speed_rpm(shaft_diameter_mm, span_mm, elastic_modulus_gpa=200, density_kg_m3=7850, end_factor=1.0):
    """First bending critical speed estimate for a simply supported solid shaft."""
    if min(shaft_diameter_mm, span_mm, elastic_modulus_gpa, density_kg_m3, end_factor) <= 0:
        raise ValueError("all inputs must be positive")
    d=shaft_diameter_mm/1000; L=span_mm/1000; E=elastic_modulus_gpa*1e9
    I=math.pi*d**4/64; A=math.pi*d**2/4
    omega=math.pi**2*math.sqrt(E*I/(density_kg_m3*A*L**4))*end_factor
    return omega*60/(2*math.pi)

def vibration_orders(rpm, tooth_count, harmonics=5):
    """Shaft 1x/2x/3x, gear mesh frequency and harmonics."""
    if rpm <= 0 or tooth_count <= 0 or harmonics < 1:
        raise ValueError("rpm, tooth count and harmonics must be positive")
    shaft=rpm/60; mesh=tooth_count*shaft
    return {"shaft_1x_hz":shaft,"shaft_2x_hz":2*shaft,"shaft_3x_hz":3*shaft,"mesh_hz":mesh,"mesh_harmonics_hz":[mesh*i for i in range(1,harmonics+1)]}

def maintenance_risk_score(vibration_rms, baseline_rms, oil_temp_c, temp_limit_c, backlash_mm, backlash_limit_mm, debris_detected=False):
    """Rule-based 0-100 condition screening score, not a fault diagnosis."""
    if min(vibration_rms,baseline_rms,temp_limit_c,backlash_mm,backlash_limit_mm) < 0: raise ValueError("measurements and limits must be nonnegative")
    if baseline_rms == 0 or temp_limit_c <= 0 or backlash_limit_mm <= 0: raise ValueError("baseline and limits must be positive")
    score=0; flags=[]; vr=vibration_rms/baseline_rms
    if vr>=2: score+=35; flags.append("Vibration >= 2x baseline")
    elif vr>=1.5: score+=20; flags.append("Vibration >= 1.5x baseline")
    if oil_temp_c>=temp_limit_c: score+=30; flags.append("Oil temperature at/above limit")
    elif oil_temp_c>=temp_limit_c-10: score+=15; flags.append("Oil temperature near limit")
    br=backlash_mm/backlash_limit_mm
    if br>=1: score+=25; flags.append("Backlash at/above limit")
    elif br>=.8: score+=10; flags.append("Backlash near limit")
    if debris_detected: score+=20; flags.append("Debris detected in oil")
    score=min(100,score); level="LOW" if score<25 else "MODERATE" if score<50 else "HIGH" if score<75 else "CRITICAL"
    return {"score":score,"level":level,"flags":flags,"recommendation":"Inspect and trend measurements; score is a screening aid, not a diagnosis."}

def inspection_record(gear_id, measured_backlash_mm, vibration_rms, oil_temp_c, notes="", inspection_date=None):
    """Create a portable maintenance record dictionary."""
    if min(measured_backlash_mm,vibration_rms)<0: raise ValueError("backlash and vibration must be nonnegative")
    return {"date":inspection_date or date.today().isoformat(),"gear_id":str(gear_id),"backlash_mm":float(measured_backlash_mm),"vibration_rms":float(vibration_rms),"oil_temp_c":float(oil_temp_c),"notes":str(notes)}
