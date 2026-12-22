"""Straight bevel (90 degree shafts) and cylindrical worm drives. Indicative sizing only."""
import math

import gear


def bevel(power_kw=5.0, rpm=1440.0, z1=20, z2=40, module=3.0, face=20.0, allow_mpa=150.0):
    """Straight bevel pair, 20 deg. `module` is at the large end; loads and Lewis use the mean cone."""
    if min(power_kw, rpm, z1, z2, module, face, allow_mpa) <= 0:
        raise ValueError("inputs must be positive")
    g1 = math.atan(z1 / z2)
    g2 = math.pi / 2 - g1
    d1, d2 = module * z1, module * z2
    cone = math.hypot(d1, d2) / 2
    if face >= cone:
        raise ValueError("face width must be smaller than the cone distance")
    dm1 = d1 - face * math.sin(g1)
    v = math.pi * dm1 * rpm / 60000
    wt = power_kw * 1000 / v
    y = min(gear.lewis_y(z1 / math.cos(g1)), gear.lewis_y(z2 / math.cos(g2)))
    stress = (3 + v) / 3 * wt / (face * module * (cone - face / 2) / cone * y)
    sep = wt * math.tan(gear.PHI)
    warns = []
    if face > min(cone / 3, 10 * module):
        warns.append("face width exceeds the usual limit min(cone distance / 3, 10 module)")
    if stress > allow_mpa:
        warns.append("bending stress exceeds the allowable value")
    return {"pinion_pitch_angle_deg": math.degrees(g1), "gear_pitch_angle_deg": math.degrees(g2),
            "cone_distance_mm": cone, "mean_velocity_m_s": v, "tangential_load_N": wt,
            "pinion_radial_N": sep * math.cos(g1), "pinion_axial_N": sep * math.sin(g1),
            "bending_stress_MPa": stress, "safety_factor": allow_mpa / stress, "warnings": warns}


def worm(power_kw=2.0, rpm=1440.0, starts=1, wheel_teeth=40, module=4.0, q=10.0, mu=0.05):
    """Worm driving a wheel. `module` is axial, `q` is worm pitch diameter / module."""
    if min(power_kw, rpm, starts, wheel_teeth, module, q) <= 0 or mu < 0:
        raise ValueError("inputs must be positive (friction may be zero)")
    lead = math.atan(starts / q)
    cos_n = math.cos(math.atan(math.tan(gear.PHI) * math.cos(lead)))    # normal pressure angle, 20 deg axial
    eff = (cos_n - mu * math.tan(lead)) / (cos_n + mu / math.tan(lead))
    if eff <= 0:
        raise ValueError("friction too high: the drive jams")
    d1, d2 = q * module, wheel_teeth * module
    ratio = wheel_teeth / starts
    t1 = power_kw * 1000 / (rpm * math.pi / 30)
    t2 = t1 * ratio * eff
    locking = mu >= cos_n * math.tan(lead)
    warns = []
    if wheel_teeth < 24:
        warns.append("wheel has fewer than 24 teeth: undercut risk")
    if locking:
        warns.append("nominally self-locking: do not rely on this as a brake, vibration can back-drive it")
    return {"ratio": ratio, "lead_angle_deg": math.degrees(lead), "worm_dia_mm": d1, "wheel_dia_mm": d2,
            "centre_distance_mm": (d1 + d2) / 2, "output_rpm": rpm / ratio,
            "sliding_velocity_m_s": math.pi * d1 * rpm / 60000 / math.cos(lead),
            "efficiency": eff, "output_torque_Nm": t2, "wheel_tangential_N": 2000 * t2 / d2,
            "heat_W": power_kw * 1000 * (1 - eff), "self_locking": locking, "warnings": warns}
