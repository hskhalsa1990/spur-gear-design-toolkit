"""Design health check, power capacity, sensitivity and A/B comparison (screening only)."""
import csv
import io
import json
import math

import gear

KEYS = ("power_kw", "rpm", "z1", "z2", "module", "face", "allow_mpa")


def _run(inp):
    extra = {k: v for k, v in inp.items() if k not in KEYS}
    return gear.design(*(inp[k] for k in KEYS), **extra)


def health_check(inp, min_sf=1.5, min_contact_sf=1.2):
    """Return (score 0-100, rows). Each row is PASS, WARN or FAIL."""
    r = _run(inp)

    def row(name, value, ok, usable, fix):
        status = "PASS" if ok else "WARN" if usable else "FAIL"
        return {"check": name, "value": round(value, 2), "status": status, "fix": "" if ok else fix}

    sf, csf = r["safety_factor"], r["contact_safety_factor"]
    cr, fm, v = r["contact_ratio"], r["face_to_module"], r["velocity_m_s"]
    rows = [
        row("Bending SF", sf, sf >= min_sf, sf >= 1, "Raise module, face width or material strength"),
        row("Pitting SF", csf, csf >= min_contact_sf, csf >= 1, "Use a harder material or larger gears"),
        row("Contact ratio", cr, cr >= 1.4, cr >= 1.2, "Use more teeth or a helix angle"),
        row("Face / module", fm, 8 <= fm <= 14, 6 <= fm <= 16, "Keep face width 8-14 x module"),
        row("Pitch velocity m/s", v, v <= 12, v <= 20, "Grind teeth or reduce pinion diameter"),
    ]
    points = {"PASS": 1.0, "WARN": 0.5, "FAIL": 0.0}
    return round(100 * sum(points[x["status"]] for x in rows) / len(rows)), rows


def power_capacity(inp, min_sf=1.5, min_contact_sf=1.2):
    """Highest power meeting both targets at the same speed and geometry.

    Bending stress is proportional to power, Hertz stress to its square root.
    """
    if min(min_sf, min_contact_sf) <= 0:
        raise ValueError("target safety factors must be positive")
    r = _run(inp)
    bend = inp["power_kw"] * r["safety_factor"] / min_sf
    pit = inp["power_kw"] * (r["contact_safety_factor"] / min_contact_sf) ** 2
    return {"bending_limit_kw": bend, "pitting_limit_kw": pit, "max_power_kw": min(bend, pit),
            "governed_by": "bending" if bend <= pit else "pitting"}


def sensitivity(inp, step=0.10, output="safety_factor"):
    """% change in one result when each input moves by -step and +step, largest first."""
    if not 0 < step < 1:
        raise ValueError("step must be between 0 and 1")
    base = _run(inp)[output]
    rows = []
    for key in ("power_kw", "rpm", "module", "face", "allow_mpa", "allow_contact_mpa"):
        value = inp.get(key, 550.0)
        low, high = (100 * (_run({**inp, key: value * f})[output] / base - 1)
                     for f in (1 - step, 1 + step))
        rows.append({"input": key, "low_%": low, "high_%": high})
    return sorted(rows, key=lambda x: -max(abs(x["low_%"]), abs(x["high_%"])))


def compare(a, b):
    """Side-by-side key results of two input sets."""
    ra, rb = _run(a), _run(b)
    keys = ("safety_factor", "contact_safety_factor", "contact_ratio", "centre_distance_mm",
            "bending_stress_MPa", "contact_stress_MPa")
    return [{"result": k, "A": round(ra[k], 2), "B": round(rb[k], 2),
             "change_%": round(100 * (rb[k] / ra[k] - 1), 1)} for k in keys]


def fix_options(inp, min_sf=1.5, min_contact_sf=1.2, top=5):
    """Smallest standard module / face pairs meeting both targets, face kept at 8-14 x module."""
    rows = []
    for m in gear.STD_MODULES:
        trial = {**inp, "module": m, "face": 10 * m}
        r = _run(trial)
        # Bending SF is proportional to face width, pitting SF to its square root.
        need = 10 * m * max(min_sf / r["safety_factor"],
                            (min_contact_sf / r["contact_safety_factor"]) ** 2)
        face = max(8 * m, math.ceil(need))
        if face <= 14 * m:
            size = (r["pitch_dia_pinion_mm"] ** 2 + r["pitch_dia_gear_mm"] ** 2) * face
            rows.append({"module": m, "face_mm": face,
                         "centre_mm": round(r["centre_distance_mm"], 1), "size": size})
    rows.sort(key=lambda x: x["size"])
    return [{k: v for k, v in x.items() if k != "size"} for x in rows[:top]]


def material_options(inp, min_sf=1.5, min_contact_sf=1.2):
    """Face width each library material needs at the current module."""
    rows = []
    for name, (bend, cont, young) in gear.MATERIALS.items():
        r = _run({**inp, "allow_mpa": bend, "allow_contact_mpa": cont, "young_gpa": young})
        need = math.ceil(inp["face"] * max(min_sf / r["safety_factor"],
                                           (min_contact_sf / r["contact_safety_factor"]) ** 2))
        rows.append({"material": name, "face_needed_mm": need,
                     "practical": need <= 16 * inp["module"]})
    return sorted(rows, key=lambda x: x["face_needed_mm"])


def report_markdown(inp, min_sf=1.5, min_contact_sf=1.2):
    """Downloadable health report."""
    score, rows = health_check(inp, min_sf, min_contact_sf)
    cap = power_capacity(inp, min_sf, min_contact_sf)
    lines = ["# Gear design health report", "",
             ", ".join(f"{k} = {inp[k]}" for k in KEYS), "",
             f"Score: {score}/100. Max power: {cap['max_power_kw']:.2f} kW ({cap['governed_by']}).",
             "", "| Check | Value | Status | Fix |", "|---|---|---|---|"]
    lines += [f"| {x['check']} | {x['value']} | {x['status']} | {x['fix']} |" for x in rows]
    lines += ["", "Screening only, not a certified ISO/AGMA rating."]
    return "\n".join(lines) + "\n"


def speed_curve(inp, min_sf=1.5, min_contact_sf=1.2, points=30):
    """Power limits from 0.25x to 2x the current pinion speed."""
    rows = []
    for i in range(points):
        rpm = inp["rpm"] * (0.25 + 1.75 * i / (points - 1))
        cap = power_capacity({**inp, "rpm": rpm}, min_sf, min_contact_sf)
        rows.append({"rpm": rpm, **cap})
    return rows


def save_project(inp):
    return json.dumps(inp, indent=2)


def load_project(text):
    """Read a saved project; raise ValueError if it is not usable."""
    data = json.loads(text)
    allowed = set(KEYS) | {"service_factor", "allow_contact_mpa", "young_gpa", "efficiency",
                           "helix_deg", "x1", "x2"}
    if not isinstance(data, dict) or not set(KEYS) <= set(data) <= allowed:
        raise ValueError("not a gear project file")
    if not all(isinstance(v, (int, float)) for v in data.values()):
        raise ValueError("project values must be numbers")
    _run(data)
    return data


PUNJABI = {
    "Bending SF": ("ਮੋੜ (bending) ਸੁਰੱਖਿਆ", "module, face width ਜਾਂ material ਦੀ ਮਜ਼ਬੂਤੀ ਵਧਾਓ"),
    "Pitting SF": ("ਸਤ੍ਹਾ (pitting) ਸੁਰੱਖਿਆ", "ਸਖ਼ਤ material ਜਾਂ ਵੱਡੇ ਗੇਅਰ ਵਰਤੋ"),
    "Contact ratio": ("Contact ratio", "ਵੱਧ ਦੰਦ ਜਾਂ helix angle ਵਰਤੋ"),
    "Face / module": ("Face / module", "Face width, module ਤੋਂ 8-14 ਗੁਣਾ ਰੱਖੋ"),
    "Pitch velocity m/s": ("Pitch ਰਫ਼ਤਾਰ m/s", "ਦੰਦ grind ਕਰੋ ਜਾਂ pinion ਛੋਟਾ ਕਰੋ"),
}


def to_punjabi(rows):
    return [{"ਜਾਂਚ": PUNJABI[x["check"]][0], "ਮੁੱਲ": x["value"], "ਨਤੀਜਾ": x["status"],
             "ਹੱਲ": PUNJABI[x["check"]][1] if x["fix"] else ""} for x in rows]


def ratio_options(inp, target_rpm, min_sf=1.5, min_contact_sf=1.2):
    """Tooth pairs for a wanted output speed, each scored at the current module and face."""
    if target_rpm <= 0:
        raise ValueError("target rpm must be positive")
    rows = []
    for z1, z2, _, _, coprime in gear.find_teeth(inp["rpm"] / target_rpm):
        trial = {**inp, "z1": z1, "z2": z2}
        r = _run(trial)
        rows.append({"z1": z1, "z2": z2, "output_rpm": round(r["gear_rpm"], 1),
                     "centre_mm": round(r["centre_distance_mm"], 1),
                     "health": health_check(trial, min_sf, min_contact_sf)[0], "coprime": coprime})
    return rows


def with_mass(inp, options):
    """Add the solid steel mass of both gears to each fix_options() row."""
    out = []
    for x in options:
        mass = sum(gear.gear_mass_inertia(inp[z], x["module"], x["face_mm"],
                                          helix_deg=inp.get("helix_deg", 0.0))["mass_kg"]
                   for z in ("z1", "z2"))
        out.append({**x, "mass_kg": round(mass, 2)})
    return out


def fit_centre(inp, centre_mm, target_rpm, min_sf=1.5, min_contact_sf=1.2, tol=0.03, top=8):
    """Unshifted gear pairs that fit an existing centre distance and pass both targets."""
    if centre_mm <= 0 or target_rpm <= 0:
        raise ValueError("centre distance and rpm must be positive")
    ratio = inp["rpm"] / target_rpm
    cos_helix = math.cos(math.radians(inp.get("helix_deg", 0.0)))
    rows = []
    for m in gear.STD_MODULES:
        total = round(2 * centre_mm * cos_helix / m)
        if abs(total * m / (2 * cos_helix) - centre_mm) > 0.05:
            continue
        for z1 in range(17, total - 16):
            z2 = total - z1
            error = z2 / z1 / ratio - 1
            if abs(error) > tol:
                continue
            trial = {**inp, "z1": z1, "z2": z2, "module": m, "face": 10 * m, "x1": 0.0, "x2": 0.0}
            r = _run(trial)
            need = 10 * m * max(min_sf / r["safety_factor"],
                                (min_contact_sf / r["contact_safety_factor"]) ** 2)
            face = max(8 * m, math.ceil(need))
            if face <= 14 * m:
                rows.append({"module": m, "z1": z1, "z2": z2, "face_mm": face,
                             "output_rpm": round(inp["rpm"] * z1 / z2, 1),
                             "speed_error_%": round(100 * (inp["rpm"] * z1 / z2 / target_rpm - 1), 2)})
    rows.sort(key=lambda x: (abs(x["speed_error_%"]), x["face_mm"]))
    return rows[:top]


# Typical application factors (ISO 6336-6 style guidance): driver row, driven-machine column.
LOADS = ("uniform", "light shock", "moderate shock", "heavy shock")
KA_TABLE = ((1.00, 1.25, 1.50, 1.75), (1.10, 1.35, 1.60, 1.85),
            (1.25, 1.50, 1.75, 2.00), (1.50, 1.75, 2.00, 2.25))


def application_factor(driver, driven):
    return KA_TABLE[LOADS.index(driver)][LOADS.index(driven)]


def report_punjabi(inp, min_sf=1.5, min_contact_sf=1.2):
    """Punjabi version of report_markdown()."""
    score, rows = health_check(inp, min_sf, min_contact_sf)
    cap = power_capacity(inp, min_sf, min_contact_sf)
    limit = {"bending": "ਮੋੜ (bending)", "pitting": "ਸਤ੍ਹਾ (pitting)"}[cap["governed_by"]]
    lines = ["# ਗੇਅਰ ਡਿਜ਼ਾਈਨ ਜਾਂਚ ਰਿਪੋਰਟ", "",
             f"Power {inp['power_kw']} kW, pinion {inp['rpm']} rpm, ਦੰਦ {inp['z1']}/{inp['z2']}, "
             f"module {inp['module']}, face {inp['face']} mm, Ka {inp.get('service_factor', 1.0)}", "",
             f"ਸਕੋਰ: {score}/100। ਵੱਧ ਤੋਂ ਵੱਧ power: {cap['max_power_kw']:.2f} kW (ਹੱਦ: {limit})।", "",
             "| ਜਾਂਚ | ਮੁੱਲ | ਨਤੀਜਾ | ਹੱਲ |", "|---|---|---|---|"]
    lines += ["| " + " | ".join(str(v) for v in x.values()) + " |" for x in to_punjabi(rows)]
    lines += ["", "ਇਹ ਸਿਰਫ਼ ਮੁੱਢਲਾ ਅੰਦਾਜ਼ਾ ਹੈ, certified ISO/AGMA rating ਨਹੀਂ।"]
    return "\n".join(lines) + "\n"


def to_csv(rows):
    """CSV text for a list of same-keyed dicts; empty string for no rows."""
    if not rows:
        return ""
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def identify_gear(teeth, outside_dia_mm):
    """Guess the module of a standard full-depth spur gear from OD = m (z + 2)."""
    if teeth < 8 or outside_dia_mm <= 0:
        raise ValueError("need at least 8 teeth and a positive diameter")
    measured = outside_dia_mm / (teeth + 2)
    options = [("module", m, m) for m in gear.STD_MODULES]
    options += [("diametral pitch", p, 25.4 / p) for p in (4, 5, 6, 8, 10, 12, 16, 20, 24, 32)]
    kind, size, m = min(options, key=lambda x: abs(x[2] - measured))
    error = 100 * (measured / m - 1)
    return {"measured_module": round(measured, 3), "standard": f"{kind} {size:g}",
            "pitch_dia_mm": round(m * teeth, 2), "error_%": round(error, 2), "close": abs(error) <= 1.5}
