"""Workshop data sheet (Markdown) for a gear pair drawing."""
import gear


def build(z1=20, z2=40, module=3.0, face=30.0, helix_deg=0.0, x1=0.0, x2=0.0, grade=7):
    cols = []
    for z, x in ((z1, x1), (z2, x2)):
        d = module / gear.math.cos(gear.math.radians(helix_deg)) * z
        t = gear.tooth_thickness(z, module, x, helix_deg)
        k = gear.teeth_for_span(z, module, helix_deg)
        span = gear.span_measurement(z, module, k, helix_deg) + 2 * x * module * gear.math.sin(gear.PHI)
        tol = gear.iso1328_tolerances(d, module, face, grade)
        cols.append([str(z), f"{x:.3f}", f"{d:.3f}", f"{d + 2 * module * (1 + x):.3f}",
                     f"{d - 2 * module * (1.25 - x):.3f}", f"{t['chordal_thickness_mm']:.3f}",
                     f"{t['chordal_addendum_mm']:.3f}", str(k), f"{span:.3f}",
                     f"{tol['fpt_um']:.1f}", f"{tol['Fp_um']:.1f}", f"{tol['Falpha_um']:.1f}", f"{tol['Fbeta_um']:.1f}"])
    names = ["Teeth", "Profile shift x", "Pitch dia (mm)", "Tip dia (mm)", "Root dia (mm)",
             "Chordal thickness (mm)", "Chordal addendum (mm)", "Teeth spanned k", "Span W_k (mm)",
             "Pitch tol. fpt (um)", "Total pitch tol. Fp (um)", "Profile tol. (um)", "Helix tol. (um)"]
    rows = "\n".join(f"| {n} | {a} | {b} |" for n, a, b in zip(names, *cols))
    return (f"# Gear data sheet\n\nNormal module {module:g} mm, pressure angle 20 deg, helix {helix_deg:g} deg, "
            f"face width {face:g} mm, accuracy grade {grade} (ISO 1328).\n\n"
            f"| Item | Pinion | Gear |\n|---|---|---|\n{rows}\n\n"
            "Theoretical values with zero backlash allowance: apply thinning tolerances before manufacture.\n")
