"""PDF design report (matplotlib only, no extra dependencies)."""
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages

import gear


def build(path, a, r, material=None):
    """Write a 2-page PDF for inputs `a` (CLI/design args) and result `r`."""
    kw = {k: a[k] for k in ("service_factor", "allow_contact_mpa", "helix_deg", "young_gpa") if k in a}
    with PdfPages(path) as pdf:
        fig = plt.figure(figsize=(8.27, 11.69))
        fig.text(0.08, 0.95, "Spur / Helical Gear Pair: Design Report", fontsize=16, weight="bold")
        inputs = [("Power (kW)", a["power_kw"]), ("Pinion rpm", a["rpm"]), ("Teeth z1 / z2", f"{a['z1']} / {a['z2']}"),
                  ("Normal module (mm)", a["module"]), ("Face width (mm)", a["face"]),
                  ("Helix angle (deg)", a.get("helix_deg", 0)), ("Material", material or "custom"),
                  ("Allowable bending / contact (MPa)", f"{a['allow_mpa']:g} / {a['allow_contact_mpa']:g}"),
                  ("Service factor", a.get("service_factor", 1))]
        y = 0.91
        fig.text(0.08, y, "Inputs", fontsize=12, weight="bold")
        for k, v in inputs:
            y -= 0.022
            fig.text(0.1, y, k, fontsize=9); fig.text(0.55, y, str(v), fontsize=9)
        y -= 0.035
        fig.text(0.08, y, "Results", fontsize=12, weight="bold")
        for k, v in r.items():
            y -= 0.0185
            fig.text(0.1, y, k, fontsize=8); fig.text(0.55, y, f"{v:.2f}", fontsize=8)
        y -= 0.035
        fig.text(0.08, y, "Warnings", fontsize=12, weight="bold")
        ws = gear.warnings(r) or ["None"]
        for w in ws:
            y -= 0.02
            fig.text(0.1, y, "- " + w[:105], fontsize=8, color="darkred" if w != "None" else "darkgreen")
        fig.text(0.08, 0.03, "Preliminary sizing only; not a substitute for AGMA/ISO rating.", fontsize=7, style="italic")
        pdf.savefig(fig); plt.close(fig)

        fig, ax = plt.subplots(2, 2, figsize=(8.27, 11.69))
        mt = a["module"] / math.cos(math.radians(a.get("helix_deg", 0)))
        p1, p2 = gear.mesh_profiles(a["z1"], a["z2"], mt)
        m = ax[0, 0]
        m.fill(*zip(*p1), color="steelblue"); m.fill(*zip(*p2), color="orange")
        m.set_aspect("equal"); m.axis("off"); m.set_title("Transverse mesh")
        ms = np.array(gear.STD_MODULES[:10])
        rs = [gear.design(a["power_kw"], a["rpm"], a["z1"], a["z2"], q, a["face"] / a["module"] * q,
                          a["allow_mpa"], **kw) for q in ms]
        for axx, key, title, lim in [(ax[0, 1], "safety_factor", "Bending SF vs module", 1.5),
                                     (ax[1, 0], "contact_safety_factor", "Pitting SF vs module", 1.0)]:
            axx.plot(ms, [x[key] for x in rs], marker="o"); axx.axhline(lim, color="red", ls="--")
            axx.set_title(title); axx.set_xlabel("module (mm), same face/module ratio")
        sb = gear.shaft_and_bearings(r, 120)
        bl, pl = gear.life_hours(r, a["rpm"], a["allow_mpa"], a["allow_contact_mpa"])
        ax[1, 1].axis("off")
        ax[1, 1].text(0, 1, "Shafts (span 120 mm), backlash, life\n\n"
                      f"Pinion shaft  {sb['pinion_shaft_dia_mm']:.1f} mm\nGear shaft  {sb['gear_shaft_dia_mm']:.1f} mm\n"
                      f"Bearing reaction  {sb['bearing_reaction_N']:.0f} N\nAxial thrust  {sb['axial_thrust_N']:.0f} N\n"
                      f"Min backlash  {gear.backlash(r):.3f} mm\nLife bending  {bl:.3g} h\nLife pitting  {pl:.3g} h",
                      va="top", fontsize=10)
        fig.tight_layout(); pdf.savefig(fig); plt.close(fig)
