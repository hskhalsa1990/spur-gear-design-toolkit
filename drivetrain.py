"""Planetary stage, shaft keys and bearing selection. Indicative sizing only."""
import math

import gear

# DIN 6885 parallel keys: (largest shaft dia, width b, height h), mm
KEYS = [(8, 2, 2), (10, 3, 3), (12, 4, 4), (17, 5, 5), (22, 6, 6), (30, 8, 7), (38, 10, 8),
        (44, 12, 8), (50, 14, 9), (58, 16, 10), (65, 18, 11), (75, 20, 12), (85, 22, 14),
        (95, 25, 14), (110, 28, 16)]
# 62-series deep groove ball bearings: (name, bore mm, dynamic rating C kN). Typical values.
BEARINGS = [("6200", 10, 5.40), ("6201", 12, 7.28), ("6202", 15, 8.06), ("6203", 17, 9.95),
            ("6204", 20, 13.5), ("6205", 25, 14.8), ("6206", 30, 20.3), ("6207", 35, 27.0),
            ("6208", 40, 32.5), ("6209", 45, 35.1), ("6210", 50, 37.1)]


def planetary(z_sun, z_ring, planets=3, power_kw=5.0, rpm=1440.0, efficiency=0.97):
    """Sun input, carrier output, ring fixed."""
    if z_sun < 1 or z_ring <= z_sun or planets < 2 or power_kw <= 0 or rpm <= 0 or not 0 < efficiency <= 1:
        raise ValueError("need ring > sun > 0, planets >= 2, positive power and rpm")
    if (z_ring - z_sun) % 2:
        raise ValueError("ring minus sun teeth must be even so the planet teeth are whole")
    zp = (z_ring - z_sun) // 2
    ratio = 1 + z_ring / z_sun
    carrier = rpm / ratio
    sun_torque = power_kw * 1000 / (rpm * math.pi / 30)
    warns = []
    if (z_sun + z_ring) % planets:
        warns.append("planets cannot be equally spaced: (sun + ring) is not divisible by planet count")
    if (z_sun + zp) * math.sin(math.pi / planets) <= zp + 2:
        warns.append("neighbouring planet tips collide: use fewer planets")
    if min(z_sun, zp) < 17:
        warns.append("fewer than 17 teeth: undercut risk, consider profile shift")
    return {"planet_teeth": zp, "ratio": ratio, "carrier_rpm": carrier,
            "planet_spin_rpm": carrier - (rpm - carrier) * z_sun / zp,
            "sun_torque_Nm": sun_torque, "carrier_torque_Nm": sun_torque * ratio * efficiency,
            "ring_reaction_torque_Nm": sun_torque * (ratio * efficiency - 1),
            "warnings": warns}


def key_design(torque_nm, shaft_mm, allow_shear_mpa=60.0, allow_bearing_mpa=100.0):
    """Parallel key with rounded ends (form A): total length = working length + width."""
    if min(torque_nm, shaft_mm, allow_shear_mpa, allow_bearing_mpa) <= 0:
        raise ValueError("inputs must be positive")
    if not 6 <= shaft_mm <= 110:
        raise ValueError("shaft diameter must be 6 to 110 mm for the key table")
    b, h = next((b, h) for d, b, h in KEYS if shaft_mm <= d)
    force = 2000 * torque_nm / shaft_mm
    working = max(force / (b * allow_shear_mpa), force / (h / 2 * allow_bearing_mpa))
    return {"width_mm": b, "height_mm": h, "min_length_mm": working + b,
            "too_long": working + b > 1.5 * shaft_mm}


def bearing_select(radial_n, rpm, hours=20000.0, min_bore_mm=10.0):
    """Required dynamic rating from L10 life (ball bearing, radial load only) and the smallest 62-series fit."""
    if min(radial_n, rpm, hours, min_bore_mm) <= 0:
        raise ValueError("inputs must be positive")
    need = radial_n * (60 * rpm * hours / 1e6) ** (1 / 3) / 1000
    for name, bore, c in BEARINGS:
        if bore >= min_bore_mm and c >= need:
            return {"bearing": name, "bore_mm": bore, "required_C_kN": need,
                    "L10_hours": (c * 1000 / radial_n) ** 3 * 1e6 / (60 * rpm)}
    return {"bearing": None, "bore_mm": None, "required_C_kN": need, "L10_hours": None}


def shaft_hardware(r, rpm, span_mm=100.0, hours=20000.0):
    """Bearing and key for both shafts of a gear.design() result."""
    s = gear.shaft_and_bearings(r, span_mm)
    out = {}
    for tag, n in (("pinion", rpm), ("gear", r["gear_rpm"])):
        d = s[f"{tag}_shaft_dia_mm"]
        brg = bearing_select(s["bearing_reaction_N"], n, hours, max(d, 10))
        # key sits on a seat the size of the bearing bore, or the calculated shaft if none fits
        seat = brg["bore_mm"] or max(d, 6)
        key = key_design(r[f"{tag}_torque_Nm"], seat) if seat <= 110 else None
        out[tag] = {"shaft_min_mm": d, "bearing": brg, "key": key}
    return out
