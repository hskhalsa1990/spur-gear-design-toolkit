"""Spur gear pair design: 20 degree full-depth involute, metric module.

Checks Lewis bending stress (Barth velocity factor), Hertz contact (pitting)
stress, geometry, forces, contact ratio, design warnings, module optimiser,
and DXF export of the tooth outline.
"""
import argparse
import json
import math
import random
import struct

PHI = math.radians(20)
STD_MODULES = [1, 1.25, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10, 12, 16, 20]

# name: (allowable bending MPa, allowable contact MPa, Young's modulus GPa)
MATERIALS = {
    "Cast iron GG25": (60, 400, 110),
    "Phosphor bronze": (90, 400, 105),
    "Steel C45 normalised": (150, 550, 206),
    "Steel 42CrMo4 Q&T": (220, 750, 206),
    "Steel 20MnCr5 case-hardened": (300, 1200, 206),
}
POISSON = 0.3


def lewis_y(z):
    """Lewis form factor (approximation), for 17 teeth or more."""
    if z < 17:
        raise ValueError("teeth must be 17 or more (undercut risk)")
    return math.pi * (0.154 - 0.912 / z)


def design(power_kw, rpm, z1, z2, module, face, allow_mpa, *,
           service_factor=1.0, allow_contact_mpa=550.0, young_gpa=206.0, efficiency=0.98,
           helix_deg=0.0, x1=0.0, x2=0.0):
    """Size a gear pair. `module` is the normal module. helix_deg > 0 gives helical gears.

    Returns a dict of floats (original keys kept). Helical rating is simplified: Lewis on the
    virtual tooth count z/cos^3(beta), Hertz at the transverse pressure angle, no load-sharing credit.
    """
    if min(power_kw, rpm, module, face, allow_mpa, allow_contact_mpa, young_gpa, service_factor) <= 0:
        raise ValueError("inputs must be positive")
    if not 0 < efficiency <= 1:
        raise ValueError("efficiency must be in (0, 1]")
    if not 0 <= helix_deg <= 45:
        raise ValueError("helix angle must be between 0 and 45 degrees")
    if not (-1 <= x1 <= 1 and -1 <= x2 <= 1):
        raise ValueError("profile shifts must be between -1 and 1")
    beta = math.radians(helix_deg)
    cb = math.cos(beta)
    phit = math.atan(math.tan(PHI) / cb)                # transverse pressure angle
    mt = module / cb                                    # transverse module
    y1, y2 = lewis_y(z1 / cb ** 3), lewis_y(z2 / cb ** 3)
    d1, d2 = mt * z1, mt * z2
    v = math.pi * d1 * rpm / 60000                      # m/s
    wt = power_kw * 1000 / v                            # N
    kv = (3 + v) / 3                                    # Barth factor, cut teeth
    load = service_factor * kv * wt
    s1, s2 = (load / (face * module * y) for y in (y1, y2))
    stress = max(s1, s2)                                # MPa
    a = (d1 + d2) / 2
    path = sum(math.sqrt((d / 2 + module) ** 2 - (d / 2 * math.cos(phit)) ** 2) for d in (d1, d2))
    eps_t = (path - a * math.sin(phit)) / (math.pi * mt * math.cos(phit))
    eps_b = face * math.sin(beta) / (math.pi * module)  # axial (face) overlap
    # Hertz contact stress at the pitch point (Buckingham)
    # Working pitch with profile shift: cos(phi_w) = a_std cos(phi_t) / a_w, a_w = a_std + m (x1 + x2).
    # With x1 = x2 = 0 this reduces to the standard pitch circles, so the results are unchanged.
    aw = a + mt * (x1 + x2)
    cos_w = a * math.cos(phit) / aw
    phiw = math.acos(cos_w)
    rho1 = (d1 / 2) * math.cos(phit) * math.tan(phiw)                  # radius of curvature at pitch point
    rho2 = (d2 / 2) * math.cos(phit) * math.tan(phiw)
    inv_rho = 1 / rho1 + 1 / rho2
    e_term = 2 * (1 - POISSON ** 2) / (young_gpa * 1000)
    hertz = math.sqrt(load * inv_rho / (math.pi * face * cos_w * e_term))
    torque1 = power_kw * 1000 / (2 * math.pi * rpm / 60)      # N.m
    ratio = z2 / z1
    return {"ratio": ratio, "pitch_dia_pinion_mm": d1, "pitch_dia_gear_mm": d2,
            "centre_distance_mm": aw, "velocity_m_s": v, "tangential_load_N": wt,
            "bending_stress_MPa": stress, "safety_factor": allow_mpa / stress,
            "contact_ratio": eps_t + eps_b,
            "contact_stress_MPa": hertz, "contact_safety_factor": allow_contact_mpa / hertz,
            "radial_load_N": wt * math.tan(PHI) / cb, "normal_load_N": wt / (math.cos(PHI) * cb),
            "pinion_torque_Nm": torque1, "gear_torque_Nm": torque1 * ratio * efficiency,
            "gear_rpm": rpm / ratio, "power_loss_W": power_kw * 1000 * (1 - efficiency),
            "tip_dia_pinion_mm": d1 + 2 * module, "tip_dia_gear_mm": d2 + 2 * module,
            "root_dia_pinion_mm": d1 - 2.5 * module, "root_dia_gear_mm": d2 - 2.5 * module,
            "base_dia_pinion_mm": d1 * math.cos(phit), "base_dia_gear_mm": d2 * math.cos(phit),
            "whole_depth_mm": 2.25 * module, "circular_pitch_mm": math.pi * module,
            "face_to_module": face / module,
            "helix_angle_deg": helix_deg, "axial_load_N": wt * math.tan(beta),
            "transverse_contact_ratio": eps_t, "axial_overlap": eps_b}


def materials_that_pass(power_kw, rpm, z1, z2, module, face, min_sf=1.5, min_contact_sf=1.0, **kw):
    """Library materials meeting both safety factors, weakest (cheapest-first order) to strongest."""
    out = []
    for name, (bend, cont, e) in sorted(MATERIALS.items(), key=lambda kv: kv[1][0]):
        r = design(power_kw, rpm, z1, z2, module, face, bend,
                   **{**kw, "allow_contact_mpa": cont, "young_gpa": e})
        if r["safety_factor"] >= min_sf and r["contact_safety_factor"] >= min_contact_sf:
            out.append((name, r["safety_factor"], r["contact_safety_factor"]))
    return out


def warnings(r, min_sf=1.5):
    """Human-readable design warnings for a design() result."""
    w = []
    if r["safety_factor"] < min_sf:
        w.append(f"Bending safety factor {r['safety_factor']:.2f} is below {min_sf}.")
    if r["contact_safety_factor"] < 1.0:
        w.append(f"Pitting: contact stress {r['contact_stress_MPa']:.0f} MPa exceeds the allowable.")
    elif r["contact_safety_factor"] < 1.2:
        w.append("Pitting safety factor is marginal (< 1.2).")
    if r["contact_ratio"] < 1.2:
        w.append(f"Contact ratio {r['contact_ratio']:.2f} is low; aim for 1.4 or more.")
    if not 6 <= r["face_to_module"] <= 16:
        w.append(f"Face width is {r['face_to_module']:.1f} x module; 6 to 16 is typical (9 to 14 ideal).")
    if r["velocity_m_s"] > 20:
        w.append("Pitch velocity above 20 m/s: use ground teeth and a better velocity factor.")
    if r["helix_angle_deg"] > 25:
        w.append("Helix angle above 25 deg gives large axial thrust; 8 to 20 deg is typical.")
    if r["helix_angle_deg"] > 0 and r["axial_overlap"] < 1:
        w.append("Axial overlap below 1: widen the face for smooth helical action.")
    if r["ratio"] > 8:
        w.append("Ratio above 8 is better split into two stages.")
    return w


def suggest(power_kw, rpm, z1, z2, face_ratio=10, allow_mpa=150, min_sf=1.5, **kw):
    """Smallest standard module (face = face_ratio x m) meeting bending and pitting limits."""
    for m in STD_MODULES:
        r = design(power_kw, rpm, z1, z2, m, face_ratio * m, allow_mpa, **kw)
        if r["safety_factor"] >= min_sf and r["contact_safety_factor"] >= 1.0:
            return m, face_ratio * m, r
    return None


def _inv(rb, rad):
    return math.tan(math.acos(rb / rad)) - math.acos(rb / rad)


def profile(z, module, n=12, fillet=0.3):
    """(x, y) outline of an involute gear.

    The root is a true root-circle arc, and each tooth foot is blended with a quadratic-Bezier fillet of
    about `fillet` x module (set fillet=0 for the plain chord-root outline).
    """
    r = module * z / 2
    rb, ra, rf = r * math.cos(PHI), r + module, r - 1.25 * module
    inv = lambda rad: _inv(rb, rad)
    half = math.pi / (2 * z) + inv(r)
    fa = lambda q: -(half - inv(max(q, rb)))              # flank angle (radial below the base circle)
    start = max(rb, rf)
    radii = [start + (ra - start) * i / n for i in range(n + 1)]
    cart = lambda q, t: (q * math.cos(t), q * math.sin(t))
    if fillet <= 0:
        flank = [(rf, fa(start))] + [(q, fa(q)) for q in radii if q > rf + 1e-9 or q == radii[0] and start > rf]
        if start == rf:
            flank = [(q, fa(q)) for q in radii]
        tooth = [cart(q, t) for q, t in flank + [(q, -t) for q, t in reversed(flank)]]
        gap = []
    else:
        rho = min(fillet * module, 0.45 * (ra - rf))
        qb = rf + rho
        s_ang, delta = fa(rf), rho / rf
        pa, ps, pb = cart(rf, s_ang - delta), cart(rf, s_ang), cart(qb, fa(qb))
        bez = [tuple((1 - u) ** 2 * pa[i] + 2 * u * (1 - u) * ps[i] + u * u * pb[i] for i in (0, 1))
               for u in (j / 4 for j in range(5))]
        up = [cart(q, fa(q)) for q in radii if q > qb + 1e-9]
        left = bez + up                                      # root corner -> flank -> tip (one side)
        mirror = lambda pts: [(x, -y) for x, y in pts]
        tooth = left + mirror(left)[::-1]
        span = 2 * math.pi / z - 2 * (-s_ang + delta)        # root-arc angle between feet
        t0 = -s_ang + delta
        gap = [cart(rf, t0 + span * i / 4) for i in range(1, 4)]
    out = []
    for k in range(z):
        c, s_ = math.cos(2 * math.pi * k / z), math.sin(2 * math.pi * k / z)
        out += [(x * c - y * s_, x * s_ + y * c) for x, y in tooth + gap]
    return out


def mesh_profiles(z1, z2, module, angle=0.0, n=12, fillet=0.3):
    """Outlines of pinion (at origin) and gear (at centre distance) meshing, pinion turned by `angle` rad."""
    a = module * (z1 + z2) / 2

    def turn(pts, t, dx):
        c, s = math.cos(t), math.sin(t)
        return [(x * c - y * s + dx, x * s + y * c) for x, y in pts]
    p1 = turn(profile(z1, module, n, fillet), angle, 0)
    p2 = turn(profile(z2, module, n, fillet), math.pi + math.pi / z2 - angle * z1 / z2, a)
    return p1, p2


def to_dxf(points, layer="GEAR"):
    """Closed polyline as an ASCII DXF (R12) string."""
    out = ["0", "SECTION", "2", "ENTITIES", "0", "POLYLINE", "8", layer, "66", "1", "70", "1"]
    for x, y in points:
        out += ["0", "VERTEX", "8", layer, "10", f"{x:.4f}", "20", f"{y:.4f}"]
    out += ["0", "SEQEND", "0", "ENDSEC", "0", "EOF"]
    return "\n".join(out) + "\n"


def shaft_and_bearings(r, span_mm=100.0, allow_shear_mpa=40.0):
    """Pinion/gear shaft diameters (torsion + bending, gear mid-span) and bearing reactions.

    Uses the maximum-shear theory: d = (16/(pi*tau) * sqrt(M^2 + T^2))^(1/3). Indicative only.
    """
    if span_mm <= 0 or allow_shear_mpa <= 0:
        raise ValueError("span and allowable shear must be positive")
    res = math.hypot(r["tangential_load_N"], r["radial_load_N"])     # resultant on each shaft, N
    fa = r["axial_load_N"]
    out = {"resultant_load_N": res, "bearing_reaction_N": res / 2, "shaft_span_mm": span_mm,
           "axial_thrust_N": fa}
    for tag, t, d in (("pinion", r["pinion_torque_Nm"], r["pitch_dia_pinion_mm"]),
                      ("gear", r["gear_torque_Nm"], r["pitch_dia_gear_mm"])):
        m_nmm = math.hypot(r["tangential_load_N"] * span_mm / 4,
                           r["radial_load_N"] * span_mm / 4 + fa * d / 4)   # worst case, two planes
        out[f"{tag}_shaft_dia_mm"] = (16 / (math.pi * allow_shear_mpa) * math.hypot(m_nmm, t * 1000)) ** (1 / 3)
    return out


def backlash(r):
    """Recommended minimum normal backlash (mm), DIN 3967-style estimate."""
    m = r["circular_pitch_mm"] / math.pi
    return 2 / 3 * (0.06 + 0.0005 * r["centre_distance_mm"] + 0.03 * m)


def life_hours(r, rpm, allow_mpa, allow_contact_mpa, exponent=8.5, knee=1e7, cap=1e9):
    """Indicative life in hours from a Basquin-type S-N line through the endurance knee (1e7 cycles).

    Returns (bending_hours, pitting_hours) for the pinion; capped at `cap` hours.
    """
    def hours(sf):
        return min(knee * sf ** exponent / (60 * rpm), cap)
    return hours(r["safety_factor"]), hours(r["contact_safety_factor"])


def min_profile_shift(z):
    """Smallest profile shift coefficient x that avoids undercut (20 deg, full depth)."""
    return max(0.0, (17 - z) / 17)


def to_stl(z, module, face, helix_deg=0.0, bore=0.0, slices=None, n=8):
    """Binary STL (bytes) of an extruded gear; helical gears are twisted along the face.

    `module` is the normal module; the transverse outline uses module/cos(helix). `bore` (mm) cuts a
    round hole. Units are mm, gear axis is +Z, base at z = 0.
    """
    if face <= 0 or bore < 0:
        raise ValueError("face must be positive and bore not negative")
    beta = math.radians(helix_deg)
    mt = module / math.cos(beta)
    pts = profile(z, mt, n)
    rp = mt * z / 2
    layers = slices or (1 if helix_deg == 0 else 16)
    if bore >= 2 * min(math.hypot(*p) for p in pts):
        raise ValueError("bore is larger than the root circle")

    def ring(k):
        h = face * k / layers
        t = h * math.tan(beta) / rp
        c, s_ = math.cos(t), math.sin(t)
        return [(x * c - y * s_, x * s_ + y * c, h) for x, y in pts]

    angs = []
    for x, y in pts:                      # strictly increasing angles (flank points can share one)
        a_ = math.atan2(y, x)
        while angs and a_ < angs[-1] - math.pi:
            a_ += 2 * math.pi
        angs.append(max(a_, angs[-1] + 2e-3) if angs else a_)

    def circle(h, t):
        return [(bore / 2 * math.cos(a_ + t), bore / 2 * math.sin(a_ + t), h) for a_ in angs]

    tris = []

    def quad(a, b, c, d):          # counter-clockwise a,b,c,d seen from outside
        tris.extend([(a, b, c), (a, c, d)])

    rings = [ring(k) for k in range(layers + 1)]
    m = len(pts)
    for k in range(layers):
        for i in range(m):
            j = (i + 1) % m
            quad(rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i])
    for top, h in ((True, face), (False, 0.0)):
        outer = rings[-1] if top else rings[0]
        inner = circle(h, 0.0) if bore else None
        for i in range(m):
            j = (i + 1) % m
            if inner:
                a, b, c, d = outer[i], outer[j], inner[j], inner[i]
                tris.extend([(a, b, c), (a, c, d)] if top else [(a, c, b), (a, d, c)])
            else:
                ctr = (0.0, 0.0, h)
                tris.append((ctr, outer[i], outer[j]) if top else (ctr, outer[j], outer[i]))
    if bore:
        lo, hi = circle(0.0, 0.0), circle(face, 0.0)
        for i in range(m):
            j = (i + 1) % m
            quad(lo[j], lo[i], hi[i], hi[j])        # wall faces the axis
    out = bytearray(b"spur gear toolkit".ljust(80, b" ") + struct.pack("<I", len(tris)))
    for a, b, c in tris:
        u = [b[i] - a[i] for i in range(3)]
        v = [c[i] - a[i] for i in range(3)]
        nx, ny, nz = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        L = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        out += struct.pack("<12fH", nx / L, ny / L, nz / L, *a, *b, *c, 0)
    return bytes(out)


def reliability(r, allow_mpa, allow_contact_mpa, n=20000, cv_load=0.15, cv_strength=0.10, seed=1):
    """Monte Carlo failure probability: lognormal load scatter, normal strength scatter.

    Contact stress scales with sqrt(load). Returns dict with failure probabilities and reliability.
    """
    rnd = random.Random(seed)
    sig_ln = math.sqrt(math.log(1 + cv_load ** 2))
    fb = fp = fe = 0
    for _ in range(n):
        lf = math.exp(rnd.gauss(-sig_ln ** 2 / 2, sig_ln))            # mean load factor 1
        b = r["bending_stress_MPa"] * lf > allow_mpa * rnd.gauss(1, cv_strength)
        p = r["contact_stress_MPa"] * math.sqrt(lf) > allow_contact_mpa * rnd.gauss(1, cv_strength)
        fb += b; fp += p; fe += (b or p)
    return {"pf_bending": fb / n, "pf_pitting": fp / n, "pf_any": fe / n, "reliability": 1 - fe / n}


def thermal(r, housing_area_m2=0.5, h_w_m2k=15.0, ambient_c=30.0):
    """Steady-state oil/housing temperature from mesh power loss (natural convection)."""
    if housing_area_m2 <= 0 or h_w_m2k <= 0:
        raise ValueError("area and heat-transfer coefficient must be positive")
    rise = r["power_loss_W"] / (h_w_m2k * housing_area_m2)
    return {"temp_rise_C": rise, "steady_temp_C": ambient_c + rise}


def duty_cycle_life(duty, z1, z2, module, face, allow_mpa, *, exponent=8.5, knee=1e7, cap=1e9, **kw):
    """Miner's-rule life (hours) for a load spectrum.

    `duty` is a list of (time_fraction, power_kw, pinion_rpm). Fractions are normalised. Each segment is
    rated with design(); damage per hour = 60*rpm / N, where N = knee * SF**exponent cycles.
    Returns {"bending_h", "pitting_h", "segments": [...]}.
    """
    if not duty:
        raise ValueError("duty cycle is empty")
    total = sum(f for f, _, _ in duty)
    if total <= 0 or any(f < 0 for f, _, _ in duty):
        raise ValueError("time fractions must be non-negative and sum above zero")
    acc = {"safety_factor": 0.0, "contact_safety_factor": 0.0}
    segs = []
    for f, p, n in duty:
        r = design(p, n, z1, z2, module, face, allow_mpa, **kw)
        w = f / total
        for key in acc:
            acc[key] += w * 60 * n / (knee * r[key] ** exponent)
        segs.append({"weight": w, "power_kw": p, "rpm": n, "bending_sf": r["safety_factor"],
                     "pitting_sf": r["contact_safety_factor"]})
    hours = lambda rate: min(1 / rate, cap) if rate > 0 else cap
    return {"bending_h": hours(acc["safety_factor"]), "pitting_h": hours(acc["contact_safety_factor"]),
            "segments": segs}


def find_teeth(ratio, z_min=17, z_max=100, tol=0.02, top=8):
    """Tooth-count pairs close to a target ratio, best first. Coprime pairs (hunting tooth) win ties.

    Returns [(z1, z2, ratio, error_percent, coprime)], keeping pairs within `tol` (relative).
    """
    if ratio <= 0 or z_min < 17 or z_max < z_min:
        raise ValueError("need ratio > 0 and 17 <= z_min <= z_max")
    out = []
    for z1 in range(z_min, z_max + 1):
        z2 = round(z1 * ratio)
        if z_min <= z2 <= z_max:
            err = abs(z2 / z1 - ratio) / ratio
            if err <= tol:
                out.append((z1, z2, z2 / z1, 100 * err, math.gcd(z1, z2) == 1))
    out.sort(key=lambda t: (round(t[3], 3), not t[4], t[0] + t[1]))
    return out[:top]


def sweep(power_kw, rpm, z1, z2, modules, faces, allow_mpa, **kw):
    """Grid of design results over modules x face widths (list of dicts incl. module and face)."""
    return [{"module": m, "face_mm": b, **design(power_kw, rpm, z1, z2, m, b, allow_mpa, **kw)}
            for m in modules for b in faces]


def sweep_csv(rows):
    """CSV text for sweep() rows."""
    keys = list(rows[0])
    return ",".join(keys) + "\n" + "\n".join(",".join(f"{r[k]:.4f}" for k in keys) for r in rows) + "\n"


def two_stage(power_kw, rpm, total_ratio, z_pinion=20, module=3, face=30, allow_mpa=150, **kw):
    """Split a total ratio into two near-equal stages; returns [stage1, stage2] design dicts.

    Stage 2 uses the same module and face width unless you rerun with other values.
    """
    if total_ratio <= 1:
        raise ValueError("total ratio must exceed 1")
    stage = math.sqrt(total_ratio)
    z2 = max(17, round(z_pinion * stage))
    s1 = design(power_kw, rpm, z_pinion, z2, module, face, allow_mpa, **kw)
    z4 = max(17, round(z_pinion * total_ratio / (z2 / z_pinion)))
    s2 = design(power_kw * kw.get("efficiency", 0.98), rpm / s1["ratio"], z_pinion, z4,
                module, face, allow_mpa, **kw)
    s1["teeth"], s2["teeth"] = (z_pinion, z2), (z_pinion, z4)
    s1["total_ratio"] = s2["total_ratio"] = s1["ratio"] * s2["ratio"]
    return [s1, s2]


def gear_mass_inertia(z, module, face, bore=0.0, helix_deg=0.0, density=7850.0, n=12):
    """Mass (kg) and polar moment of inertia (kg.m^2) of a solid gear blank with an optional bore.

    The outline area comes from the shoelace formula on profile(); the inertia treats the blank as a
    disk of equal area (approximation, good to a few percent for typical gears). Units: mm in, SI out.
    """
    if face <= 0 or bore < 0 or density <= 0:
        raise ValueError("face and density must be positive, bore not negative")
    mt = module / math.cos(math.radians(helix_deg))
    pts = profile(z, mt, n)
    area = abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))) / 2  # mm^2
    area_net = area - math.pi * (bore / 2) ** 2
    if area_net <= 0:
        raise ValueError("bore is larger than the gear outline")
    mass = density * area_net * face * 1e-9                                  # kg
    r_eq = math.sqrt(area / math.pi)                                         # mm
    ri = bore / 2
    inertia = 0.5 * mass * ((r_eq * 1e-3) ** 2 + (ri * 1e-3) ** 2)           # kg.m^2
    return {"mass_kg": mass, "inertia_kg_m2": inertia, "outline_area_mm2": area}


def span_measurement(z, module, k, helix_deg=0.0):
    """Base tangent (span) measurement W_k over k teeth, standard 20 deg involute, x = 0 (mm).

    W_k = m_t cos(phi_t) [ (k - 0.5) pi + z inv(phi_t) ], measured in the normal plane
    (normal module and pressure angle, transverse involute function for helical gears). Used for quality checks with a micrometer over the teeth.
    """
    if not 2 <= k <= z:
        raise ValueError("k must be between 2 and z")
    beta = math.radians(helix_deg)
    mt = module / math.cos(beta)
    phit = math.atan(math.tan(PHI) / math.cos(beta))
    inv_phi = math.tan(phit) - phit
    return module * math.cos(PHI) * ((k - 0.5) * math.pi + z * inv_phi)    # normal plane


def teeth_for_span(z, module, helix_deg=0.0):
    """Recommended number of teeth k for span measurement (closest to z/9 + 0.5, the usual rule)."""
    return max(2, min(z, round(z / 9 + 0.5)))


def shifted_geometry(z, module, x=0.0):
    """Profile-shift geometry for one gear (20 deg, full depth): tip, root, base diameters (mm).

    x is the profile shift coefficient (positive moves the rack away from the gear centre).
    Tip = m (z + 2 (1 + x)); root = m (z - 2 (1.25 - x)); base = m z cos(20 deg). Pitch dia is unchanged.
    Lewis bending and Hertz are NOT re-rated for x here: use the result for geometry and fit checks.
    """
    if z < 6 or module <= 0:
        raise ValueError("need z >= 6 and module > 0")
    if not -1.0 <= x <= 1.0:
        raise ValueError("profile shift must be between -1 and 1")
    d = module * z
    return {"pitch_dia_mm": d, "tip_dia_mm": module * (z + 2 * (1 + x)),
            "root_dia_mm": module * (z - 2 * (1.25 - x)), "base_dia_mm": d * math.cos(PHI),
            "undercut": x < min_profile_shift(z) - 1e-9}


def shifted_centre_distance(z1, z2, module, x1=0.0, x2=0.0):
    """Centre distance (mm) with profile shifts: a = m (z1 + z2) / 2 + m (x1 + x2)."""
    if module <= 0:
        raise ValueError("module must be positive")
    return module * (z1 + z2) / 2 + module * (x1 + x2)


def shift_for_centre(z1, z2, module, centre_mm):
    """Sum of profile shifts (x1 + x2) that gives a wanted centre distance. Split it between the gears as needed."""
    return centre_mm / module - (z1 + z2) / 2


def lubrication(r, face_mm, viscosity_cp, ra_um=0.8, young_gpa=206.0, alpha_pa=2.2e-8, helix_deg=None):
    """EHL minimum film thickness at the pitch point (Dowson-Higginson line-contact form), with lambda ratio.

    viscosity_cp: oil dynamic viscosity at operating temperature (cP = mPa.s). ra_um: surface roughness Ra
    of each tooth flank (um). alpha_pa: pressure-viscosity coefficient (mineral oil ~2.2e-8 1/Pa).
    lambda = h_min / sigma, with sigma = sqrt(2) x 1.25 Ra (two flanks). Lambda >= 3 full film, 1 to 3 mixed,
    below 1 boundary. Indicative only: no thermal correction, no starvation or load-sharing.
    """
    if min(viscosity_cp, ra_um, face_mm, young_gpa, alpha_pa, r["velocity_m_s"], r["normal_load_N"]) <= 0:
        raise ValueError("inputs must be positive")
    beta = math.radians(r["helix_angle_deg"] if helix_deg is None else helix_deg)
    phit = math.atan(math.tan(PHI) / math.cos(beta))
    rho1 = r["pitch_dia_pinion_mm"] * 1e-3 * math.sin(phit) / 2          # m
    rho2 = r["pitch_dia_gear_mm"] * 1e-3 * math.sin(phit) / 2
    R = rho1 * rho2 / (rho1 + rho2)                                       # reduced radius, m
    Ep = young_gpa * 1e9 / (1 - POISSON ** 2)                             # reduced modulus, Pa
    eta = viscosity_cp * 1e-3                                             # Pa.s
    u = r["velocity_m_s"] * math.sin(phit) / 2                            # entrainment speed, m/s
    w = r["normal_load_N"] / (face_mm * 1e-3)                             # load per unit length, N/m
    U = eta * u / (Ep * R)
    G = alpha_pa * Ep
    W = w / (Ep * R)
    h = R * 2.65 * U ** 0.7 * G ** 0.54 * W ** -0.13                     # m
    sigma = math.sqrt(2) * 1.25 * ra_um * 1e-6                            # composite roughness, m
    lam = h / sigma
    regime = "full film" if lam >= 3 else ("mixed" if lam >= 1 else "boundary")
    return {"film_um": h * 1e6, "composite_roughness_um": sigma * 1e6, "lambda_ratio": lam, "regime": regime}


def batch_design(rows, default_allow_mpa=150.0):
    """Design many cases from dict rows (e.g. read from a CSV). Each row needs power_kw, rpm, z1, z2, module, face.

    Optional columns: allow_mpa, allow_contact_mpa, service_factor, helix_deg, efficiency. Returns one flat
    dict per row: the inputs, key results, a pass/fail flag and the warning count. A bad row records its error
    instead of stopping the batch.
    """
    out = []
    for i, row in enumerate(rows, 1):
        rec = {"case": row.get("case", i)}
        try:
            kw = {k: float(row[k]) for k in ("allow_contact_mpa", "service_factor", "helix_deg", "efficiency") if row.get(k) not in (None, "")}
            allow = float(row.get("allow_mpa") or default_allow_mpa)
            r = design(float(row["power_kw"]), float(row["rpm"]), int(row["z1"]), int(row["z2"]),
                       float(row["module"]), float(row["face"]), allow, **kw)
            w = warnings(r)
            rec.update({"bending_sf": round(r["safety_factor"], 3), "pitting_sf": round(r["contact_safety_factor"], 3),
                        "contact_ratio": round(r["contact_ratio"], 3), "centre_mm": round(r["centre_distance_mm"], 2),
                        "warnings": len(w), "pass": "yes" if r["safety_factor"] >= 1.5 and r["contact_safety_factor"] >= 1.0 else "no",
                        "error": ""})
        except (KeyError, ValueError, ZeroDivisionError) as e:
            rec.update({"pass": "error", "error": str(e)})
        out.append(rec)
    return out


def batch_csv_text(results):
    """CSV text for batch_design() output. Column order follows the first row's keys."""
    keys = list(results[0])
    lines = [",".join(keys)]
    for rec in results:
        lines.append(",".join(str(rec.get(k, "")).replace(",", ";") for k in keys))
    return "\n".join(lines) + "\n"


def compare_modules(power_kw, rpm, z1, z2, faces_ratio=(8, 10, 12), allow_mpa=150.0, **kw):
    """Table of every standard module x face ratio, with pass flags and mass, for choosing a design.

    Each row: module, face, bending and pitting SF, centre distance, gear mass and whether both checks pass
    (bending SF >= 1.5 and pitting SF >= 1.0). Sorted with passing designs first, then by pinion mass.
    """
    rows = []
    for m in STD_MODULES:
        for fr in faces_ratio:
            face = fr * m
            r = design(power_kw, rpm, z1, z2, m, face, allow_mpa, **kw)
            mass = gear_mass_inertia(z1, m, face, 0.0, kw.get("helix_deg", 0.0))["mass_kg"]
            ok = r["safety_factor"] >= 1.5 and r["contact_safety_factor"] >= 1.0
            rows.append({"module": m, "face": face, "bending_sf": round(r["safety_factor"], 2),
                         "pitting_sf": round(r["contact_safety_factor"], 2),
                         "centre_mm": round(r["centre_distance_mm"], 1), "pinion_mass_kg": round(mass, 3),
                         "pass": ok})
    rows.sort(key=lambda x: (not x["pass"], x["pinion_mass_kg"]))
    return rows


def _path_of_contact(z1, z2, module, helix_deg=0.0):
    """Line-of-action geometry (transverse plane, standard gears): distances from the pinion base tangent point T1.

    Returns (t_start, t_pitch, t_end, a_sin, base_pitch, rb1, rb2). Contact runs from A (gear tip circle)
    to E (pinion tip circle).
    """
    beta = math.radians(helix_deg)
    mt = module / math.cos(beta)
    phit = math.atan(math.tan(PHI) / math.cos(beta))
    r1, r2 = mt * z1 / 2, mt * z2 / 2
    rb1, rb2 = r1 * math.cos(phit), r2 * math.cos(phit)
    ra1, ra2 = r1 + module, r2 + module
    a_sin = (r1 + r2) * math.sin(phit)
    t_start = a_sin - math.sqrt(ra2 ** 2 - rb2 ** 2)
    t_end = math.sqrt(ra1 ** 2 - rb1 ** 2)
    return t_start, r1 * math.sin(phit), t_end, a_sin, math.pi * mt * math.cos(phit), rb1, rb2


def specific_sliding(z1, z2, module, helix_deg=0.0, n=40):
    """Specific sliding along the path of contact (standard gears, no profile shift).

    zeta1 = 1 - (z1/z2) t2/t1 and zeta2 = 1 - (z2/z1) t1/t2, with t1 + t2 = a sin(phi). Zero at the pitch point;
    large values near the tooth root are where scuffing and wear start. Returns the peak magnitudes and
    n sample points (position along the path in mm from the start of contact, zeta1, zeta2).
    """
    t0, tp, t1e, a_sin, _, _, _ = _path_of_contact(z1, z2, module, helix_deg)
    pts = []
    for i in range(n + 1):
        t1 = t0 + (t1e - t0) * i / n
        t2 = a_sin - t1
        pts.append((t1 - t0, 1 - (z1 / z2) * t2 / t1, 1 - (z2 / z1) * t1 / t2))
    return {"max_pinion": max(abs(p[1]) for p in pts), "max_gear": max(abs(p[2]) for p in pts),
            "path_mm": t1e - t0, "points": pts}


def friction_efficiency(z1, z2, module, mu=0.05, helix_deg=0.0):
    """Mesh friction loss (Niemann/Winter): loss = mu * Hv, Hv = pi (1/z1 + 1/z2) (1 - ea + e1^2 + e2^2).

    e1 and e2 are the approach and recess parts of the transverse contact ratio ea. mu is the mean
    tooth friction coefficient (about 0.03 to 0.08 for oiled steel). Returns loss fraction and efficiency.
    """
    t0, tp, t1e, _, pb, _, _ = _path_of_contact(z1, z2, module, helix_deg)
    e1, e2 = (tp - t0) / pb, (t1e - tp) / pb
    hv = math.pi * (1 / z1 + 1 / z2) * (1 - (e1 + e2) + e1 ** 2 + e2 ** 2)
    return {"hv": hv, "loss_fraction": mu * hv, "efficiency": 1 - mu * hv, "approach_ratio": e1, "recess_ratio": e2}


def interference_check(z1, z2, module, helix_deg=0.0):
    """Tip interference check for a standard pair: each tip must stay inside the other gear's base tangent point.

    Returns True for ok on each side. A False for the pinion means the gear tip digs into the pinion root,
    so use profile shift, more teeth or a stub tooth.
    """
    t0, _, t1e, a_sin, _, rb1, rb2 = _path_of_contact(z1, z2, module, helix_deg)
    return {"pinion_ok": t1e <= a_sin and t0 >= 0, "gear_ok": t0 >= 0,
            "pinion_tip_margin_mm": a_sin - t1e, "gear_tip_margin_mm": t0}


def iso1328_tolerances(d_mm, module, face_mm, grade=7):
    """ISO 1328-1 tolerance formulas (micrometres) for accuracy grade 1 to 12, reference diameter d_mm.

    fpt single pitch, Fp total cumulative pitch, Falpha profile form/slope, Fbeta helix (lead) deviation.
    Grade 5 is the base: other grades scale by 2**((grade - 5) / 2).
    """
    if not 1 <= grade <= 12:
        raise ValueError("grade must be 1 to 12")
    if d_mm <= 0 or module <= 0 or face_mm <= 0:
        raise ValueError("d, module and face width must be positive")
    f = 2 ** ((grade - 5) / 2)
    sd = math.sqrt(d_mm)
    return {"fpt_um": (0.3 * (module + 0.4 * sd) + 4) * f,
            "Fp_um": (0.3 * module + 1.25 * sd + 7) * f,
            "Falpha_um": (3.2 * math.sqrt(module) + 0.22 * sd + 0.7) * f,
            "Fbeta_um": (0.1 * sd + 0.63 * math.sqrt(face_mm) + 4.2) * f}


def tooth_thickness(z, module, x=0.0, helix_deg=0.0):
    """Tooth thickness data for caliper checks and the pointed-tooth limit (20 deg, full depth, profile shift x).

    Returns the circular thickness at the pitch circle, chordal thickness and chordal addendum (gear-tooth
    vernier caliper settings), and the tip thickness with its ratio to the module (aim for 0.25 or more).
    Computed in the transverse plane with the transverse module for helical gears.
    """
    if z < 6 or module <= 0:
        raise ValueError("need z >= 6 and module > 0")
    beta = math.radians(helix_deg)
    mt = module / math.cos(beta)
    phit = math.atan(math.tan(PHI) / math.cos(beta))
    d = mt * z
    s = mt * (math.pi / 2 + 2 * x * math.tan(phit))
    psi = s / d
    ha = module * (1 + x)
    da = d + 2 * ha
    db = d * math.cos(phit)
    phia = math.acos(db / da)
    inv = lambda a: math.tan(a) - a
    s_tip = da * (s / d + inv(phit) - inv(phia))
    return {"pitch_thickness_mm": s, "chordal_thickness_mm": d * math.sin(psi),
            "chordal_addendum_mm": ha + d / 2 * (1 - math.cos(psi)),
            "tip_thickness_mm": s_tip, "tip_thickness_ratio": s_tip / module, "pointed": s_tip < 0.25 * module}


def gear_train(power_kw, rpm, stages, efficiency=0.98):
    """Analyse a train of external spur stages given as [(z_driver, z_driven), ...].

    Each stage multiplies the ratio by z_driven / z_driver and loses 1 - efficiency of the power.
    Shaft direction flips every stage. Returns per-stage rows and the overall ratio, output rpm and torque.
    """
    if not stages or any(a < 6 or b < 6 for a, b in stages):
        raise ValueError("each stage needs two gears with 6 or more teeth")
    if not 0 < efficiency <= 1 or power_kw <= 0 or rpm <= 0:
        raise ValueError("power, rpm and efficiency must be positive (efficiency up to 1)")
    rows, n, p, direction, total = [], rpm, power_kw, 1, 1.0
    for i, (za, zb) in enumerate(stages, 1):
        n_out, p_out = n * za / zb, p * efficiency
        direction = -direction
        total *= zb / za
        rows.append({"stage": i, "teeth": f"{za}/{zb}", "ratio": zb / za, "rpm_out": n_out,
                     "power_out_kW": p_out, "torque_out_Nm": 9549.3 * p_out / n_out,
                     "direction": "same as input" if direction > 0 else "reversed"})
        n, p = n_out, p_out
    return {"stages": rows, "total_ratio": total, "output_rpm": n, "output_power_kW": p,
            "output_torque_Nm": 9549.3 * p / n, "overall_efficiency": p / power_kw}


def rack_pinion(power_kw, rpm, z, module, stroke_mm=None, efficiency=0.98):
    """Rack and pinion drive: rack speed, thrust force, travel per revolution and time for a stroke.

    The rack moves pi * module * z mm per pinion revolution. Thrust is power / speed after mesh losses.
    """
    if z < 6 or module <= 0 or rpm <= 0 or power_kw <= 0 or not 0 < efficiency <= 1:
        raise ValueError("need z >= 6 and positive module, rpm, power, efficiency up to 1")
    d = module * z
    travel = math.pi * d
    v = travel * rpm / 60000.0
    out = {"pitch_dia_mm": d, "travel_per_rev_mm": travel, "rack_speed_m_s": v,
           "thrust_N": 1000.0 * power_kw * efficiency / v,
           "pinion_torque_Nm": 9549.3 * power_kw / rpm}
    if stroke_mm is not None:
        if stroke_mm <= 0:
            raise ValueError("stroke must be positive")
        out["revolutions_for_stroke"] = stroke_mm / travel
        out["time_for_stroke_s"] = stroke_mm / (v * 1000.0)
    return out


def internal_gear(z_pinion, z_ring, module, helix_deg=0.0):
    """Geometry and checks for a pinion meshing inside a ring (internal) gear, standard 20 deg full depth.

    Centre distance m (z_ring - z_pinion) / 2; both turn the same way. The ring tip circle is inside its
    pitch circle. Flags the usual limits: pinion 17 teeth or more and a tooth difference of at least 10 to
    avoid involute interference at the ring tips; contact ratio from the path of contact.
    """
    if module <= 0 or z_pinion < 6 or z_ring <= z_pinion:
        raise ValueError("need module > 0, z_pinion >= 6 and z_ring > z_pinion")
    beta = math.radians(helix_deg)
    mt = module / math.cos(beta)
    phit = math.atan(math.tan(PHI) / math.cos(beta))
    r1, r2 = mt * z_pinion / 2, mt * z_ring / 2
    rb1, rb2 = r1 * math.cos(phit), r2 * math.cos(phit)
    ra1, ra2 = r1 + module, r2 - module
    a = r2 - r1
    pb = math.pi * mt * math.cos(phit)
    diff = z_ring - z_pinion
    notes = []
    if ra2 <= rb2:
        path = 0.0
        notes.append("ring tip circle is inside its base circle: no valid involute mesh")
    else:
        path = math.sqrt(ra1 ** 2 - rb1 ** 2) - math.sqrt(ra2 ** 2 - rb2 ** 2) + a * math.sin(phit)
    if z_pinion < 17:
        notes.append("pinion has fewer than 17 teeth (undercut risk)")
    if diff < 10:
        notes.append("tooth difference below 10: risk of interference at the ring tips")
    if 0 < path / pb < 1.2:
        notes.append("contact ratio below 1.2")
    return {"ratio": z_ring / z_pinion, "centre_distance_mm": a, "ring_pitch_dia_mm": 2 * r2,
            "ring_tip_dia_mm": 2 * ra2, "ring_root_dia_mm": 2 * (r2 + 1.25 * module),
            "pinion_tip_dia_mm": 2 * ra1, "contact_ratio": path / pb, "tooth_difference": diff, "warnings": notes}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name, typ, default in [("power_kw", float, 5), ("rpm", float, 1440), ("z1", int, 20),
                               ("z2", int, 40), ("module", float, 3), ("face", float, 30),
                               ("allow_mpa", float, 150)]:
        p.add_argument(f"--{name}", type=typ, default=default)
    p.add_argument("--material", choices=list(MATERIALS), help="sets allowable stresses and modulus")
    p.add_argument("--service_factor", type=float, default=1.0, help="application factor Ka")
    p.add_argument("--allow_contact_mpa", type=float, default=550)
    p.add_argument("--helix_deg", type=float, default=0.0, help="helix angle (0 = spur)")
    p.add_argument("--x1", type=float, default=0.0, help="pinion profile shift coefficient")
    p.add_argument("--x2", type=float, default=0.0, help="gear profile shift coefficient")
    p.add_argument("--stl", metavar="PREFIX", help="write PREFIX_pinion.stl and PREFIX_gear.stl (3D, binary)")
    p.add_argument("--bore", type=float, default=0.0, help="pinion bore (mm) for STL; gear bore scaled by ratio")
    p.add_argument("--risk", action="store_true", help="Monte Carlo failure probability and oil temperature")
    p.add_argument("--duty", help="load spectrum 'fraction:kW:rpm,...' for Miner-rule life, e.g. 0.6:5:1440,0.4:8:1200")
    p.add_argument("--find_ratio", type=float, metavar="R", help="list tooth-count pairs for a target ratio")
    p.add_argument("--sweep_csv", metavar="FILE", help="write module x face-width grid to CSV")
    p.add_argument("--config", metavar="FILE.json", help="load inputs from JSON (command line overrides)")
    p.add_argument("--save_config", metavar="FILE.json", help="save the inputs used to JSON")
    p.add_argument("--which_material", action="store_true", help="list library materials that pass the checks")
    p.add_argument("--report", metavar="FILE.pdf", help="write a PDF design report")
    p.add_argument("--span", type=float, help="bearing span (mm): also print shafts, bearings, backlash and life")
    p.add_argument("--two_stage", type=float, metavar="RATIO", help="design a two-stage gearbox for this total ratio")
    p.add_argument("--json", action="store_true", help="print JSON")
    p.add_argument("--optimise", action="store_true", help="suggest smallest standard module")
    p.add_argument("--dxf", metavar="FILE", help="write pinion outline to a DXF file")
    p.add_argument("--lube", metavar="CP,RA_UM", help="EHL film and lambda ratio, e.g. 68,0.8 (viscosity cP, Ra um)")
    p.add_argument("--batch_csv", nargs=2, metavar=("IN.csv", "OUT.csv"), help="design every row of IN.csv, write results to OUT.csv")
    p.add_argument("--compare", action="store_true", help="table of modules x face ratios, passing designs first")
    p.add_argument("--mass", action="store_true", help="gear mass and polar inertia (solid blank, bore from --bore)")
    p.add_argument("--span_test", action="store_true", help="base tangent span measurement for pinion and gear")
    p.add_argument("--sliding", action="store_true", help="specific sliding along the path of contact (peak values)")
    p.add_argument("--friction", type=float, metavar="MU", help="mesh friction loss and efficiency for tooth friction coefficient MU, e.g. 0.05")
    p.add_argument("--interference", action="store_true", help="tip interference check for the pair")
    p.add_argument("--iso_grade", type=int, metavar="Q", help="ISO 1328 accuracy grade 1-12: pitch, profile and helix tolerances")
    p.add_argument("--chordal", action="store_true", help="chordal tooth thickness and addendum for caliper checks, plus tip thickness")
    p.add_argument("--train", metavar="Z/Z,...", help="gear train analysis, e.g. 20/40,18/54 (driver/driven per stage)")
    p.add_argument("--rack", type=float, nargs="?", const=0.0, metavar="STROKE_MM", help="rack and pinion drive (z1 pinion); optional stroke in mm")
    p.add_argument("--internal", action="store_true", help="internal gear: treat z2 as the ring gear teeth")
    p.add_argument("--planetary", type=int, metavar="PLANETS", help="planetary stage: z1 = sun, z2 = ring (fixed)")
    p.add_argument("--hardware", type=float, nargs="?", const=20000.0, metavar="HOURS",
                   help="bearing and key for both shafts, for this L10 life (uses --span, default 100 mm)")
    p.add_argument("--bevel", action="store_true", help="straight bevel pair at 90 degrees (uses z1, z2, module, face)")
    p.add_argument("--worm", type=int, metavar="STARTS", help="worm drive: z2 = wheel teeth, module = axial module")
    p.add_argument("--q", type=float, default=10.0, help="worm diameter factor")
    p.add_argument("--mu", type=float, default=0.05, help="worm friction coefficient")
    p.add_argument("--auto", type=float, metavar="RATIO", help="lightest passing spur/helical pair for this ratio")
    p.add_argument("--datasheet", metavar="FILE.md", help="write a workshop data sheet for both gears")
    known, _ = p.parse_known_args()
    if known.config:
        with open(known.config) as f:
            p.set_defaults(**json.load(f))
    a = vars(p.parse_args())
    duty, find_r, sweep_file, a_cfg, save_cfg = (a.pop(k) for k in
                                                 ("duty", "find_ratio", "sweep_csv", "config", "save_config"))
    if find_r:
        for z1_, z2_, rr, err, cp in find_teeth(find_r):
            print(f"{z1_:3d}/{z2_:3d}  ratio {rr:7.4f}  error {err:5.2f}%  {'hunting' if cp else ''}")
        return
    a_auto, sheet = a.pop("auto"), a.pop("datasheet")
    bevel_on, starts, q, mu = (a.pop(k) for k in ("bevel", "worm", "q", "mu"))
    planets, hw_hours = a.pop("planetary"), a.pop("hardware")
    material, as_json, opt, dxf, span, ts, report, stl, bore, risk, which = (a.pop(k) for k in ("material", "json", "optimise", "dxf", "span", "two_stage", "report", "stl", "bore", "risk", "which_material"))
    mass_on, span_on = a.pop("mass"), a.pop("span_test")
    if material:
        a["allow_mpa"], a["allow_contact_mpa"], e = MATERIALS[material]
        a["young_gpa"] = e
    if bevel_on or starts is not None:
        import bevel_worm
        try:
            res = (bevel_worm.bevel(a["power_kw"], a["rpm"], a["z1"], a["z2"], a["module"], a["face"], a["allow_mpa"])
                   if bevel_on else
                   bevel_worm.worm(a["power_kw"], a["rpm"], starts, a["z2"], a["module"], q, mu))
        except ValueError as e:
            p.error(str(e))
        for k, val in res.items():
            if k != "warnings":
                print(f"{k:26s}{val!s:>10}" if isinstance(val, bool) else f"{k:26s}{val:10.3f}")
        for w in res["warnings"]:
            print("WARNING:", w)
        return
    if planets:
        import drivetrain
        try:
            pl = drivetrain.planetary(a["z1"], a["z2"], planets, a["power_kw"], a["rpm"])
        except ValueError as e:
            p.error(str(e))
        for k, val in pl.items():
            if k != "warnings":
                print(f"{k:26s}{val:10.3f}")
        for w in pl["warnings"]:
            print("WARNING:", w)
        return
    if hw_hours is not None:
        import drivetrain
        hw = drivetrain.shaft_hardware(design(**{k: v for k, v in a.items() if k not in ("lube", "compare", "batch_csv", "sliding", "friction", "interference", "iso_grade", "chordal", "train", "rack", "internal")}),
                                       a["rpm"], span or 100.0, hw_hours)
        for tag, h in hw.items():
            b, k = h["bearing"], h["key"]
            print(f"{tag}: shaft >= {h['shaft_min_mm']:.1f} mm")
            print(f"  bearing {b['bearing'] or 'none in 62-series'}, required C {b['required_C_kN']:.2f} kN")
            if k:
                print(f"  key {k['width_mm']}x{k['height_mm']} mm, length >= {k['min_length_mm']:.1f} mm"
                      + ("  WARNING: long key, use two keys or a spline" if k["too_long"] else ""))
        return
    if a_auto is not None:
        import autodesign
        kw = {k: a[k] for k in ("service_factor", "allow_contact_mpa", "helix_deg") + (("young_gpa",) if material else ())}
        try:
            rows = autodesign.lightest(a["power_kw"], a["rpm"], a_auto, a["allow_mpa"], **kw)
        except ValueError as e:
            p.error(str(e))
        for d in rows:
            print(f"{d['z1']}/{d['z2']} m={d['module']} face={d['face_mm']:g} mm  mass {d['mass_kg']:.2f} kg"
                  f"  centre {d['centre_mm']:.1f} mm  SF {d['bending_sf']:.2f}/{d['pitting_sf']:.2f}")
        if not rows:
            print("No passing design: try a stronger material or less power")
        return
    if sheet:
        import datasheet
        keys = ("z1", "z2", "module", "face", "helix_deg", "x1", "x2")
        with open(sheet, "w") as f:
            f.write(datasheet.build(**{k: a[k] for k in keys}, grade=a["iso_grade"] or 7))
        print("Saved", sheet)
        return
    if ts:
        kw = {k: a[k] for k in ("service_factor", "allow_contact_mpa", "helix_deg") + (("young_gpa",) if material else ())}
        for i, st in enumerate(two_stage(a["power_kw"], a["rpm"], ts, a["z1"], a["module"], a["face"],
                                         a["allow_mpa"], **kw), 1):
            print(f"Stage {i}: teeth {st['teeth']}  ratio {st['ratio']:.3f}  bending SF {st['safety_factor']:.2f}"
                  f"  pitting SF {st['contact_safety_factor']:.2f}  centre {st['centre_distance_mm']:.1f} mm")
        return
    if save_cfg:
        keys = ("power_kw", "rpm", "z1", "z2", "module", "face", "allow_mpa", "service_factor",
                "allow_contact_mpa", "helix_deg")
        with open(save_cfg, "w") as f:
            json.dump({k: a[k] for k in keys}, f, indent=2)
        print("Saved", save_cfg)
    sliding_on, fric_mu, interf_on, iso_q = (a.pop(k) for k in ("sliding", "friction", "interference", "iso_grade"))
    chordal_on, train_spec = a.pop("chordal"), a.pop("train")
    rack_stroke, internal_on = a.pop("rack"), a.pop("internal")
    if internal_on:
        ig = internal_gear(a["z1"], a["z2"], a["module"], a["helix_deg"])
        for k, val in ig.items():
            if k != "warnings":
                print(f"{k:24s}{val:10.3f}")
        for w in ig["warnings"]:
            print("WARNING:", w)
        return
    if rack_stroke is not None:
        rk = rack_pinion(a["power_kw"], a["rpm"], a["z1"], a["module"], rack_stroke or None, a.get("efficiency", 0.98))
        for k, val in rk.items():
            print(f"{k:24s}{val:10.3f}")
        return
    lube = a.pop("lube", None)
    compare_on = a.pop("compare", False)
    batch = a.pop("batch_csv", None)
    if batch:
        import csv
        with open(batch[0], newline="") as f:
            res = batch_design(list(csv.DictReader(f)))
        with open(batch[1], "w") as f:
            f.write(batch_csv_text(res))
        print(f"Designed {len(res)} cases -> {batch[1]}; passed {sum(x['pass'] == 'yes' for x in res)}")
        return
    r = design(**a)
    if as_json:
        print(json.dumps({**r, "warnings": warnings(r)}, indent=2))
    else:
        for k, val in r.items():
            print(f"{k:24s}{val:10.2f}")
        for w in warnings(r):
            print("WARNING:", w)
    if span:
        for k, val in shaft_and_bearings(r, span).items():
            print(f"{k:24s}{val:10.2f}")
        bl, pl = life_hours(r, a["rpm"], a["allow_mpa"], a["allow_contact_mpa"])
        print(f"{'backlash_min_mm':24s}{backlash(r):10.3f}")
        print(f"{'life_bending_h':24s}{bl:10.3g}\n{'life_pitting_h':24s}{pl:10.3g}")
    if opt:
        kw = {k: a[k] for k in ("service_factor", "allow_contact_mpa", "helix_deg") + (("young_gpa",) if material else ())}
        s = suggest(a["power_kw"], a["rpm"], a["z1"], a["z2"], allow_mpa=a["allow_mpa"], **kw)
        print("Suggested:", f"module {s[0]} mm, face {s[1]:g} mm" if s else "no standard module fits")
    if which:
        kw_m = {k: a[k] for k in ("service_factor", "helix_deg", "efficiency") if k in a}
        ok = materials_that_pass(a["power_kw"], a["rpm"], a["z1"], a["z2"], a["module"], a["face"], **kw_m)
        for nm, sb_, sc_ in ok:
            print(f"{nm:32s} bending SF {sb_:5.2f}  pitting SF {sc_:5.2f}")
        if not ok:
            print("No library material passes; raise module or face width.")
    if duty:
        spec = [tuple(float(x) for x in seg.split(":")) for seg in duty.split(",")]
        kw_d = {k: a[k] for k in ("service_factor", "allow_contact_mpa", "helix_deg", "young_gpa") if k in a}
        d = duty_cycle_life(spec, a["z1"], a["z2"], a["module"], a["face"], a["allow_mpa"], **kw_d)
        print(f"{'life_bending_h (Miner)':24s}{d['bending_h']:10.3g}\n{'life_pitting_h (Miner)':24s}{d['pitting_h']:10.3g}")
    if sweep_file:
        rows = sweep(a["power_kw"], a["rpm"], a["z1"], a["z2"], STD_MODULES[:10],
                     [a["face"] * k / 3 for k in (2, 3, 4)], a["allow_mpa"],
                     **{k: a[k] for k in ("service_factor", "allow_contact_mpa", "helix_deg", "young_gpa") if k in a})
        with open(sweep_file, "w") as f:
            f.write(sweep_csv(rows))
        print("Wrote", sweep_file)
    if risk:
        for k, val in {**reliability(r, a["allow_mpa"], a["allow_contact_mpa"]), **thermal(r)}.items():
            print(f"{k:24s}{val:10.4f}")
    if stl:
        for tag, zz, bb in (("pinion", a["z1"], bore), ("gear", a["z2"], bore * a["z2"] / a["z1"])):
            with open(f"{stl}_{tag}.stl", "wb") as f:
                f.write(to_stl(zz, a["module"], a["face"], a["helix_deg"], bb))
            print("Wrote", f"{stl}_{tag}.stl")
    if report:
        import report as rep
        rep.build(report, a, r, material)
        print("Wrote", report)
    if lube:
        vis, ra = (float(x) for x in lube.split(","))
        lb = lubrication(r, a["face"], vis, ra, young_gpa=a.get("young_gpa", 206.0), helix_deg=a["helix_deg"])
        print(f"{'film_um':24s}{lb['film_um']:10.3f}\n{'lambda_ratio':24s}{lb['lambda_ratio']:10.3f}  {lb['regime']}")
    if compare_on:
        kw_c = {k: a[k] for k in ("service_factor", "allow_contact_mpa", "helix_deg", "young_gpa", "x1", "x2") if k in a}
        for row in compare_modules(a["power_kw"], a["rpm"], a["z1"], a["z2"], allow_mpa=a["allow_mpa"], **kw_c)[:12]:
            print(f"m {row['module']:<5} face {row['face']:<6g} bend {row['bending_sf']:<6} pit {row['pitting_sf']:<6} "
                  f"a {row['centre_mm']:<7} mass {row['pinion_mass_kg']:<7} {'PASS' if row['pass'] else 'fail'}")
    if mass_on:
        for tag, zz, bb in (("pinion", a["z1"], bore), ("gear", a["z2"], bore * a["z2"] / a["z1"])):
            m = gear_mass_inertia(zz, a["module"], a["face"], bb, a["helix_deg"])
            print(f"{tag + ' mass_kg':24s}{m['mass_kg']:10.3f}\n{tag + ' inertia_kg_m2':24s}{m['inertia_kg_m2']:10.6f}")
    if span_on:
        for tag, zz in (("pinion", a["z1"]), ("gear", a["z2"])):
            k = teeth_for_span(zz, a["module"], a["helix_deg"])
            print(f"{tag + ' span over ' + str(k) + ' teeth mm':24s}{span_measurement(zz, a['module'], k, a['helix_deg']):10.3f}")
    if sliding_on:
        ss = specific_sliding(a["z1"], a["z2"], a["module"], a["helix_deg"])
        print(f"{'path_of_contact_mm':24s}{ss['path_mm']:10.2f}\n{'max_sliding_pinion':24s}{ss['max_pinion']:10.2f}\n{'max_sliding_gear':24s}{ss['max_gear']:10.2f}")
    if fric_mu is not None:
        fe = friction_efficiency(a["z1"], a["z2"], a["module"], fric_mu, a["helix_deg"])
        print(f"{'mesh_loss_percent':24s}{100 * fe['loss_fraction']:10.3f}\n{'mesh_efficiency_percent':24s}{100 * fe['efficiency']:10.3f}")
    if interf_on:
        ic = interference_check(a["z1"], a["z2"], a["module"], a["helix_deg"])
        print("Interference:", "none" if ic["pinion_ok"] and ic["gear_ok"] else "TIP INTERFERENCE - add profile shift or teeth")
    if iso_q is not None:
        for tag, zz in (("pinion", a["z1"]), ("gear", a["z2"])):
            t = iso1328_tolerances(a["module"] * zz / math.cos(math.radians(a["helix_deg"])), a["module"], a["face"], iso_q)
            print(f"{tag} ISO 1328 grade {iso_q}: " + "  ".join(f"{k} {v:.1f}" for k, v in t.items()))
    if chordal_on:
        for tag, zz, xx in (("pinion", a["z1"], a["x1"]), ("gear", a["z2"], a["x2"])):
            tt = tooth_thickness(zz, a["module"], xx, a["helix_deg"])
            print(f"{tag}: chordal {tt['chordal_thickness_mm']:.3f} mm at addendum {tt['chordal_addendum_mm']:.3f} mm, "
                  f"tip thickness {tt['tip_thickness_mm']:.3f} mm ({tt['tip_thickness_ratio']:.2f} m)"
                  + ("  WARNING: pointed tooth" if tt["pointed"] else ""))
    if train_spec:
        tr = gear_train(a["power_kw"], a["rpm"], [tuple(int(v) for v in s.split("/")) for s in train_spec.split(",")], a.get("efficiency", 0.98))
        for row in tr["stages"]:
            print(f"Stage {row['stage']}: {row['teeth']:>7}  ratio {row['ratio']:.3f}  {row['rpm_out']:.1f} rpm  {row['torque_out_Nm']:.1f} N.m  {row['direction']}")
        print(f"Overall ratio {tr['total_ratio']:.3f}, output {tr['output_rpm']:.1f} rpm, {tr['output_torque_Nm']:.1f} N.m, efficiency {100 * tr['overall_efficiency']:.1f} %")
    if dxf:
        with open(dxf, "w") as f:
            f.write(to_dxf(profile(a["z1"], a["module"])))
        print("Wrote", dxf)


if __name__ == "__main__":
    main()
