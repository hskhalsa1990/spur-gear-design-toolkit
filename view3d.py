"""Dark-theme 3D views with 360 degree rotation, as one HTML page (plotly.js from CDN)."""
import json
import math

import design_insights
import gear

CDN = "https://cdnjs.cloudflare.com/ajax/libs/plotly.js/2.35.2/plotly.min.js"


def gear_mesh(outline, cx, face, color, name, twist=0.0, layers=1):
    """Extrude an outline about (cx, 0) into a mesh3d trace; `twist` (rad over the face) makes a helix."""
    n = len(outline)
    pts = []
    for s in range(layers + 1):
        c, sn = math.cos(twist * s / layers), math.sin(twist * s / layers)
        pts += [(cx + (x - cx) * c - y * sn, (x - cx) * sn + y * c, face * s / layers) for x, y in outline]
    lo, hi = len(pts), len(pts) + 1
    pts += [(cx, 0.0, 0.0), (cx, 0.0, face)]
    top = n * layers
    tri = []
    for a in range(n):
        b = (a + 1) % n
        for s in range(layers):
            p, q = s * n, (s + 1) * n
            tri += [(p + a, p + b, q + b), (p + a, q + b, q + a)]
        tri += [(lo, b, a), (hi, top + a, top + b)]
    x, y, z = (list(c) for c in zip(*pts))
    i, j, k = (list(c) for c in zip(*tri))
    return {"type": "mesh3d", "x": x, "y": y, "z": z, "i": i, "j": j, "k": k,
            "color": color, "flatshading": True, "name": name}


def surface(inp, key, title):
    """Safety factor over module x face width."""
    mods = [m for m in gear.STD_MODULES if inp["module"] / 2 <= m <= inp["module"] * 2]
    faces = [inp["face"] * (0.5 + 0.1 * i) for i in range(16)]
    z = [[gear.design(inp["power_kw"], inp["rpm"], inp["z1"], inp["z2"], m, f, inp["allow_mpa"],
                      **{k: v for k, v in inp.items() if k in EXTRA})[key] for m in mods]
         for f in faces]
    scene = {"xaxis": {"title": {"text": "module"}}, "yaxis": {"title": {"text": "face mm"}},
             "zaxis": {"title": {"text": title}}}
    return {"title": title, "data": [{"type": "surface", "x": mods, "y": faces, "z": z,
                                      "colorscale": "Turbo"}], "scene": scene}


def material_bars(inp):
    """3D bars: bending and pitting safety factor of each library material."""
    data, names = [], list(gear.MATERIALS)
    for i, name in enumerate(names):
        bend, cont, young = gear.MATERIALS[name]
        extra = {k: v for k, v in inp.items() if k in EXTRA}
        extra.update(allow_contact_mpa=cont, young_gpa=young)
        r = gear.design(inp["power_kw"], inp["rpm"], inp["z1"], inp["z2"], inp["module"],
                        inp["face"], bend, **extra)
        for row, (key, color) in enumerate((("safety_factor", "#22d3ee"),
                                            ("contact_safety_factor", "#f472b6"))):
            data.append({"type": "scatter3d", "mode": "lines", "x": [i, i], "y": [row, row],
                         "z": [0, r[key]], "line": {"width": 18, "color": color},
                         "name": f"{name}: {key}"})
    scene = {"xaxis": {"tickvals": list(range(len(names))), "ticktext": names},
             "yaxis": {"tickvals": [0, 1], "ticktext": ["bending", "pitting"]},
             "zaxis": {"title": {"text": "safety factor"}}}
    return {"title": "Materials", "data": data, "scene": scene}


def force_view(inp, gears):
    """Forces on the pinion tooth at the pitch point, drawn over see-through gears."""
    extra = {k: v for k, v in inp.items() if k in EXTRA}
    r = gear.design(*(inp[k] for k in ("power_kw", "rpm", "z1", "z2", "module", "face", "allow_mpa")),
                    **extra)
    start = (r["pitch_dia_pinion_mm"] / 2, 0.0, inp["face"] * 1.15)
    forces = [("Tangential", r["tangential_load_N"], (0, -1, 0), "#4ade80"),
              ("Radial", r["radial_load_N"], (-1, 0, 0), "#f87171"),
              ("Axial", r["axial_load_N"], (0, 0, 1), "#c084fc")]
    biggest = max(f[1] for f in forces)
    data = [{**g, "opacity": 0.35} for g in gears["data"]]
    for name, value, direction, color in forces:
        if value <= 0:
            continue
        length = r["pitch_dia_pinion_mm"] / 2 * value / biggest
        end = [s + length * d for s, d in zip(start, direction)]
        data.append({"type": "scatter3d", "mode": "lines+text", "x": [start[0], end[0]],
                     "y": [start[1], end[1]], "z": [start[2], end[2]],
                     "line": {"width": 10, "color": color}, "text": ["", f"{name} {value:.0f} N"],
                     "textfont": {"color": color, "size": 14}})
        data.append({"type": "cone", "x": [end[0]], "y": [end[1]], "z": [end[2]],
                     "u": [direction[0]], "v": [direction[1]], "w": [direction[2]],
                     "sizemode": "absolute", "sizeref": length * 0.2, "anchor": "tip",
                     "colorscale": [[0, color], [1, color]], "showscale": False})
    return {"title": "Forces", "data": data, "scene": {"aspectmode": "data"}}


def power_map(inp):
    """Max power over speed x face width (targets: bending SF 1.5, pitting SF 1.2)."""
    speeds = [inp["rpm"] * (0.25 + 0.125 * i) for i in range(15)]
    faces = [inp["face"] * (0.5 + 0.1 * i) for i in range(16)]
    z = [[design_insights.power_capacity({**inp, "rpm": n, "face": f})["max_power_kw"] for n in speeds]
         for f in faces]
    scene = {"xaxis": {"title": {"text": "pinion rpm"}}, "yaxis": {"title": {"text": "face mm"}},
             "zaxis": {"title": {"text": "max kW"}}}
    data = [{"type": "surface", "x": speeds, "y": faces, "z": z, "colorscale": "Viridis"},
            {"type": "scatter3d", "mode": "markers+text", "x": [inp["rpm"]], "y": [inp["face"]],
             "z": [inp["power_kw"]], "text": ["your design"], "marker": {"size": 6, "color": "#f87171"}}]
    return {"title": "Power map", "data": data, "scene": scene}


def design_space(inp):
    """Module x face x mass of candidate designs, green if both targets pass."""
    groups = {True: [], False: []}
    for m in gear.STD_MODULES:
        if not inp["module"] / 2 <= m <= inp["module"] * 2:
            continue
        for k in (8, 9, 10, 11, 12, 13, 14):
            trial = {**inp, "module": m, "face": k * m}
            _, rows = design_insights.health_check(trial)
            row = design_insights.with_mass(trial, [{"module": m, "face_mm": k * m}])[0]
            groups[all(x["status"] == "PASS" for x in rows[:2])].append((m, k * m, row["mass_kg"]))
    data = []
    for passed, color, name in ((True, "#4ade80", "pass"), (False, "#f87171", "fail")):
        x, y, z = (list(c) for c in zip(*groups[passed])) if groups[passed] else ([], [], [])
        data.append({"type": "scatter3d", "mode": "markers", "x": x, "y": y, "z": z, "name": name,
                     "marker": {"size": 5, "color": color}})
    scene = {"xaxis": {"title": {"text": "module"}}, "yaxis": {"title": {"text": "face mm"}},
             "zaxis": {"title": {"text": "mass kg"}}}
    return {"title": "Design space", "data": data, "scene": scene}


EXTRA = ("service_factor", "allow_contact_mpa", "young_gpa", "efficiency", "helix_deg", "x1", "x2")


def prism(pts, z0, z1):
    """Extrude a convex counter-clockwise polygon from z0 to z1."""
    n = len(pts)
    v = [(x, y, z) for z in (z0, z1) for x, y in pts]
    tri = []
    for a in range(n):
        b = (a + 1) % n
        tri += [(a, b, b + n), (a, b + n, a + n)]
    for a in range(1, n - 1):
        tri += [(0, a + 1, a), (n, n + a, n + a + 1)]
    return v, tri


def mesh(parts, color, name, **meta):
    """Join (vertices, triangles) parts into one mesh3d trace with animation data."""
    v, tri = [], []
    for pv, pt in parts:
        tri += [tuple(i + len(v) for i in t) for t in pt]
        v += pv
    x, y, z = (list(c) for c in zip(*v))
    i, j, k = (list(c) for c in zip(*tri))
    return {"type": "mesh3d", "x": x, "y": y, "z": z, "i": i, "j": j, "k": k, "color": color,
            "flatshading": True, "name": name, "meta": meta}


def spun(z, m, face, color, name, at=(0.0, 0.0), phase=0.0, w=1.0, orbit=0.0, z0=0.0):
    """Gear at `at`, turned by `phase`; turns w rad (and orbits the origin `orbit` rad) per input rad."""
    c, s = math.cos(phase), math.sin(phase)
    g = gear_mesh([(x * c - y * s, x * s + y * c) for x, y in gear.profile(z, m, n=6)], 0, face, color, name)
    g["x"] = [x + at[0] for x in g["x"]]
    g["y"] = [y + at[1] for y in g["y"]]
    g["z"] = [h + z0 for h in g["z"]]
    g["meta"] = {"cx": at[0], "cy": at[1], "w": w, "o": orbit}
    return g


def view(title, data, note):
    return {"title": title, "data": data, "anim": True, "note": note,
            "scene": {"aspectmode": "data"}}


def planetary(inp, zs=24, zr=72, count=3):
    """Ring-fixed planetary set (illustrative tooth counts, your module)."""
    m, face = inp["module"], inp["face"]
    zp = (zr - zs) // 2
    wc = zs / (zs + zr)
    data = [spun(zs, m, face, "#facc15", "sun")]
    for k in range(count):
        a = 2 * math.pi * k / count
        at = (m * (zs + zp) / 2 * math.cos(a), m * (zs + zp) / 2 * math.sin(a))
        data.append(spun(zp, m, face, "#22d3ee", f"planet {k + 1}", at,
                         a + math.pi + math.pi / zp + a * zs / zp, wc * (1 - zr / zp), wc))
    data.append(ring_mesh(zr, m, face, phase=math.pi * (zp + 1) / zr))
    rpm = inp["rpm"]
    return view("Planetary", data, f"Sun {rpm:.0f} rpm, carrier {rpm * wc:.0f} rpm, ring fixed. "
                f"Teeth {zs}/{zp}/{zr} are an example.")


def rack_pinion_view(inp):
    m, face, z = inp["module"], inp["face"], inp["z1"]
    r, p, t = m * z / 2, math.pi * m, math.tan(gear.PHI)
    top, root = -r + m, -r - 1.25 * m
    half = z // 2 + 4
    parts = []
    for k in range(-half, half):
        x = (k + 0.5) * p
        lo, hi = p / 4 + 1.25 * m * t, p / 4 - m * t
        parts.append(prism([(x - lo, root), (x + lo, root), (x + hi, top), (x - hi, top)], 0, face))
    parts.append(prism([(-half * p, root - 2 * m), (half * p, root - 2 * m),
                        (half * p, root), (-half * p, root)], 0, face))
    data = [spun(z, m, face, "#22d3ee", "pinion", phase=-math.pi / 2),
            mesh(parts, "#f59e0b", "rack", v=r, p=p)]
    speed = math.pi * m * z * inp["rpm"] / 60000
    return view("Rack & pinion", data, f"Rack speed {speed:.2f} m/s")


def two_stage_view(inp):
    z1, z2, face = inp["z1"], inp["z2"], inp["face"]
    m = inp["module"]
    a, u, up = m * (z1 + z2) / 2, z1 / z2, 1.6 * face
    back = math.pi + math.pi / z2
    data = [spun(z1, m, face, "#22d3ee", "input pinion"),
            spun(z2, m, face, "#f59e0b", "stage 1 gear", (a, 0), back, -u),
            spun(z1, m, face, "#4ade80", "stage 2 pinion", (a, 0), 0, -u, z0=up),
            spun(z2, m, face, "#f472b6", "output gear", (2 * a, 0), back, u * u, z0=up)]
    for x, lo, hi, w in ((0, -face, 2 * face, 1), (a, -face, up + 2 * face, -u),
                         (2 * a, up - face, up + 2 * face, u * u)):
        ring = [(x + 2 * m * math.cos(i * math.pi / 8), 2 * m * math.sin(i * math.pi / 8))
                for i in range(16)]
        data.append(mesh([prism(ring, lo, hi)], "#cbd5e1", "shaft", cx=x, cy=0, w=w, o=0))
    return view("Two-stage", data, f"Ratio {1 / u ** 2:.2f}:1, output {inp['rpm'] * u * u:.0f} rpm")


def ring_mesh(zr, m, face, **meta):
    """Internal ring gear (approximate tooth form) with a plain outer rim."""
    phase = meta.pop("phase", 0.0)
    c, s = math.cos(phase), math.sin(phase)
    inner = [(x * c - y * s, x * s + y * c) for x, y in gear.profile(zr, m, n=4)]
    n, rad = len(inner), m * zr / 2 + 4 * m
    outer = [(rad * x / math.hypot(x, y), rad * y / math.hypot(x, y)) for x, y in inner]
    v = [(x, y, h) for h in (0, face) for ring in (inner, outer) for x, y in ring]
    tri = []
    for a in range(n):
        b = (a + 1) % n
        ia, ib, oa, ob, t = a, b, n + a, n + b, 2 * n
        for p, q, r, u in ((ia + t, oa + t, ob + t, ib + t), (ia, ib, ob, oa),
                           (oa, ob, ob + t, oa + t), (ib, ia, ia + t, ib + t)):
            tri += [(p, q, r), (p, r, u)]
    return mesh([(v, tri)], "#64748b", "ring", **meta)


def internal_view(inp):
    m, z1 = inp["module"], inp["z1"]
    zr = max(inp["z2"], z1 + 12)
    data = [spun(z1, m, inp["face"], "#22d3ee", "pinion", (m * (zr - z1) / 2, 0)),
            ring_mesh(zr, m, inp["face"], cx=0, cy=0, w=z1 / zr, o=0)]
    return view("Internal gear", data, f"Ring {zr} teeth turns the same way at {inp['rpm'] * z1 / zr:.0f} rpm")


def bevel_view(inp):
    """90 degree straight bevel pair, teeth tapering to a common apex (schematic)."""
    z1, z2, m = inp["z1"], inp["z2"], inp["module"]
    d1 = math.atan(z1 / z2)
    width = min(inp["face"] / (m * z1 / (2 * math.sin(d1))), 0.35)
    data = []
    for z, other, phase, color, name, axis, w in (
            (z1, z2, 0.0, "#22d3ee", "bevel pinion", (0, 0, 1), 1.0),
            (z2, z1, math.pi + math.pi / z2, "#f59e0b", "bevel gear", (1, 0, 0), -z1 / z2)):
        g = spun(z, m, 1.0, color, name, phase=phase)
        top = m * other / 2
        k = [1 - width if h < 0.5 else 1.0 for h in g["z"]]
        x = [a * f for a, f in zip(g["x"], k)]
        y = [a * f for a, f in zip(g["y"], k)]
        h = [top * f for f in k]
        if axis == (1, 0, 0):
            x, h = h, [-a for a in x]
        g.update(x=x, y=y, z=h, meta={"ax": axis, "w": w})
        data.append(g)
    return view("Bevel", data, f"90 degree pair, gear {inp['rpm'] * z1 / z2:.0f} rpm (schematic teeth)")


def worm_view(inp, starts=1, q=10):
    m, z, face = inp["module"], max(inp["z2"], 20), min(inp["face"], 8 * inp["module"])
    pitch, rw = math.pi * m, q * m / 2
    cy = -(m * z / 2 + rw)
    seg, turns = 32, 8
    rows = turns * 16
    v = []
    for i in range(rows + 1):
        x = (i / rows - 0.5) * turns * pitch
        for j in range(seg):
            phi = 2 * math.pi * j / seg
            u = (x / pitch - starts * j / seg) % 1
            r = rw + m * max(-1.2, min(1.0, 3.0 - 10 * min(u, 1 - u)))
            v.append((x, cy + r * math.cos(phi), r * math.sin(phi)))
    lo, hi = len(v), len(v) + 1
    v += [(-turns * pitch / 2, cy, 0), (turns * pitch / 2, cy, 0)]
    tri = []
    for j in range(seg):
        k = (j + 1) % seg
        for i in range(rows):
            a, b = i * seg, (i + 1) * seg
            tri += [(a + j, a + k, b + k), (a + j, b + k, b + j)]
        tri += [(lo, k, j), (hi, rows * seg + j, rows * seg + k)]
    data = [mesh([(v, tri)], "#22d3ee", "worm", ax=(1, 0, 0), c=(0, cy, 0), w=1),
            spun(z, m, face, "#f59e0b", "worm wheel", phase=-math.pi / 2 + math.pi / z,
                 w=-starts / z, z0=-face / 2)]
    return view("Worm", data, f"{starts}-start worm, ratio {z / starts:.0f}:1, "
                f"wheel {inp['rpm'] * starts / z:.1f} rpm (schematic)")


def torus(R, r, z0, n=48, k=12):
    v = []
    for i in range(n):
        a = 2 * math.pi * i / n
        for j in range(k):
            b = 2 * math.pi * j / k
            d = R + r * math.cos(b)
            v.append((d * math.cos(a), d * math.sin(a), z0 + r * math.sin(b)))
    tri = []
    for i in range(n):
        for j in range(k):
            a, b = i * k + j, (i + 1) % n * k + j
            c, d = (i + 1) % n * k + (j + 1) % k, i * k + (j + 1) % k
            tri += [(a, b, c), (a, c, d)]
    return v, tri


def sphere(x0, y0, r, n=12, k=8):
    v = [(x0 + r * math.sin(math.pi * j / k) * math.cos(2 * math.pi * i / n),
          y0 + r * math.sin(math.pi * j / k) * math.sin(2 * math.pi * i / n),
          -r * math.cos(math.pi * j / k)) for j in range(1, k) for i in range(n)]
    lo, hi = len(v), len(v) + 1
    v += [(x0, y0, -r), (x0, y0, r)]
    tri = []
    for i in range(n):
        m = (i + 1) % n
        for j in range(k - 2):
            a, b = j * n, (j + 1) * n
            tri += [(a + i, a + m, b + m), (a + i, b + m, b + i)]
        tri += [(lo, m, i), (hi, (k - 2) * n + i, (k - 2) * n + m)]
    return v, tri


def bearing_view(inp, balls=9):
    """Deep-groove ball bearing, outer ring fixed (proportions are illustrative)."""
    R = 4.0 * inp["module"]
    rb = R * 0.2
    wc = (R - rb) / (2 * R)
    data = [mesh([torus(R - 1.6 * rb, 0.6 * rb, 0)], "#22d3ee", "inner ring", cx=0, cy=0, w=1, o=0),
            mesh([torus(R + 1.6 * rb, 0.6 * rb, 0)], "#64748b", "outer ring")]
    for i in range(balls):
        a = 2 * math.pi * i / balls
        x, y = R * math.cos(a), R * math.sin(a)
        data.append(mesh([sphere(x, y, rb)], "#e2e8f0", f"ball {i + 1}", cx=x, cy=y, w=wc, o=wc))
    return view("Ball bearing", data, f"Shaft {inp['rpm']:.0f} rpm, cage {inp['rpm'] * wc:.0f} rpm")


def herringbone_view(inp, helix=25.0):
    z1, z2, m, face = inp["z1"], inp["z2"], inp["module"], inp["face"]
    a = m * (z1 + z2) / 2
    data = []
    for z, cx, phase, w, sign, color, name in (
            (z1, 0, 0.0, 1.0, 1, "#22d3ee", "pinion"),
            (z2, a, math.pi + math.pi / z2, -z1 / z2, -1, "#f59e0b", "gear")):
        c, sn = math.cos(phase), math.sin(phase)
        outline = [(cx + x * c - y * sn, x * sn + y * c) for x, y in gear.profile(z, m, n=6)]
        twist = sign * face / 2 * math.tan(math.radians(helix)) / (m * z / 2)
        g = gear_mesh(outline, cx, face / 2, color, name, twist, 8)
        v = list(zip(g["x"], g["y"], g["z"]))
        tri = list(zip(g["i"], g["j"], g["k"]))
        mirrored = ([(x, y, face - h) for x, y, h in v], [(p, r, q) for p, q, r in tri])
        data.append(mesh([(v, tri), mirrored], color, name, cx=cx, cy=0, w=w, o=0))
    return view("Herringbone", data, f"{helix:.0f} degree double helix, axial forces cancel")


def gearbox_view(inp):
    z1, z2, m, face = inp["z1"], inp["z2"], inp["module"], inp["face"]
    a, u = m * (z1 + z2) / 2, z1 / z2
    data = [spun(z1, m, face, "#22d3ee", "pinion"),
            spun(z2, m, face, "#f59e0b", "gear", (a, 0), math.pi + math.pi / z2, -u)]
    for x, w, label in ((0, 1.0, "input"), (a, -u, "output")):
        ring = [(x + 2 * m * math.cos(i * math.pi / 8), 2 * m * math.sin(i * math.pi / 8))
                for i in range(16)]
        data.append(mesh([prism(ring, -face, 2 * face)], "#cbd5e1", label + " shaft", cx=x, cy=0, w=w, o=0))
        parts = []
        for z0 in (-0.6 * face, 1.6 * face):
            v, tri = torus(3 * m, 0.9 * m, z0)
            parts.append(([(px + x, py, pz) for px, py, pz in v], tri))
        data.append(mesh(parts, "#a78bfa", label + " bearings"))
    lo, hi = -m * z1 / 2 - 3 * m, a + m * z2 / 2 + 3 * m
    half = m * z2 / 2 + 3 * m
    box = mesh([prism([(lo, -half), (hi, -half), (hi, half), (lo, half)], -0.8 * face, 1.8 * face)],
               "#38bdf8", "housing")
    box["opacity"] = 0.1
    return view("Gearbox", data + [box], f"Ratio {1 / u:.2f}:1, output {inp['rpm'] * u:.0f} rpm")


def cycloidal_view(inp, pins=12):
    """Cycloidal reducer: ring pins fixed, eccentric disc (example proportions)."""
    m, face = inp["module"], min(inp["face"], 6 * inp["module"])
    R = 12 * m
    rr, E = 0.08 * R, 0.5 * R / pins
    outline = []
    for i in range(360):
        t = 2 * math.pi * i / 360
        psi = math.atan2(math.sin((1 - pins) * t), R / (E * pins) - math.cos((1 - pins) * t))
        outline.append((E + R * math.cos(t) - rr * math.cos(t + psi) - E * math.cos(pins * t),
                        -R * math.sin(t) + rr * math.sin(t + psi) + E * math.sin(pins * t)))
    disc = gear_mesh(outline, E, face, "#22d3ee", "cycloid disc")
    disc["meta"] = {"cx": E, "cy": 0, "w": -1 / (pins - 1), "o": 1}
    data = [disc]
    for k in range(pins):
        a = 2 * math.pi * k / pins
        ring = [(R * math.cos(a) + rr * math.cos(i * math.pi / 8), R * math.sin(a) + rr * math.sin(i * math.pi / 8))
                for i in range(16)]
        data.append(mesh([prism(ring, 0, face)], "#94a3b8", f"pin {k + 1}"))
    cam = [(E + 2 * m * math.cos(i * math.pi / 12), 2 * m * math.sin(i * math.pi / 12)) for i in range(24)]
    data.append(mesh([prism(cam, -face, 1.5 * face)], "#f59e0b", "eccentric", cx=0, cy=0, w=1, o=0))
    return view("Cycloidal drive", data, f"Ratio {pins - 1}:1, output {inp['rpm'] / (pins - 1):.0f} rpm, reversed")


def belt_view(inp, beads=60, samples=600):
    """Open belt on two pulleys sized from the gear pitch diameters."""
    r1, r2 = inp["module"] * inp["z1"] / 2, inp["module"] * inp["z2"] / 2
    face, C = inp["face"], 2.2 * (r1 + r2)
    b = math.asin((r1 - r2) / C)
    top = math.pi / 2 - b

    def arc(cx, r, a0, a1, n=200):
        return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), r * math.sin(a0 + (a1 - a0) * i / n))
                for i in range(n + 1)]
    loop = arc(0, r1, top, 2 * math.pi - top) + arc(C, r2, -top, top)
    loop.append(loop[0])
    lengths = [math.dist(p, q) for p, q in zip(loop, loop[1:])]
    total, path, seg, done = sum(lengths), [], 0, 0.0
    for i in range(samples):
        d = total * i / samples
        while done + lengths[seg] < d:
            done += lengths[seg]
            seg += 1
        f = (d - done) / lengths[seg] if lengths[seg] else 0
        path.append([p + (q - p) * f for p, q in zip(loop[seg], loop[seg + 1])])
    data = []
    for cx, r, w, color, name in ((0, r1, 1.0, "#22d3ee", "driver"), (C, r2, r1 / r2, "#f59e0b", "driven")):
        disc = [(cx + r * 0.95 * math.cos(i * math.pi / 24), r * 0.95 * math.sin(i * math.pi / 24))
                for i in range(48)]
        spoke = [(cx - r * 0.1, -r * 0.8), (cx + r * 0.1, -r * 0.8), (cx + r * 0.1, r * 0.8), (cx - r * 0.1, r * 0.8)]
        data.append(mesh([prism(disc, 0, face)], color, name, cx=cx, cy=0, w=w, o=0))
        data.append(mesh([prism(spoke, face, face * 1.15)], "#e2e8f0", name + " spoke", cx=cx, cy=0, w=w, o=0))
    size = total / beads * 0.3
    starts = [i * samples // beads for i in range(beads)]
    parts = []
    for k in starts:
        x, y = path[k]
        sq = [(x - size, y - size), (x + size, y - size), (x + size, y + size), (x - size, y + size)]
        parts.append(prism(sq, 0, face))
    data.append(mesh(parts, "#64748b", "belt", path=path, n=8, starts=starts,
                     rate=r1 * samples / total))
    return view("Belt drive", data, f"Driven pulley {inp['rpm'] * r1 / r2:.0f} rpm, same direction")


def disc_points(x, y, r, n=32):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def bar_points(x0, x1, half):
    return [(x0, -half), (x1, -half), (x1, half), (x0, half)]


def slider_crank_view(inp):
    """Crank, connecting rod and piston; frames are [turn, dx, dy] per input degree."""
    m = inp["module"]
    r, L = 6 * m, 20 * m
    crank, rod, piston = [], [], []
    for deg in range(360):
        t = math.radians(deg)
        phi = -math.asin(r * math.sin(t) / L)
        crank.append([t, 0, 0])
        rod.append([phi, r * math.cos(t) - r, r * math.sin(t)])
        piston.append([0, r * math.cos(t) + L * math.cos(phi) - r - L, 0])
    data = [mesh([prism(bar_points(0, r, 1.5 * m), 0, 2 * m), prism(disc_points(0, 0, 3 * m), -2 * m, 0)],
                 "#22d3ee", "crank", frames=crank, cx=0, cy=0),
            mesh([prism(bar_points(r, r + L, m), 2 * m, 4 * m)], "#f59e0b", "connecting rod",
                 frames=rod, cx=r, cy=0),
            mesh([prism(bar_points(r + L - 3 * m, r + L + 3 * m, 5 * m), -3 * m, 7 * m)],
                 "#cbd5e1", "piston", frames=piston, cx=0, cy=0)]
    data[2]["opacity"] = 0.5
    return view("Piston and crank", data, f"Stroke {2 * r:.0f} mm, {inp['rpm']:.0f} rpm (example proportions)")


def geneva_view(inp):
    """Four-slot Geneva drive: the wheel indexes 90 degrees once per driver turn."""
    m = inp["module"]
    C = 20 * m
    a = C * math.sin(math.pi / 4)
    w, th = 1.2 * m, 3 * m
    driver, wheel = [], []
    for deg in range(360):
        t = math.radians((deg + 180) % 360 - 180)
        if abs(t) <= math.pi / 4:
            psi = math.atan2(a * math.sin(t), a * math.cos(t) - C) % (2 * math.pi) - math.pi
        else:
            psi = -math.pi / 4 if t > 0 else math.pi / 4
        driver.append([math.radians(deg), 0, 0])
        wheel.append([psi, 0, 0])
    end = math.sqrt(a * a - w * w)
    lo = math.asin(w / a)
    quarter = [(w, w), (end, w)] + [(a * math.cos(q), a * math.sin(q)) for q in
                                    (lo + (math.pi / 2 - 2 * lo) * i / 16 for i in range(1, 16))] + [(w, end)]
    parts = [prism(disc_points(C, 0, 2.5 * m), -th, th)]
    for k in range(4):
        c, sn = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)
        parts.append(prism([(C + x * c - y * sn, x * sn + y * c) for x, y in quarter], 0, th))
    data = [mesh(parts, "#f59e0b", "Geneva wheel", frames=wheel, cx=C, cy=0),
            mesh([prism(disc_points(0, 0, 3 * m), -2 * th, -th), prism(bar_points(0, a, m), -2 * th, -th),
                  prism(disc_points(a, 0, 0.9 * w, 16), -th, th)], "#22d3ee", "driver and pin",
                 frames=driver, cx=0, cy=0)]
    return view("Geneva drive", data, f"{inp['rpm']:.0f} indexes per minute, 90 degrees each")


def universal_joint_view(inp, bend=30.0):
    """Hooke's joint: the output shaft speeds up and slows down twice per turn."""
    m, beta = inp["module"], math.radians(bend)

    def box(x0, x1, y0, y1, z0, z1):
        return prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)

    d, h, t = 8 * m, 5 * m, m
    first = [box(-d, -d + 2 * t, -h - t, h + t, -t, t), box(-d, t, h - t, h + t, -t, t),
             box(-d, t, -h - t, -h + t, -t, t), box(-d - 12 * m, -d, -1.5 * m, 1.5 * m, -1.5 * m, 1.5 * m),
             box(-t / 2, t / 2, -h, h, -t / 2, t / 2)]
    second = [box(d - 2 * t, d, -t, t, -h - t, h + t), box(-t, d, -t, t, h - t, h + t),
              box(-t, d, -t, t, -h - t, -h + t), box(d, d + 12 * m, -1.5 * m, 1.5 * m, -1.5 * m, 1.5 * m),
              box(-t / 2, t / 2, -t / 2, t / 2, -h, h)]
    c, sn = math.cos(beta), math.sin(beta)
    second = [([(x * c - y * sn, x * sn + y * c, z) for x, y, z in v], tri) for v, tri in second]
    out = [math.atan2(math.sin(math.radians(q)), c * math.cos(math.radians(q))) for q in range(360)]
    data = [mesh(first, "#22d3ee", "input yoke", ax=(1, 0, 0), w=1),
            mesh(second, "#f59e0b", "output yoke", ax=(c, sn, 0), angles=out)]
    rpm = inp["rpm"]
    return view("Universal joint", data, f"{bend:.0f} degree bend, output varies {rpm * c:.0f} to {rpm / c:.0f} rpm")


def scotch_yoke_view(inp):
    """Scotch yoke: turns rotation into a pure sine stroke."""
    m = inp["module"]
    r = 8 * m
    crank = [[math.radians(q), 0, 0] for q in range(360)]
    slide = [[0, r * (math.cos(math.radians(q)) - 1), 0] for q in range(360)]
    yoke = [prism(bar_points(r - 3 * m, r - 1.2 * m, r + 2 * m), 0, 2 * m),
            prism(bar_points(r + 1.2 * m, r + 3 * m, r + 2 * m), 0, 2 * m),
            prism(bar_points(r + 3 * m, r + 22 * m, 1.5 * m), 0, 2 * m)]
    data = [mesh([prism(disc_points(0, 0, r + 1.5 * m), -3 * m, -m),
                  prism(disc_points(r, 0, m, 16), -m, 3 * m)], "#22d3ee", "crank and pin",
                 frames=crank, cx=0, cy=0),
            mesh(yoke, "#f59e0b", "yoke", frames=slide, cx=0, cy=0)]
    return view("Scotch yoke", data, f"Stroke {2 * r:.0f} mm, {inp['rpm']:.0f} rpm (example proportions)")


def cam_follower_view(inp):
    """Eccentric cam with a flat-faced follower (example proportions)."""
    m = inp["module"]
    base, lift = 6 * m, 5 * m
    outline = []
    for i in range(180):
        a = 2 * math.pi * i / 180
        r = base + lift * ((1 + math.cos(a)) / 2) ** 2
        outline.append((r * math.cos(a), r * math.sin(a)))

    def height(t):  # a flat follower rests on the highest point of the turned cam
        c, s = math.cos(t), math.sin(t)
        return max(x * s + y * c for x, y in outline)

    start = height(0)
    cam = [[math.radians(q), 0, 0] for q in range(360)]
    follower = [[0, 0, height(math.radians(q)) - start] for q in range(360)]
    plate = [(-9 * m, start), (9 * m, start), (9 * m, start + 2 * m), (-9 * m, start + 2 * m)]
    stem = [(-1.5 * m, start + 2 * m), (1.5 * m, start + 2 * m), (1.5 * m, start + 16 * m), (-1.5 * m, start + 16 * m)]
    disc = gear_mesh(outline, 0, 3 * m, "#22d3ee", "cam")
    disc["meta"] = {"frames": cam, "cx": 0, "cy": 0}
    data = [disc, mesh([prism(plate, 0, 3 * m), prism(stem, 0, 3 * m)], "#f59e0b", "follower",
                       frames=follower, cx=0, cy=0)]
    rise = max(f[2] for f in follower) - min(f[2] for f in follower)
    return view("Cam and follower", data, f"Follower travel {rise:.1f} mm, {inp['rpm']:.0f} rpm")


def lead_screw_view(inp, turns=5, seg=24):
    """Single-start lead screw driving a nut out and back (example proportions)."""
    m = inp["module"]
    pitch, R, rows = 3 * m, 3 * m, 14 * 12
    v = []
    for i in range(rows + 1):
        x = (i / rows - 0.5) * 14 * pitch
        for j in range(seg):
            phi = 2 * math.pi * j / seg
            u = (x / pitch - j / seg) % 1
            r = R + 0.8 * m * max(-1.0, min(1.0, 2.0 - 8 * min(u, 1 - u)))
            v.append((x, r * math.cos(phi), r * math.sin(phi)))
    lo, hi = len(v), len(v) + 1
    v += [(-7 * pitch, 0, 0), (7 * pitch, 0, 0)]
    tri = []
    for j in range(seg):
        k = (j + 1) % seg
        for i in range(rows):
            a, b = i * seg, (i + 1) * seg
            tri += [(a + j, a + k, b + k), (a + j, b + k, b + j)]
        tri += [(lo, k, j), (hi, rows * seg + j, rows * seg + k)]
    stroke = [1 - abs(1 - q / 180) for q in range(360)]  # 0 -> 1 -> 0
    angles = [-2 * math.pi * turns * f for f in stroke]
    frames = [[0, turns * pitch * (f - 0.5), 0] for f in stroke]
    h, t = 6 * m, 1.5 * m
    walls = []
    for y0, y1, z0, z1 in ((h - t, h, -h, h), (-h, t - h, -h, h), (t - h, h - t, h - t, h), (t - h, h - t, -h, t - h)):
        walls.append(prism([(-pitch, y0), (pitch, y0), (pitch, y1), (-pitch, y1)], z0, z1))
    nut = mesh(walls, "#f59e0b", "nut", frames=frames, cx=0, cy=0)
    nut["opacity"] = 0.6
    data = [mesh([(v, tri)], "#cbd5e1", "screw", ax=(1, 0, 0), angles=angles), nut]
    return view("Lead screw", data, f"Lead {pitch:.1f} mm, nut speed {pitch * inp['rpm'] / 60:.0f} mm/s")


def oldham_view(inp):
    """Oldham coupling: joins two parallel, offset shafts at equal speed."""
    m = inp["module"]
    R, e, t = 10 * m, 3 * m, 2 * m
    same = [[math.radians(q), 0, 0] for q in range(360)]
    mid = [[math.radians(q), e * math.cos(math.radians(q)) ** 2,
            e * math.cos(math.radians(q)) * math.sin(math.radians(q))] for q in range(360)]
    first = [prism(disc_points(0, 0, R), -2 * t, -t), prism(disc_points(0, 0, 2 * m), -8 * t, -2 * t),
             prism(bar_points(-R, R, m), -t, 0)]
    centre = [prism(disc_points(0, 0, R), 0, t)]
    last = [prism(disc_points(e, 0, R), 2 * t, 3 * t), prism(disc_points(e, 0, 2 * m), 3 * t, 9 * t),
            prism([(e - m, -R), (e + m, -R), (e + m, R), (e - m, R)], t, 2 * t)]
    data = [mesh(first, "#22d3ee", "input hub", frames=same, cx=0, cy=0),
            mesh(centre, "#a78bfa", "middle disc", frames=mid, cx=0, cy=0),
            mesh(last, "#f59e0b", "output hub", frames=same, cx=e, cy=0)]
    data[1]["opacity"] = 0.6
    return view("Oldham coupling", data, f"Offset {e:.0f} mm, both shafts {inp['rpm']:.0f} rpm")


ABOUT = {
    "Planetary": "The planets roll between the sun and the fixed ring and carry the output.",
    "Rack & pinion": "Turns rotation into straight-line motion.",
    "Worm": "One worm turn moves the wheel by one tooth, giving a large reduction.",
    "Cycloidal drive": "The eccentric wobbles the disc against fixed pins for a large ratio.",
    "Geneva drive": "The pin turns the wheel in steps, with a pause between steps.",
    "Universal joint": "Joins shafts at an angle. A single joint does not give constant output speed.",
    "Scotch yoke": "The pin slides in a slot, giving a pure sine stroke.",
    "Cam and follower": "The cam shape decides how the follower moves.",
    "Lead screw": "Each screw turn moves the nut by one lead.",
    "Oldham coupling": "The middle disc slides on both hubs to absorb the shaft offset.",
}


def four_bar_view(inp):
    """Crank-rocker four-bar linkage with the path of the coupler midpoint."""
    m = inp["module"]
    a, b, c, d = 4 * m, 14 * m, 10 * m, 12 * m

    def joints(t):
        A = (a * math.cos(t), a * math.sin(t))
        dx, dy = d - A[0], -A[1]
        L = math.hypot(dx, dy)
        along = (b * b - c * c + L * L) / (2 * L)
        up = math.sqrt(b * b - along * along)
        return A, (A[0] + (along * dx - up * dy) / L, A[1] + (along * dy + up * dx) / L)

    def link(p, q, z, color, name, **meta):
        length = math.dist(p, q)
        nx, ny = -(q[1] - p[1]) / length * m, (q[0] - p[0]) / length * m
        pts = [(p[0] - nx, p[1] - ny), (q[0] - nx, q[1] - ny), (q[0] + nx, q[1] + ny), (p[0] + nx, p[1] + ny)]
        ends = [prism(disc_points(x, y, 1.3 * m, 16), z, z + 1.5 * m) for x, y in (p, q)]
        return mesh([prism(pts, z, z + 1.5 * m)] + ends, color, name, **meta)

    def angle(p, q):
        return math.atan2(q[1] - p[1], q[0] - p[0])

    A0, B0 = joints(0)
    crank, coupler, rocker, path = [], [], [], []
    for q in range(360):
        t = math.radians(q)
        A, B = joints(t)
        crank.append([t, 0, 0])
        coupler.append([angle(A, B) - angle(A0, B0), A[0] - A0[0], A[1] - A0[1]])
        rocker.append([angle((d, 0), B) - angle((d, 0), B0), 0, 0])
        path.append(((A[0] + B[0]) / 2, (A[1] + B[1]) / 2))
    path.append(path[0])
    data = [link((0, 0), A0, 0, "#22d3ee", "crank", frames=crank, cx=0, cy=0),
            link(A0, B0, 2 * m, "#f59e0b", "coupler", frames=coupler, cx=A0[0], cy=A0[1]),
            link((d, 0), B0, 0, "#a78bfa", "rocker", frames=rocker, cx=d, cy=0),
            link((0, 0), (d, 0), -2 * m, "#64748b", "frame"),
            {"type": "scatter3d", "mode": "lines", "name": "coupler path", "x": [p[0] for p in path],
             "y": [p[1] for p in path], "z": [3.6 * m] * len(path), "line": {"color": "#4ade80", "width": 5}}]
    return view("Four-bar linkage", data, f"Crank-rocker, crank {inp['rpm']:.0f} rpm")


ABOUT_PA = {
    "Radial engine": "ਸਾਰੇ pistons ਇੱਕੋ crank pin ਨਾਲ ਜੁੜੇ ਹਨ ਅਤੇ ਵਾਰੀ-ਵਾਰੀ ਅੱਗੇ-ਪਿੱਛੇ ਚੱਲਦੇ ਹਨ।",
    "Quick return": "Shaper ਮਸ਼ੀਨ ਵਿੱਚ ਵਰਤਿਆ ਜਾਂਦਾ ਹੈ। ਵਾਪਸੀ stroke ਕੱਟਣ ਵਾਲੇ stroke ਨਾਲੋਂ ਤੇਜ਼ ਹੁੰਦਾ ਹੈ।",
    "3D gears": "ਦੋ ਦੰਦਾਂ ਵਾਲੇ ਪਹੀਏ ਇੱਕ-ਦੂਜੇ ਨੂੰ ਉਲਟ ਦਿਸ਼ਾ ਵਿੱਚ ਘੁਮਾਉਂਦੇ ਹਨ।",
    "Planetary": "Planet gears, sun ਅਤੇ ਸਥਿਰ ring ਦੇ ਵਿਚਕਾਰ ਘੁੰਮਦੇ ਹਨ।",
    "Rack & pinion": "ਘੁੰਮਣ ਨੂੰ ਸਿੱਧੀ ਹਰਕਤ ਵਿੱਚ ਬਦਲਦਾ ਹੈ।",
    "Worm": "Worm ਦਾ ਇੱਕ ਚੱਕਰ wheel ਨੂੰ ਇੱਕ ਦੰਦ ਅੱਗੇ ਵਧਾਉਂਦਾ ਹੈ।",
    "Cycloidal drive": "Disc ਸਥਿਰ pins ਨਾਲ ਘੁੰਮ ਕੇ ਵੱਡੀ speed reduction ਦਿੰਦੀ ਹੈ।",
    "Geneva drive": "Pin, wheel ਨੂੰ ਰੁਕ-ਰੁਕ ਕੇ ਕਦਮਾਂ ਵਿੱਚ ਘੁਮਾਉਂਦੀ ਹੈ।",
    "Universal joint": "ਟੇਢੀਆਂ shafts ਨੂੰ ਜੋੜਦਾ ਹੈ। Output ਦੀ ਸਪੀਡ ਵਧਦੀ-ਘਟਦੀ ਰਹਿੰਦੀ ਹੈ।",
    "Scotch yoke": "Slot ਵਿੱਚ ਚੱਲਦੀ pin ਸਿੱਧੀ ਅੱਗੇ-ਪਿੱਛੇ ਹਰਕਤ ਦਿੰਦੀ ਹੈ।",
    "Cam and follower": "Cam ਦੀ ਸ਼ਕਲ follower ਦੀ ਹਰਕਤ ਤੈਅ ਕਰਦੀ ਹੈ।",
    "Lead screw": "Screw ਦੇ ਹਰ ਚੱਕਰ ਨਾਲ nut ਇੱਕ lead ਅੱਗੇ ਵਧਦਾ ਹੈ।",
    "Oldham coupling": "ਵਿਚਕਾਰਲੀ disc ਦੋਵਾਂ shafts ਦੇ offset ਨੂੰ ਸੰਭਾਲਦੀ ਹੈ।",
    "Four-bar linkage": "Crank ਪੂਰਾ ਘੁੰਮਦਾ ਹੈ ਅਤੇ rocker ਅੱਗੇ-ਪਿੱਛੇ ਝੂਲਦਾ ਹੈ।",
}


def quick_return_view(inp):
    """Crank and slotted lever: the ram returns faster than it cuts."""
    m = inp["module"]
    r, h, H = 5 * m, 12 * m, 26 * m

    def pin(t):
        return r * math.cos(t), h + r * math.sin(t)

    x0, y0 = pin(0)
    start = math.atan2(y0, x0)
    crank, lever, ram = [], [], []
    for q in range(360):
        x, y = pin(math.radians(q))
        crank.append([math.radians(q), 0, 0])
        lever.append([math.atan2(y, x) - start, 0, 0])
        ram.append([0, H * x / y - H * x0 / y0, 0])

    def bar(p, q, z, half):
        length = math.dist(p, q)
        nx, ny = -(q[1] - p[1]) / length * half, (q[0] - p[0]) / length * half
        return prism([(p[0] - nx, p[1] - ny), (q[0] - nx, q[1] - ny), (q[0] + nx, q[1] + ny),
                      (p[0] + nx, p[1] + ny)], z, z + 1.5 * m)

    tip = 1.2 * H / math.sin(start)
    cx = H * x0 / y0
    data = [mesh([bar((0, h), (x0, y0), -2 * m, m), prism(disc_points(x0, y0, 0.8 * m, 16), -2 * m, 2 * m)],
                 "#22d3ee", "crank and pin", frames=crank, cx=0, cy=h),
            mesh([bar((0, 0), (tip * math.cos(start), tip * math.sin(start)), 0, m)],
                 "#f59e0b", "slotted lever", frames=lever, cx=0, cy=0),
            mesh([prism([(cx - 5 * m, H - 1.5 * m), (cx + 5 * m, H - 1.5 * m), (cx + 5 * m, H + 1.5 * m),
                         (cx - 5 * m, H + 1.5 * m)], 2 * m, 4 * m)], "#a78bfa", "ram", frames=ram, cx=0, cy=0)]
    half_swing = math.asin(r / h)
    ratio = (math.pi + 2 * half_swing) / (math.pi - 2 * half_swing)
    return view("Quick return", data, f"Cutting stroke takes {ratio:.2f} times as long as the return")


def radial_engine_view(inp, cylinders=5):
    """Radial engine with all rods on one crank pin (a simplification of the master rod)."""
    m = inp["module"]
    r, L = 4 * m, 16 * m
    data = [None]
    for k in range(cylinders):
        al = math.pi / 2 + 2 * math.pi * k / cylinders
        ux, uy = math.cos(al), math.sin(al)

        def state(t):
            P = (r * math.cos(t), r * math.sin(t))
            s = r * math.cos(t - al) + math.sqrt(L * L - (r * math.sin(t - al)) ** 2)
            return P, (s * ux, s * uy)

        P0, Q0 = state(math.pi / 2)
        a0 = math.atan2(Q0[1] - P0[1], Q0[0] - P0[0])
        rod_frames, piston_frames = [], []
        for q in range(360):
            P, Q = state(math.pi / 2 + math.radians(q))
            turn = math.atan2(Q[1] - P[1], Q[0] - P[0]) - a0
            rod_frames.append([turn, P[0] - P0[0], P[1] - P0[1]])
            piston_frames.append([0, Q[0] - Q0[0], Q[1] - Q0[1]])
        z = 0.9 * m * k
        length = math.dist(P0, Q0)
        nx, ny = -(Q0[1] - P0[1]) / length * 0.7 * m, (Q0[0] - P0[0]) / length * 0.7 * m
        rod = [(P0[0] - nx, P0[1] - ny), (Q0[0] - nx, Q0[1] - ny), (Q0[0] + nx, Q0[1] + ny), (P0[0] + nx, P0[1] + ny)]
        head = [(Q0[0] + x * ux - y * uy, Q0[1] + x * uy + y * ux)
                for x, y in ((-2 * m, -3 * m), (2 * m, -3 * m), (2 * m, 3 * m), (-2 * m, 3 * m))]
        data.append(mesh([prism(rod, z, z + 0.8 * m)], "#f59e0b", f"rod {k + 1}",
                         frames=rod_frames, cx=P0[0], cy=P0[1]))
        data.append(mesh([prism(head, -m, 5 * m)], "#cbd5e1", f"piston {k + 1}",
                         frames=piston_frames, cx=0, cy=0))
    crank = [[math.radians(q), 0, 0] for q in range(360)]
    data[0] = mesh([prism(disc_points(0, 0, r + m), -3 * m, -m), prism(disc_points(0, r, 1.2 * m, 16), -m, 5.5 * m)],
                   "#22d3ee", "crank", frames=crank, cx=0, cy=0)
    return view("Radial engine", data, f"{cylinders} cylinders, {inp['rpm']:.0f} rpm (schematic)")


def page(inp):
    """Full HTML page with all views. Gear drawing ignores profile shift."""
    z1, z2 = inp["z1"], inp["z2"]
    beta = math.radians(inp.get("helix_deg", 0.0))
    m = inp["module"] / math.cos(beta)  # transverse module
    p1, p2 = gear.mesh_profiles(z1, z2, m, n=6)
    a = m * (z1 + z2) / 2
    # Twist over the face at the pitch radius; the two gears have opposite hands.
    t1, t2 = (inp["face"] * math.tan(beta) / (m * z / 2) for z in (z1, z2))
    layers = 12 if beta else 1
    gears = {"title": "3D gears", "scene": {"aspectmode": "data"},
             "data": [gear_mesh(p1, 0, inp["face"], "#22d3ee", "pinion", t1, layers),
                      gear_mesh(p2, a, inp["face"], "#f59e0b", "gear", -t2, layers)]}
    for g, cx, w in zip(gears["data"], (0, a), (1.0, -z1 / z2)):
        g["meta"] = {"cx": cx, "cy": 0, "w": w, "o": 0}
    gears["anim"] = True
    gears["note"] = f"Pinion {inp['rpm']:.0f} rpm, gear {inp['rpm'] * z1 / z2:.0f} rpm"
    views = [gears, planetary(inp), rack_pinion_view(inp), two_stage_view(inp),
             internal_view(inp), bevel_view(inp), worm_view(inp),
             gearbox_view(inp), bearing_view(inp), herringbone_view(inp),
             cycloidal_view(inp), belt_view(inp),
             slider_crank_view(inp), geneva_view(inp),
             universal_joint_view(inp), scotch_yoke_view(inp),
             cam_follower_view(inp),
             lead_screw_view(inp), oldham_view(inp),
             four_bar_view(inp),
             quick_return_view(inp),
             radial_engine_view(inp), surface(inp, "safety_factor", "Bending SF"),
             surface(inp, "contact_safety_factor", "Pitting SF"), material_bars(inp), force_view(inp, gears), power_map(inp), design_space(inp)]
    for v in views:
        if v["title"] in ABOUT:
            v["note"] = f"{v['note']}. {ABOUT[v['title']]}" if v.get("note") else ABOUT[v["title"]]
    for v in views:
        v["pa"] = ABOUT_PA.get(v["title"], "")
    blob = json.dumps({"views": views}).replace("<", "\\u003c")
    return TEMPLATE.replace("__CDN__", CDN).replace("__DATA__", blob)


TEMPLATE = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Gear 3D</title>
<script src="__CDN__"></script><style>
body{margin:0;background:#0b1020;color:#e5e7eb;font-family:sans-serif}
select,button{background:#1f2937;color:#e5e7eb;border:1px solid #374151;border-radius:6px;padding:8px 10px;margin:4px}
#p{height:520px}label{display:inline-block;margin:4px 8px}#n{margin:6px 8px;color:#93c5fd}</style></head><body><div id="b"></div><div id="n"></div><div id="live"></div><div id="parts"></div><div id="p">Loading (needs internet)...</div>
<script>
let pa=false;const D=__DATA__,p=document.getElementById('p'),bar=document.getElementById('b'),note=document.getElementById('n'),live=document.getElementById('live');
let cur=0,orbit=true,spin=true,th=0,anim=true,t=0.8,el=28,dist=2.6,wire=false,gap=0,alpha=1,busy=false;
const base=D.views.map(v=>v.data.map(g=>g.meta&&{x:g.x.slice(),y:g.y.slice(),z:g.z.slice()}));
const eye=()=>{const e=el*Math.PI/180;return{x:dist*Math.cos(e)*Math.cos(t),y:dist*Math.cos(e)*Math.sin(t),z:dist*Math.sin(e)};};
const look=()=>Plotly.relayout(p,{'scene.camera.eye':eye()});
function pose(){const v=D.views[cur];if(!v.anim)return;const X=[],Y=[],Z=[],ids=[];
v.data.forEach((g,n)=>{const b=base[cur][n],m=g.meta;if(!b)return;let x=b.x,y=b.y,z=b.z;
if(m.frames){const f=m.frames[((Math.round(th*180/Math.PI)%360)+360)%360],c=Math.cos(f[0]),s=Math.sin(f[0]);
x=b.x.map((q,i)=>m.cx+(q-m.cx)*c-(b.y[i]-m.cy)*s+f[1]);y=b.x.map((q,i)=>m.cy+(q-m.cx)*s+(b.y[i]-m.cy)*c+f[2]);}
else if(m.path){const N=m.path.length,sh=((Math.round(m.rate*th)%N)+N)%N;x=[];y=[];
b.x.forEach((q,i)=>{const k=m.starts[Math.floor(i/m.n)],a=m.path[k],c=m.path[(k+sh)%N];x.push(q+c[0]-a[0]);y.push(b.y[i]+c[1]-a[1]);});}
else if(m.ax){const u=m.ax,o=m.c||[0,0,0],q=m.angles?m.angles[((Math.round(th*180/Math.PI)%360)+360)%360]:m.w*th,c=Math.cos(q),s=Math.sin(q);x=[];y=[];z=[];
for(let i=0;i<b.x.length;i++){const p=b.x[i]-o[0],q=b.y[i]-o[1],r=b.z[i]-o[2],d=(u[0]*p+u[1]*q+u[2]*r)*(1-c);
x.push(o[0]+p*c+(u[1]*r-u[2]*q)*s+u[0]*d);y.push(o[1]+q*c+(u[2]*p-u[0]*r)*s+u[1]*d);z.push(o[2]+r*c+(u[0]*q-u[1]*p)*s+u[2]*d);}}
else if(m.p){const d=((m.v*th)%m.p+m.p)%m.p;x=b.x.map(q=>q+d);}
else if(m.w!==undefined){const c=Math.cos((m.w-m.o)*th),s=Math.sin((m.w-m.o)*th),C=Math.cos(m.o*th),S=Math.sin(m.o*th);
const px=b.x.map((q,i)=>m.cx+(q-m.cx)*c-(b.y[i]-m.cy)*s),py=b.x.map((q,i)=>m.cy+(q-m.cx)*s+(b.y[i]-m.cy)*c);
x=px.map((q,i)=>q*C-py[i]*S);y=px.map((q,i)=>q*S+py[i]*C);}
ids.push(n);X.push(x);Y.push(y);Z.push(z.map(q=>q+gap*n));});
live.textContent='Input angle '+((Math.round(th*180/Math.PI)%360)+360)%360+' deg';
return ids.length?Plotly.restyle(p,{x:X,y:Y,z:Z},ids):null;}
function edges(g){const x=[],y=[],z=[];g.i.forEach((a,n)=>{for(const q of [a,g.j[n],g.k[n],a]){x.push(g.x[q]);y.push(g.y[q]);z.push(g.z[q]);}x.push(null);y.push(null);z.push(null);});
return{type:'scatter3d',mode:'lines',x,y,z,line:{color:g.color,width:1},hoverinfo:'skip'};}
function parts(v){const box=document.getElementById('parts');box.textContent='';if(!v.anim)return;
v.data.forEach((g,i)=>{const l=document.createElement('label'),c=document.createElement('input');c.type='checkbox';c.checked=true;
c.onchange=()=>Plotly.restyle(p,{visible:c.checked},[i]);l.append(c,' '+g.name);box.appendChild(l);});}
function show(n){if(wire)anim=true;pick.value=n;parts(D.views[n]);cur=n;wire=false;const v=D.views[n];p.textContent='';note.textContent=(pa&&v.pa)||v.note||'Drag to rotate, pinch or scroll to zoom.';
return Plotly.newPlot(p,v.data.map(g=>g.type==='mesh3d'?Object.assign({},g,{opacity:(g.opacity||1)*alpha}):g),
{title:{text:v.title},paper_bgcolor:'#0b1020',font:{color:'#e5e7eb'},showlegend:false,margin:{l:0,r:0,t:40,b:0},
scene:Object.assign({bgcolor:'#0b1020',camera:{eye:eye()}},v.scene)},{responsive:true,displaylogo:false}).then(()=>{if(document.body.style.color&&document.body.style.background.includes('255'))
Plotly.relayout(p,{paper_bgcolor:'#ffffff','scene.bgcolor':'#ffffff','font.color':'#111827'});return pose();});}
function add(label,f){const e=document.createElement('button');e.textContent=label;e.onclick=f;bar.appendChild(e);}
function slide(label,min,max,step,val,f){const l=document.createElement('label'),e=document.createElement('input');
e.type='range';e.min=min;e.max=max;e.step=step;e.value=val;e.oninput=()=>f(Number(e.value));l.append(label+' ',e);bar.appendChild(l);return e;}
const pick=document.createElement('select');
for(const [label,flag] of [['Animated assemblies',true],['Charts and analysis',false]]){const grp=document.createElement('optgroup');grp.label=label;
D.views.forEach((v,n)=>{if(!!v.anim===flag)grp.appendChild(new Option(v.title,n));});pick.appendChild(grp);}
const go=d=>show((cur+d+D.views.length)%D.views.length);
pick.onchange=()=>show(Number(pick.value));
add('Previous',()=>go(-1));bar.appendChild(pick);add('Next',()=>go(1));
bar.appendChild(document.createElement('br'));
add('360\u00b0 orbit',()=>orbit=!orbit);add('Gear spin',()=>spin=!spin);add('Pause / resume',()=>anim=!anim);
add('Top view',()=>{orbit=false;el=89;look();});add('Side view',()=>{orbit=false;el=2;look();});
add('Reset view',()=>{t=0.8;el=28;dist=2.6;look();});
add('Wireframe',()=>{const v=D.views[cur];if(!v.anim)return;if(wire){show(cur);return;}
anim=false;wire=true;const lines=p.data.filter(g=>g.type==='mesh3d').map(edges);Plotly.react(p,lines,p.layout);});
add('Full screen',()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen());
add('Export PNG',()=>Plotly.downloadImage(p,{format:'png',filename:'gear-3d',width:1600,height:1000}));
add('360\u00b0 PNG set (8)',async()=>{const was=orbit,t0=t;orbit=false;
for(let k=0;k<8;k++){t=t0+k*Math.PI/4;await look();await Plotly.downloadImage(p,{format:'png',filename:'gear-'+k*45+'deg',width:1200,height:900});}t=t0;orbit=was;look();});
add('Download STL',()=>{if(!D.views[cur].anim||wire)return;let s='solid gears\\n';
p.data.filter(g=>g.type==='mesh3d').forEach(g=>g.i.forEach((a,n)=>{s+='facet normal 0 0 0\\nouter loop\\n';
for(const q of [a,g.j[n],g.k[n]])s+='vertex '+g.x[q]+' '+g.y[q]+' '+g.z[q]+'\\n';s+='endloop\\nendfacet\\n';}));
const l=document.createElement('a');l.href=URL.createObjectURL(new Blob([s+'endsolid gears\\n']));l.download='assembly.stl';l.click();});
bar.appendChild(document.createElement('br'));
let speed=1;slide('Speed',0,3,0.1,1,q=>speed=q);
slide('Gear angle',0,360,1,0,q=>{spin=false;th=q*Math.PI/180;if(!wire)pose();});
slide('Camera angle',0,360,1,45,q=>{orbit=false;t=q*Math.PI/180;look();});
slide('Height',-89,89,1,28,q=>{el=q;look();});
slide('Zoom out',1.2,4,0.1,2.6,q=>{dist=q;look();});
slide('Explode',0,60,1,0,q=>{gap=q;if(!wire)pose();});
slide('Opacity',0.15,1,0.05,1,q=>{alpha=q;show(cur);});
p.addEventListener('pointerdown',()=>orbit=false);p.addEventListener('wheel',()=>orbit=false);
function tick(){if(busy||!anim)return;busy=true;const jobs=[];
if(spin&&D.views[cur].anim){th+=0.02*speed*dir;jobs.push(pose());}
if(orbit){t+=0.03;jobs.push(look());}
Promise.all(jobs).finally(()=>busy=false);}
bar.appendChild(document.createElement('br'));
let dir=1,axes=true,light=false;
add('Reverse direction',()=>dir=-dir);
const step=d=>{spin=false;th+=d*Math.PI/180;if(!wire)pose();};
add('Step -2 deg',()=>step(-2));add('Step +2 deg',()=>step(2));
add('Axes on/off',()=>{axes=!axes;const u={};for(const k of ['xaxis','yaxis','zaxis'])u['scene.'+k+'.visible']=axes;Plotly.relayout(p,u);});
add('Light / dark',()=>{light=!light;const bg=light?'#ffffff':'#0b1020',fg=light?'#111827':'#e5e7eb';
document.body.style.background=bg;document.body.style.color=fg;Plotly.relayout(p,{paper_bgcolor:bg,'scene.bgcolor':bg,'font.color':fg});});
document.addEventListener('keydown',e=>{if(e.target.tagName==='INPUT'||e.target.tagName==='BUTTON')return;
if(e.key===' '){anim=!anim;e.preventDefault();}
if(e.key==='ArrowLeft'){orbit=false;t-=0.1;look();}
if(e.key==='ArrowRight'){orbit=false;t+=0.1;look();}});
let tour=null;
add('Auto tour',()=>{if(tour){clearInterval(tour);tour=null;return;}orbit=true;
const list=D.views.map((v,i)=>i).filter(i=>D.views[i].anim);
tour=setInterval(()=>show(list[(list.indexOf(cur)+1)%list.length]),7000);});
add('Save camera',()=>{try{localStorage.setItem('gearcam',JSON.stringify([t,el,dist]));note.textContent='Camera saved.';}catch(e){note.textContent='Could not save the camera in this browser.';}});
add('Restore camera',()=>{try{const q=JSON.parse(localStorage.getItem('gearcam'));if(!q)return;[t,el,dist]=q;orbit=false;look();}catch(e){note.textContent='Could not read the saved camera.';}});
add('Motion data CSV',()=>{const rows=D.views[cur].data.filter(g=>g.meta&&g.meta.frames);
if(!rows.length){note.textContent='Motion data is available for Piston and crank and Geneva drive.';return;}
const head=['input_deg'];rows.forEach(g=>head.push(g.name+' turn_deg',g.name+' dx_mm',g.name+' dy_mm'));
const out=[head.join(',')];for(let d=0;d<360;d++){const r=[d];rows.forEach(g=>{const f=g.meta.frames[d];r.push((f[0]*180/Math.PI).toFixed(3),f[1].toFixed(3),f[2].toFixed(3));});out.push(r.join(','));}
const l=document.createElement('a');l.href=URL.createObjectURL(new Blob([out.join(String.fromCharCode(10))],{type:'text/csv'}));l.download='motion.csv';l.click();});
add('Motion graph',()=>{const lines=[],xs=[...Array(360).keys()],deg=a=>a*180/Math.PI;
D.views[cur].data.forEach(g=>{const m=g.meta;if(!m)return;
if(m.angles)lines.push({name:g.name+' angle (deg)',x:xs,y:m.angles.map(a=>(deg(a)+360)%360),mode:'markers'});
if(m.frames){if(m.frames.some(f=>f[1]))lines.push({name:g.name+' dx (mm)',x:xs,y:m.frames.map(f=>f[1]),mode:'lines'});
else if(m.frames.some(f=>f[2]))lines.push({name:g.name+' dy (mm)',x:xs,y:m.frames.map(f=>f[2]),mode:'lines'});
else lines.push({name:g.name+' turn (deg)',x:xs,y:m.frames.map(f=>deg(f[0])),mode:'markers'});}});
if(!lines.length){note.textContent='No motion graph for this view.';return;}
anim=false;wire=true;const fg=light?'#111827':'#e5e7eb',bg=light?'#ffffff':'#0b1020';
Plotly.newPlot(p,lines,{paper_bgcolor:bg,plot_bgcolor:bg,font:{color:fg},xaxis:{title:{text:'input angle (deg)'}},legend:{orientation:'h',y:-0.25},margin:{t:20}},{responsive:true,displaylogo:false});
note.textContent='Choose a diagram from the list to return to 3D.';});
add('All diagrams PNG',async()=>{const was=cur,o=orbit;orbit=false;
for(let i=0;i<D.views.length;i++){await show(i);await Plotly.downloadImage(p,{format:'png',filename:'diagram-'+(i+1),width:1200,height:900});}orbit=o;show(was);});
add('ਪੰਜਾਬੀ / English',()=>{pa=!pa;const names={'360\\u00b0 orbit':'360° ਘੁਮਾਓ','Gear spin':'ਮਸ਼ੀਨ ਚਲਾਓ','Pause / resume':'ਰੋਕੋ / ਚਲਾਓ','Top view':'ਉੱਪਰੋਂ ਦੇਖੋ','Side view':'ਪਾਸੇ ਤੋਂ ਦੇਖੋ','Reset view':'ਪਹਿਲਾ ਦ੍ਰਿਸ਼','Previous':'ਪਿਛਲਾ','Next':'ਅਗਲਾ','Full screen':'ਪੂਰੀ ਸਕ੍ਰੀਨ','Reverse direction':'ਦਿਸ਼ਾ ਉਲਟਾਓ','Auto tour':'ਆਪਣੇ-ਆਪ ਦਿਖਾਓ','Motion graph':'ਹਰਕਤ ਦਾ ਗ੍ਰਾਫ਼'};
for(const e of bar.children){if(!e.onclick)continue;e.en=e.en||e.textContent;e.textContent=(pa&&names[e.en])||e.en;}
const v=D.views[cur];note.textContent=(pa&&v.pa)||v.note||'';});
const find=document.createElement('input');find.type='search';find.placeholder='Search diagrams';
find.oninput=()=>{const q=String(find.value||'').toLowerCase();if(!q)return;const n=D.views.findIndex(v=>v.title.toLowerCase().includes(q));if(n>=0&&n!==cur)show(n);};
bar.appendChild(find);
if(window.Plotly){show(0);setInterval(tick,80);}else p.textContent='Could not load Plotly. Check internet.';
</script></body></html>"""
