"""Search teeth, module and face width for the lightest spur pair that passes."""
import gear


def lightest(power_kw, rpm, ratio, allow_mpa=150.0, min_sf=1.5, min_contact_sf=1.0,
             ratio_tol=0.02, top=5, **kw):
    """Return up to `top` passing designs, lightest first (solid-blank steel mass of both gears)."""
    if ratio < 1 or top < 1 or ratio_tol < 0:
        raise ValueError("ratio must be >= 1, top >= 1 and tolerance >= 0")
    found = []
    for z1 in range(17, 31):
        z2 = max(z1, round(z1 * ratio))
        if abs(z2 / z1 - ratio) / ratio > ratio_tol:
            continue
        for m in gear.STD_MODULES:
            for k in (8, 9, 10, 11, 12):
                r = gear.design(power_kw, rpm, z1, z2, m, k * m, allow_mpa, **kw)
                if r["safety_factor"] >= min_sf and r["contact_safety_factor"] >= min_contact_sf:
                    mass = sum(gear.gear_mass_inertia(z, m, k * m, helix_deg=kw.get("helix_deg", 0.0))["mass_kg"]
                               for z in (z1, z2))
                    found.append({"z1": z1, "z2": z2, "module": m, "face_mm": k * m, "mass_kg": mass,
                                  "centre_mm": r["centre_distance_mm"], "bending_sf": r["safety_factor"],
                                  "pitting_sf": r["contact_safety_factor"]})
                    break   # a wider face on the same teeth and module is only heavier
    return sorted(found, key=lambda d: d["mass_kg"])[:top]
