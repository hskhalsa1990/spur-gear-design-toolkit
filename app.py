import json

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

import gear

st.set_page_config(page_title="Spur Gear Design Toolkit", layout="wide")
st.title("Spur Gear Design Toolkit")
s = st.sidebar
mat = s.selectbox("Material", ["Custom"] + list(gear.MATERIALS), index=3)
bend, cont, young = gear.MATERIALS.get(mat, (150, 550, 206))
custom = mat == "Custom"
P = s.number_input("Power (kW)", 0.1, value=5.0)
N = s.number_input("Pinion rpm", 1.0, value=1440.0)
z1 = int(s.number_input("Pinion teeth", 17, value=20))
z2 = int(s.number_input("Gear teeth", 17, value=40))
m = s.selectbox("Module (mm)", gear.STD_MODULES, index=gear.STD_MODULES.index(3))
b = s.number_input("Face width (mm)", 1.0, value=30.0)
allow = s.number_input("Allowable bending (MPa)", 1.0, value=float(bend), disabled=not custom)
allow_c = s.number_input("Allowable contact (MPa)", 1.0, value=float(cont), disabled=not custom)
ka = s.slider("Service factor Ka", 1.0, 2.5, 1.0, 0.05)
eff = s.slider("Mesh efficiency", 0.90, 0.995, 0.98, 0.005)
hx = s.slider("Helix angle (deg, 0 = spur)", 0, 30, 0)
sx1 = s.slider("Profile shift x1 (pinion)", -0.5, 1.0, 0.0, 0.05)
sx2 = s.slider("Profile shift x2 (gear)", -0.5, 1.0, 0.0, 0.05)
kw = dict(service_factor=ka, allow_contact_mpa=allow_c, young_gpa=young, efficiency=eff, helix_deg=float(hx), x1=sx1, x2=sx2)
mt = m / np.cos(np.radians(hx))
r = gear.design(P, N, z1, z2, m, b, allow, **kw)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Bending SF", f"{r['safety_factor']:.2f}")
c2.metric("Pitting SF", f"{r['contact_safety_factor']:.2f}")
c3.metric("Contact ratio", f"{r['contact_ratio']:.2f}")
c4.metric("Output", f"{r['gear_rpm']:.0f} rpm / {r['gear_torque_Nm']:.1f} N.m")
for w in gear.warnings(r):
    st.warning(w)
with st.expander("ਪੰਜਾਬੀ ਵਰਤੋਂ ਗਾਈਡ"):
    from pathlib import Path
    st.markdown(Path(__file__).with_name("GUIDE_PA.md").read_text(encoding="utf-8"))

g_design, g_check, g_drive, g_parts, g_out = st.tabs(['Design', 'Analysis', 'Drive types', 'Shaft & parts', 'Output'])
t_3d, t_v42, t_res, t_mesh, t_plot, t_opt, t_auto, t_cmp, t_shift = g_design.tabs(['3D studio', 'Dashboard', 'Results', 'Mesh', 'Sweeps', 'Optimiser', 'Auto design', 'Compare', 'Profile shift'])
t_risk, t_duty, t_lube, t_slide, t_advanced, t_v37, t_v38, t_v41, t_ml = g_check.tabs(['Risk & heat', 'Duty & ratios', 'Lubrication', 'Sliding & tolerances', 'Advanced engineering', 'Scuffing / Noise / Cost', 'Wear / Oil / Vib / Kv', 'ISO / Crown / BOM / Life', 'ML / Vision'])
t_two, t_plan, t_bev, t_worm = g_drive.tabs(['Two-stage', 'Planetary', 'Bevel', 'Worm'])
t_shaft, t_hw, t_v39, t_v40 = g_parts.tabs(['Shafts & life', 'Bearings & keys', 'Shaft / Key / Thermal / η', 'Relief / Case / Stack / Units'])
t_mass, t_batch, t_exp, t_sheet = g_out.tabs(['Mass & span', 'Batch', 'Export', 'Data sheet'])
with t_3d:
    import streamlit.components.v1 as components
    import view3d
    html3d = view3d.page(dict(power_kw=P, rpm=N, z1=z1, z2=z2, module=m, face=b, allow_mpa=allow, **kw))
    components.html(html3d, height=1050, scrolling=True)
    st.download_button("Download 3D page (.html)", html3d, "gear_3d.html", "text/html")

with t_ml:
    try:
        import ml_ui
        ml_ui.render(dict(power_kw=P, rpm=N, z1=z1, z2=z2, module=m, face=b))
    except ImportError as e:
        st.info(f"Install requirements.txt to use this tab ({e}).")

with t_v42:
    import design_insights as di
    now = dict(power_kw=P, rpm=N, z1=z1, z2=z2, module=m, face=b, allow_mpa=allow, **kw)
    t1, t2 = st.columns(2)
    sf_min = t1.number_input("Target bending SF", 1.0, value=1.5, key="d_sf")
    csf_min = t2.number_input("Target pitting SF", 1.0, value=1.2, key="d_csf")
    st.markdown("#### Service factor helper")
    driver = st.selectbox("Driver (motor / engine) load", di.LOADS, key="d_drv")
    driven = st.selectbox("Driven machine load", di.LOADS, key="d_dvn")
    advised = di.application_factor(driver, driven)
    st.write(f"Suggested Ka = {advised:.2f} (sidebar Ka = {ka:.2f})")
    if st.checkbox("Use suggested Ka in this Dashboard", key="d_ka"):
        now["service_factor"] = advised
    score, rows = di.health_check(now, sf_min, csf_min)
    cap = di.power_capacity(now, sf_min, csf_min)
    t1.metric("Health score", f"{score} / 100")
    t2.metric("Max power", f"{cap['max_power_kw']:.2f} kW", f"limit: {cap['governed_by']}", delta_color="off")
    st.table(di.to_punjabi(rows) if st.checkbox("ਪੰਜਾਬੀ ਵਿੱਚ ਵੇਖੋ", key="d_pa") else rows)
    st.markdown("#### Power limit vs pinion speed")
    curve = di.speed_curve(now, sf_min, csf_min)
    fig2, ax2 = plt.subplots(figsize=(6, 3))
    for k in ("bending_limit_kw", "pitting_limit_kw"):
        ax2.plot([x["rpm"] for x in curve], [x[k] for x in curve], label=k.split("_")[0])
    ax2.plot(N, P, "o", label="your design")
    ax2.set_xlabel("pinion rpm")
    ax2.set_ylabel("kW")
    ax2.legend()
    fig2.tight_layout()
    st.pyplot(fig2)
    plt.close(fig2)
    st.markdown("#### Project file")
    st.download_button("Save project (.json)", di.save_project(now), "gear_project.json")
    up = st.file_uploader("Load a saved project as design A", type="json", key="d_up")
    if up is not None and st.button("Use as design A", key="d_use"):
        try:
            st.session_state["design_a"] = di.load_project(up.getvalue().decode("utf-8"))
        except ValueError as e:
            st.error(str(e))
    st.markdown("#### Passing module / face options (smallest first)")
    fixes = di.fix_options(now, sf_min, csf_min)
    if fixes:
        st.table(di.with_mass(now, fixes))
    else:
        st.info("No standard module passes. Try a stronger material or more teeth.")
    st.markdown("#### Teeth for a wanted output speed")
    target = st.number_input("Output rpm", 0.1, value=float(N) * z1 / z2, key="d_rpm")
    pairs = di.ratio_options(now, target, sf_min, csf_min)
    if pairs:
        st.table(pairs)
    else:
        st.info("No tooth pair from 17 to 100 is within 2% of that speed. Use two stages.")
    st.markdown("#### Fit an existing centre distance")
    centre = st.number_input("Centre distance (mm)", 1.0, value=float(r["centre_distance_mm"]), key="d_cd")
    fits = di.fit_centre(now, centre, target, sf_min, csf_min)
    if fits:
        st.table(fits)
    else:
        st.info("No unshifted pair with a standard module passes at this centre distance.")
    st.markdown("#### Face width needed by material")
    st.table(di.material_options(now, sf_min, csf_min))
    st.download_button("ਪੰਜਾਬੀ ਰਿਪੋਰਟ (.md)", di.report_punjabi(now, sf_min, csf_min), "gear_health_pa.md", key="d_rep_pa")
    st.download_button("Health report (.md)", di.report_markdown(now, sf_min, csf_min), "gear_health.md")
    import export_pack
    st.download_button("Project pack (.zip)", export_pack.build(now, sf_min, csf_min),
                       "gear_project_pack.zip", "application/zip", key="d_pack")
    st.markdown("#### Download tables (CSV)")
    for title, table in (("Passing sizes", di.with_mass(now, fixes)), ("Tooth pairs", pairs),
                         ("Centre fit", fits), ("Materials", di.material_options(now, sf_min, csf_min))):
        if table:
            name = title.lower().replace(" ", "_")
            st.download_button(title, di.to_csv(table), f"{name}.csv", "text/csv", key=f"d_csv_{name}")
    st.markdown("#### Sensitivity (inputs changed by 10%)")
    out = st.selectbox("Result", ["safety_factor", "contact_safety_factor"], key="d_out")
    sens = di.sensitivity(now, output=out)
    fig, ax = plt.subplots(figsize=(6, 3))
    names = [x["input"] for x in sens]
    ax.barh(names, [x["low_%"] for x in sens], label="-10%")
    ax.barh(names, [x["high_%"] for x in sens], label="+10%")
    ax.invert_yaxis()
    ax.set_xlabel("change in result (%)")
    ax.legend()
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.markdown("#### Compare two designs")
    if st.button("Save current as design A", key="d_save"):
        st.session_state["design_a"] = now
    if "design_a" in st.session_state:
        st.table(di.compare(st.session_state["design_a"], now))
        st.caption("B is the current sidebar design.")

with t_res:
    st.table({k: f"{v:.2f}" for k, v in r.items()})
with t_mesh:
    ang = st.slider("Pinion angle (deg)", 0, 360, 0)
    p1, p2 = gear.mesh_profiles(z1, z2, mt, np.radians(ang))
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.fill(*zip(*p1), color="steelblue", alpha=0.85)
    ax.fill(*zip(*p2), color="orange", alpha=0.85)
    ax.set_aspect("equal"); ax.axis("off")
    st.pyplot(fig)
with t_plot:
    ms = np.array(gear.STD_MODULES[:10])
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.5))
    for lab, bb in [("face 8m", 8), ("face 10m", 10), ("face 12m", 12)]:
        rs = [gear.design(P, N, z1, z2, q, bb * q, allow, **kw) for q in ms]
        ax[0].plot(ms, [x["safety_factor"] for x in rs], label=lab)
        ax[1].plot(ms, [x["contact_safety_factor"] for x in rs], label=lab)
    for a_, t in zip(ax, ["Bending safety factor", "Pitting safety factor"]):
        a_.axhline(1.5 if "Bending" in t else 1.0, color="red", ls="--")
        a_.set_xlabel("module (mm)"); a_.set_title(t); a_.legend()
    st.pyplot(fig)
with t_opt:
    sf = st.slider("Target bending SF", 1.0, 3.0, 1.5, 0.1)
    fr = st.slider("Face width / module", 6, 16, 10)
    rows = []
    for q in gear.STD_MODULES:
        x = gear.design(P, N, z1, z2, q, fr * q, allow, **kw)
        ok = x["safety_factor"] >= sf and x["contact_safety_factor"] >= 1.0
        rows.append({"module": q, "face": fr * q, "centre dist": x["centre_distance_mm"],
                     "bending SF": round(x["safety_factor"], 2),
                     "pitting SF": round(x["contact_safety_factor"], 2), "OK": "yes" if ok else ""})
    st.dataframe(rows, use_container_width=True)
    good = gear.materials_that_pass(P, N, z1, z2, m, b, sf, service_factor=ka, helix_deg=float(hx), efficiency=eff)
    st.write("Library materials that pass at the current module and face: "
             + (", ".join(f"{n} (SF {a_:.2f}/{c_:.2f})" for n, a_, c_ in good) or "none"))
    pick = gear.suggest(P, N, z1, z2, fr, allow, sf, **kw)
    st.success(f"Smallest OK: module {pick[0]} mm, face {pick[1]:g} mm" if pick else "No standard module is enough.")
with t_shaft:
    span = st.slider("Bearing span (mm)", 40, 400, 120, 10)
    tau = st.slider("Allowable shaft shear (MPa)", 20, 100, 40, 5)
    sb = gear.shaft_and_bearings(r, span, tau)
    bl, pl = gear.life_hours(r, N, allow, allow_c)
    a1, a2, a3 = st.columns(3)
    a1.metric("Pinion shaft dia", f"{sb['pinion_shaft_dia_mm']:.1f} mm")
    a2.metric("Gear shaft dia", f"{sb['gear_shaft_dia_mm']:.1f} mm")
    a3.metric("Bearing reaction", f"{sb['bearing_reaction_N']:.0f} N")
    st.metric("Axial thrust", f"{sb['axial_thrust_N']:.0f} N")
    st.metric("Min backlash", f"{gear.backlash(r):.3f} mm")
    st.write(f"Indicative life: bending {bl:.3g} h, pitting {pl:.3g} h (capped at 1e9 h).")
    st.caption("Indicative only: S-N slope assumed, gear at mid-span, no fatigue or keyway factors.")
with t_two:
    tr = st.slider("Total ratio", 2.0, 40.0, 16.0, 0.5)
    zp = st.slider("Pinion teeth (both stages)", 17, 30, 20)
    st2 = gear.two_stage(P, N, tr, zp, m, b, allow, **kw)
    st.table([{"stage": i, "teeth": f"{x['teeth'][0]}/{x['teeth'][1]}", "ratio": round(x["ratio"], 3),
               "centre (mm)": round(x["centre_distance_mm"], 1), "bending SF": round(x["safety_factor"], 2),
               "pitting SF": round(x["contact_safety_factor"], 2)} for i, x in enumerate(st2, 1)])
    st.write(f"Achieved total ratio {st2[0]['total_ratio']:.2f}; output {N / st2[0]['total_ratio']:.0f} rpm.")
    st.caption("Stage 2 carries more torque at lower speed; raise module or face width if its safety factors are low.")
with t_risk:
    cvl = st.slider("Load scatter (CV)", 0.05, 0.40, 0.15, 0.05)
    cvs = st.slider("Strength scatter (CV)", 0.05, 0.25, 0.10, 0.05)
    rel = gear.reliability(r, allow, allow_c, cv_load=cvl, cv_strength=cvs)
    q1, q2, q3 = st.columns(3)
    q1.metric("Reliability", f"{100 * rel['reliability']:.2f} %")
    q2.metric("P(bending fail)", f"{rel['pf_bending']:.4f}")
    q3.metric("P(pitting fail)", f"{rel['pf_pitting']:.4f}")
    area = st.slider("Housing area (m2)", 0.1, 3.0, 0.5, 0.1)
    amb = st.slider("Ambient (C)", -10, 50, 30)
    th = gear.thermal(r, area, 15.0, amb)
    st.metric("Steady temperature", f"{th['steady_temp_C']:.1f} C", f"+{th['temp_rise_C']:.1f} C")
    st.caption("Monte Carlo (20000 samples, seeded): lognormal load, normal strength. Natural convection h = 15 W/m2K.")
with t_duty:
    st.subheader("Load spectrum (Miner's rule)")
    rows = st.data_editor([{"time share": 0.6, "power kW": P, "pinion rpm": N},
                           {"time share": 0.4, "power kW": P * 1.6, "pinion rpm": N * 0.85}],
                          num_rows="dynamic", key="duty")
    spec = [(x["time share"], x["power kW"], x["pinion rpm"]) for x in rows
            if x.get("time share") and x.get("power kW") and x.get("pinion rpm")]
    try:
        dl = gear.duty_cycle_life(spec, z1, z2, m, b, allow, **kw)
        u1, u2 = st.columns(2)
        u1.metric("Bending life", f"{dl['bending_h']:.3g} h")
        u2.metric("Pitting life", f"{dl['pitting_h']:.3g} h")
        st.dataframe(dl["segments"], use_container_width=True)
    except ValueError as e:
        st.info(f"Enter at least one valid row ({e}).")
    st.subheader("Tooth-count finder")
    target = st.number_input("Target ratio", 1.01, 20.0, float(r["ratio"]), 0.01)
    tol = st.slider("Tolerance (%)", 0.1, 5.0, 1.0, 0.1) / 100
    zmax = st.slider("Max teeth", 30, 150, 100)
    found = gear.find_teeth(target, 17, zmax, tol)
    st.dataframe([{"z1": a_, "z2": b_, "ratio": round(c_, 4), "error %": round(d_, 3), "hunting tooth": e_}
                  for a_, b_, c_, d_, e_ in found], use_container_width=True)
with t_shift:
    st.subheader("Profile shift (geometry only)")
    x1, x2 = sx1, sx2
    st.caption("Shifts are set in the sidebar and also drive the main results.")
    g1, g2 = gear.shifted_geometry(z1, m, x1), gear.shifted_geometry(z2, m, x2)
    st.table([{"gear": nm, "tip (mm)": round(g["tip_dia_mm"], 2), "root (mm)": round(g["root_dia_mm"], 2),
               "base (mm)": round(g["base_dia_mm"], 2), "undercut": "yes" if g["undercut"] else "no"}
              for nm, g in (("pinion", g1), ("gear", g2))])
    ac = gear.shifted_centre_distance(z1, z2, m, x1, x2)
    st.metric("Centre distance", f"{ac:.2f} mm", f"{ac - gear.shifted_centre_distance(z1, z2, m):+.2f} mm vs standard")
    st.caption("Shift changes tip, root and centre distance. Bending and pitting are not re-rated here; see the Results tab for the standard-shift checks.")
with t_mass:
    mbore = st.number_input("Pinion bore for mass (mm, 0 = solid)", 0.0, value=0.0, step=1.0, key="mass_bore")
    m1 = gear.gear_mass_inertia(z1, m, b, mbore, hx)
    m2 = gear.gear_mass_inertia(z2, m, b, mbore * z2 / z1, hx)
    k1, k2 = gear.teeth_for_span(z1, m, hx), gear.teeth_for_span(z2, m, hx)
    e1, e2, e3, e4 = st.columns(4)
    e1.metric("Pinion mass", f"{m1['mass_kg']:.3f} kg")
    e2.metric("Gear mass", f"{m2['mass_kg']:.3f} kg")
    e3.metric("Pinion inertia", f"{m1['inertia_kg_m2']:.2e} kg.m2")
    e4.metric("Gear inertia", f"{m2['inertia_kg_m2']:.2e} kg.m2")
    st.table([{"gear": "pinion", "span over teeth": k1, "span (mm)": round(gear.span_measurement(z1, m, k1, hx), 3)},
              {"gear": "gear", "span over teeth": k2, "span (mm)": round(gear.span_measurement(z2, m, k2, hx), 3)}])
    st.caption("Mass uses a solid blank minus the bore entered above. Inertia is an equal-area disk approximation.")
with t_lube:
    st.subheader("Lubrication film (EHL, pitch point)")
    vis = st.number_input("Oil viscosity at operating temperature (cP)", 1.0, 2000.0, 68.0, 1.0)
    ra = st.slider("Tooth surface roughness Ra (um)", 0.1, 3.0, 0.8, 0.1)
    lb = gear.lubrication(r, b, vis, ra, young_gpa=young, helix_deg=float(hx))
    l1, l2, l3 = st.columns(3)
    l1.metric("Min film", f"{lb['film_um']:.3f} um")
    l2.metric("Lambda ratio", f"{lb['lambda_ratio']:.2f}")
    l3.metric("Regime", lb["regime"])
    st.caption("Dowson-Higginson line-contact estimate. Lambda >= 3 full film, 1 to 3 mixed, below 1 boundary. Indicative only.")
with t_batch:
    st.subheader("Batch design from CSV")
    st.caption("Columns: power_kw, rpm, z1, z2, module, face (required); case, allow_mpa, allow_contact_mpa, service_factor, helix_deg, efficiency (optional).")
    up = st.file_uploader("Cases (CSV)", type=["csv"], key="batch_up")
    if up is not None:
        import csv, io
        res = gear.batch_design(list(csv.DictReader(io.StringIO(up.getvalue().decode("utf-8")))))
        st.dataframe(res, use_container_width=True)
        st.write(f"Passed {sum(x['pass'] == 'yes' for x in res)} of {len(res)} cases.")
        st.download_button("Batch results (CSV)", gear.batch_csv_text(res), "batch_results.csv")
with t_cmp:
    st.subheader("Design comparison")
    rows_c = gear.compare_modules(P, N, z1, z2, allow_mpa=allow, **{k: kw[k] for k in ("service_factor", "allow_contact_mpa", "helix_deg", "young_gpa", "x1", "x2") if k in kw})
    st.dataframe(rows_c, use_container_width=True)
    st.caption("Passing designs (bending SF 1.5 or more, pitting SF 1.0 or more) come first, lightest pinion first. Mass is without bore.")
with t_slide:
    st.subheader("Sliding, friction loss and interference")
    ss = gear.specific_sliding(z1, z2, m, float(hx))
    fig, ax = plt.subplots(figsize=(8, 3.5))
    xs = [p[0] for p in ss["points"]]
    ax.plot(xs, [p[1] for p in ss["points"]], label="pinion")
    ax.plot(xs, [p[2] for p in ss["points"]], label="gear")
    ax.axhline(0, color="grey", lw=0.8)
    ax.set_ylim(-6, 6)
    ax.set_xlabel("position along path of contact (mm)"); ax.set_ylabel("specific sliding"); ax.legend()
    st.pyplot(fig)
    mu = st.slider("Tooth friction coefficient", 0.02, 0.12, 0.05, 0.005)
    fe = gear.friction_efficiency(z1, z2, m, mu, float(hx))
    ic = gear.interference_check(z1, z2, m, float(hx))
    f1, f2, f3 = st.columns(3)
    f1.metric("Mesh loss", f"{100 * fe['loss_fraction']:.2f} %")
    f2.metric("Peak sliding (pinion / gear)", f"{ss['max_pinion']:.2f} / {ss['max_gear']:.2f}")
    f3.metric("Tip interference", "none" if ic["pinion_ok"] and ic["gear_ok"] else "YES")
    st.subheader("ISO 1328 tolerances (um)")
    q = st.slider("Accuracy grade", 1, 12, 7)
    st.table([{"gear": tag, **{k: round(v, 1) for k, v in gear.iso1328_tolerances(m * zz / np.cos(np.radians(hx)), m, b, q).items()}}
              for tag, zz in (("pinion", z1), ("gear", z2))])
    st.subheader("Tooth thickness (caliper check) and tip")
    tt_rows = []
    for tag, zz, xx in (("pinion", z1, sx1), ("gear", z2, sx2)):
        tt = gear.tooth_thickness(zz, m, xx, float(hx))
        tt_rows.append({"gear": tag, "chordal thickness (mm)": round(tt["chordal_thickness_mm"], 3),
                        "chordal addendum (mm)": round(tt["chordal_addendum_mm"], 3),
                        "tip thickness / m": round(tt["tip_thickness_ratio"], 2), "pointed": "YES" if tt["pointed"] else "no"})
    st.table(tt_rows)
    st.subheader("Gear train")
    spec = st.text_input("Stages (driver/driven, comma separated)", "20/40,18/54")
    try:
        tr = gear.gear_train(P, N, [tuple(int(v) for v in s.split("/")) for s in spec.split(",")], eff)
        st.table([{**row, "ratio": round(row["ratio"], 3), "rpm_out": round(row["rpm_out"], 1), "power_out_kW": round(row["power_out_kW"], 3),
                   "torque_out_Nm": round(row["torque_out_Nm"], 1)} for row in tr["stages"]])
        st.metric("Overall", f"{tr['total_ratio']:.2f}:1, {tr['output_rpm']:.1f} rpm, {tr['output_torque_Nm']:.1f} N.m")
    except ValueError as err:
        st.error(str(err))
    st.subheader("Rack and pinion")
    stroke = st.number_input("Rack stroke (mm)", 1.0, value=500.0, step=10.0)
    rk = gear.rack_pinion(P, N, z1, m, stroke, eff)
    k1, k2, k3 = st.columns(3)
    k1.metric("Rack speed", f"{rk['rack_speed_m_s']:.3f} m/s")
    k2.metric("Thrust", f"{rk['thrust_N']:.0f} N")
    k3.metric("Time for stroke", f"{rk['time_for_stroke_s']:.2f} s")
    st.subheader("Internal (ring) gear")
    zr = int(st.number_input("Ring gear teeth", 18, value=max(z2, z1 + 10)))
    if zr > z1:
        ig = gear.internal_gear(z1, zr, m, float(hx))
        i1, i2, i3 = st.columns(3)
        i1.metric("Centre distance", f"{ig['centre_distance_mm']:.1f} mm")
        i2.metric("Contact ratio", f"{ig['contact_ratio']:.2f}")
        i3.metric("Ratio", f"{ig['ratio']:.2f}")
        for w in ig["warnings"]:
            st.warning(w)
    else:
        st.error("Ring gear needs more teeth than the pinion.")
    st.caption("Specific sliding and friction loss are for standard (unshifted) gears. Friction loss is the Niemann/Winter estimate. Tolerances use the ISO 1328-1 formulas.")
with t_exp:
    grid = gear.sweep(P, N, z1, z2, gear.STD_MODULES[:10], [b * k / 3 for k in (2, 3, 4)], allow, **kw)
    st.download_button("Module x face sweep (CSV)", gear.sweep_csv(grid), "sweep.csv")
    cfg = dict(power_kw=P, rpm=N, z1=z1, z2=z2, module=m, face=b, allow_mpa=allow, service_factor=ka,
               allow_contact_mpa=allow_c, helix_deg=hx)
    st.download_button("Save inputs (JSON, for --config)", json.dumps(cfg, indent=2), "gear_config.json")
    st.download_button("Results (JSON)", json.dumps({**r, "warnings": gear.warnings(r)}, indent=2), "gear.json")
    st.download_button("Comparison table (CSV)", gear.batch_csv_text(gear.compare_modules(P, N, z1, z2, allow_mpa=allow, **{k: kw[k] for k in ("service_factor", "allow_contact_mpa", "helix_deg", "young_gpa", "x1", "x2") if k in kw})), "compare.csv")
    st.download_button("Results (CSV)", "key,value\n" + "\n".join(f"{k},{v:.4f}" for k, v in r.items()), "gear.csv")
    import os, tempfile, report
    pa = dict(power_kw=P, rpm=N, z1=z1, z2=z2, module=m, face=b, allow_mpa=allow, allow_contact_mpa=allow_c,
              service_factor=ka, helix_deg=hx)
    pdf_path = os.path.join(tempfile.mkdtemp(), "gear_report.pdf")
    report.build(pdf_path, pa, r, None if custom else mat)
    st.download_button("Design report (PDF)", open(pdf_path, "rb").read(), "gear_report.pdf")
    bore = st.number_input("Pinion bore for 3D model (mm, 0 = solid)", 0.0, value=0.0, step=1.0)
    if bore < r["root_dia_pinion_mm"] * 0.9:
        for tag, zz, bb in (("pinion", z1, bore), ("gear", z2, bore * z2 / z1)):
            st.download_button(f"{tag.title()} 3D model (STL)", gear.to_stl(zz, m, b, hx, bb), f"{tag}.stl")
    else:
        st.error("Bore is too large for the pinion root circle.")
    st.download_button("Pinion outline (DXF)", gear.to_dxf(gear.profile(z1, mt)), "pinion.dxf")
    st.download_button("Gear outline (DXF)", gear.to_dxf(gear.profile(z2, mt)), "gear.dxf")

with t_plan:
    import drivetrain
    zs = int(st.number_input("Sun teeth", 12, value=24))
    zr = int(st.number_input("Ring teeth (fixed)", 30, value=72))
    np_ = int(st.number_input("Planets", 2, 8, value=3))
    try:
        pl = drivetrain.planetary(zs, zr, np_, P, N)
        for w in pl.pop("warnings"):
            st.warning(w)
        st.table({k: f"{v:.2f}" for k, v in pl.items()})
    except ValueError as e:
        st.error(str(e))
with t_hw:
    import drivetrain
    span = st.number_input("Bearing span (mm)", 20.0, value=100.0)
    hours = st.number_input("Target L10 life (hours)", 100.0, value=20000.0)
    for tag, h in drivetrain.shaft_hardware(r, N, span, hours).items():
        st.subheader(tag.title())
        st.write(h)
    st.caption("Radial load only. Check helical thrust and final ratings in the maker's catalogue.")

with t_bev:
    import bevel_worm
    try:
        res = bevel_worm.bevel(P, N, z1, z2, m, b, allow)
        for w in res.pop("warnings"):
            st.warning(w)
        st.table({k: f"{v:.2f}" for k, v in res.items()})
    except ValueError as e:
        st.error(str(e))
with t_worm:
    import bevel_worm
    starts = int(st.number_input("Worm starts", 1, 6, value=1))
    q = st.number_input("Diameter factor q", 6.0, 20.0, value=10.0)
    mu = st.number_input("Friction coefficient", 0.0, 0.2, value=0.05, format="%.3f")
    try:
        res = bevel_worm.worm(P, N, starts, z2, m, q, mu)
        for w in res.pop("warnings"):
            st.warning(w)
        st.table({k: str(v) if isinstance(v, bool) else f"{v:.2f}" for k, v in res.items()})
    except ValueError as e:
        st.error(str(e))

with t_auto:
    import autodesign
    target = st.number_input("Target ratio", 1.0, 8.0, value=2.0)
    rows = autodesign.lightest(P, N, target, allow, service_factor=ka, allow_contact_mpa=allow_c,
                               young_gpa=young, helix_deg=float(hx))
    if rows:
        st.table(rows)
    else:
        st.warning("No passing design: try a stronger material or less power")

with t_sheet:
    import datasheet
    grade = int(st.number_input("ISO 1328 grade", 1, 12, value=7))
    sheet = datasheet.build(z1, z2, m, b, float(hx), sx1, sx2, grade)
    st.markdown(sheet)
    st.download_button("Download data sheet", sheet, "gear_datasheet.md")

with t_advanced:
    import advanced_engineering as ae
    st.subheader("Duty-cycle equivalent torque")
    st.caption("Fractions must add to 100%. Torque multipliers are relative to nominal load.")
    f1 = st.number_input("Light-load time fraction", 0.0, 1.0, 0.60, 0.05)
    k1 = st.number_input("Light-load torque multiplier", 0.0, 3.0, 0.50, 0.1)
    f2 = st.number_input("Rated-load time fraction", 0.0, 1.0, 0.30, 0.05)
    k2 = st.number_input("Rated-load torque multiplier", 0.0, 3.0, 1.00, 0.1)
    f3 = st.number_input("Peak-load time fraction", 0.0, 1.0, 0.10, 0.05)
    k3 = st.number_input("Peak-load torque multiplier", 0.0, 5.0, 1.80, 0.1)
    try:
        duty = ae.load_spectrum(P, N, [(f1,k1),(f2,k2),(f3,k3)], ka)
        st.json(duty)
    except ValueError as e:
        st.error(str(e))
    st.divider()
    st.subheader("Thermal loss / temperature screening")
    area = st.number_input("Effective cooling area (m²)", 0.1, value=1.0)
    u = st.number_input("Overall heat-transfer coefficient (W/m²K)", 1.0, value=25.0)
    ambient = st.number_input("Ambient temperature (°C)", value=25.0)
    st.json(ae.thermal_screen(P, eff, area, u, ambient))
    st.divider()
    st.subheader("Backlash tolerance stack")
    nominal = st.number_input("Nominal backlash (mm)", 0.0, value=float(gear.backlash(r)))
    tg = st.number_input("Gear contribution tolerance (mm)", 0.0, value=0.03)
    tp = st.number_input("Pinion contribution tolerance (mm)", 0.0, value=0.03)
    tc = st.number_input("Centre distance tolerance (mm)", 0.0, value=0.02)
    st.json(ae.tolerance_stack(nominal, tg, tp, tc))
    st.metric("Gear mesh frequency", f"{ae.mesh_frequency_hz(z1, N):.2f} Hz")
    st.caption("These are simplified screening calculations; verify with applicable standards, detailed analysis and manufacturer data.")

with t_v37:
    st.subheader("v37 — Scuffing, noise, rim & cost screening")
    st.caption("New screening modules. All results are first-pass estimates only.")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("#### Scuffing (Blok flash temperature)")
        bulk = st.number_input("Bulk / oil temperature (°C)", value=70.0, key="sc_bulk")
        mu = st.number_input("Friction coefficient μ", 0.01, 0.15, 0.06, 0.01, key="sc_mu")
        scuff_lim = st.number_input("Oil scuffing limit (°C)", 100.0, 300.0, 180.0, key="sc_lim")
        try:
            import scuffing_analysis as sc
            sc_res = sc.scuffing_from_design(
                r["velocity_m_s"], r["normal_load_N"], b,
                r["pitch_dia_pinion_mm"], r["pitch_dia_gear_mm"],
                young_gpa=young, bulk_temp_c=bulk, friction_coeff=mu,
                oil_scuffing_limit_c=scuff_lim,
            )
            st.metric("Contact temp", f"{sc_res['contact_temp_c']:.1f} °C")
            st.metric("Flash rise", f"{sc_res['flash_rise_K']:.1f} K")
            st.metric("Status", sc_res["status"])
            st.json({k: (round(v, 3) if isinstance(v, float) else v)
                     for k, v in sc_res.items() if k not in ("disclaimer", "screening_note")})
        except Exception as e:
            st.error(str(e))

    with col_b:
        st.markdown("#### Noise estimation")
        grade = int(st.number_input("ISO quality grade", 1, 12, 7, key="n_grade"))
        noise_lim = st.number_input("Sound-power limit dB(A)", 70.0, 120.0, 95.0, key="n_lim")
        try:
            import noise_estimation as ne
            n_res = ne.noise_from_design(
                P, N, z1, r["velocity_m_s"], quality_grade=grade,
                helix_deg=float(hx), limit_dba=noise_lim,
            )
            st.metric("Mesh frequency", f"{n_res['mesh_frequency_Hz']:.1f} Hz")
            st.metric("Sound power", f"{n_res['sound_power_dBA']:.1f} dB(A)")
            st.metric("SPL @ 1 m", f"{n_res['spl_1m_dBA']:.1f} dB(A)")
            st.metric("Status", n_res["status"])
            st.write("Harmonics (Hz):", [round(h, 1) for h in n_res["harmonics_Hz"]])
        except Exception as e:
            st.error(str(e))

    st.divider()
    col_c, col_d = st.columns(2)
    with col_c:
        st.markdown("#### Rim thickness check")
        p_bore = st.number_input("Pinion bore (mm)", 0.0, value=0.0, key="rim_pb")
        g_bore = st.number_input("Gear bore (mm)", 0.0, value=0.0, key="rim_gb")
        rim_f = st.number_input("Rim factor (× module)", 1.5, 4.0, 2.5, 0.1, key="rim_f")
        try:
            import rim_check as rc
            rim_res = rc.blank_design_check(
                r["root_dia_pinion_mm"], r["root_dia_gear_mm"],
                p_bore, g_bore, m, factor=rim_f,
            )
            st.metric("Pair status", rim_res["pair_status"])
            st.json({
                "pinion_available_mm": round(rim_res["pinion"]["available_rim_mm"], 2),
                "pinion_required_mm": round(rim_res["pinion"]["required_rim_mm"], 2),
                "gear_available_mm": round(rim_res["gear"]["available_rim_mm"], 2),
                "gear_required_mm": round(rim_res["gear"]["required_rim_mm"], 2),
            })
        except Exception as e:
            st.error(str(e))

    with col_d:
        st.markdown("#### Cost estimator (budgetary)")
        qty = int(st.number_input("Quantity (pairs)", 1, value=10, key="cost_q"))
        proc = st.selectbox("Process", ["hobbed", "shaped", "ground", "honed", "milled"], key="cost_p")
        ht = st.checkbox("Heat treatment", value=True, key="cost_ht")
        try:
            import cost_estimator as ce
            mat_key = mat if mat in ce.MATERIAL_USD_PER_KG else "steel_generic"
            cost_res = ce.estimate_pair_cost(
                r["tip_dia_pinion_mm"], r["tip_dia_gear_mm"], b, z1, z2,
                material=mat_key, process=proc, quantity=qty, heat_treat=ht,
                grind_finish=(proc == "ground"),
            )
            st.metric("Unit cost", f"${cost_res['unit_cost_usd']:.0f}")
            st.metric("Total ({qty} pairs)", f"${cost_res['total_cost_usd']:.0f}")
            st.json({k: v for k, v in cost_res.items() if k != "disclaimer"})
        except Exception as e:
            st.error(str(e))

    st.caption("v37 modules are screening aids. Confirm critical designs with standards (ISO 6336, ISO 14635, ISO 8579), FEA and supplier data.")

with t_v38:
    st.subheader("v38 — Wear, oil grade, vibration, power density & Kv")
    st.caption("Additional screening modules. Verify critical results with standards and tests.")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Wear (Archard screening)")
        hv = st.number_input("Surface hardness (HV)", 100.0, 800.0, 300.0, key="w_hv")
        k_wear = st.number_input("Wear coefficient k", 1e-8, 1e-4, 5e-7, format="%.1e", key="w_k")
        hours = st.number_input("Service hours", 100.0, value=1000.0, key="w_h")
        try:
            import wear_analysis as wa
            wr = wa.wear_from_design(
                r["normal_load_N"], r["velocity_m_s"], b,
                hardness_hv=hv, wear_coeff_k=k_wear, hours=hours,
            )
            st.metric("Wear depth", f"{wr['wear_depth_um']:.2f} µm")
            st.metric("Status", wr["status"])
            st.json({k: (round(v, 4) if isinstance(v, float) else v)
                     for k, v in wr.items() if k not in ("disclaimer",)})
        except Exception as e:
            st.error(str(e))

    with c2:
        st.markdown("#### Oil grade recommendation")
        oil_t = st.number_input("Oil / ambient temperature (°C)", value=60.0, key="oil_t")
        try:
            import oil_selection as osel
            o = osel.recommend_iso_vg(
                r["velocity_m_s"], r["tangential_load_N"], b, oil_t,
            )
            st.metric("Recommended ISO VG", o["recommended_iso_vg"])
            st.metric("Load intensity", o["load_intensity"])
            st.write("Alternatives:", o["alternatives"])
            st.json({k: v for k, v in o.items() if k != "note"})
        except Exception as e:
            st.error(str(e))

    st.divider()
    c3, c4 = st.columns(2)
    with c3:
        st.markdown("#### Vibration severity (ISO 10816-style)")
        mclass = st.selectbox("Machine class", ["I", "II", "III", "IV"], index=1, key="v_cls")
        qg = int(st.number_input("Quality grade", 1, 12, 7, key="v_qg"))
        use_meas = st.checkbox("Use measured RMS", value=False, key="v_meas")
        meas = st.number_input("Measured RMS (mm/s)", 0.0, value=2.0, key="v_rms") if use_meas else None
        try:
            import vibration_severity as vs
            vr = vs.vibration_from_design(
                r["velocity_m_s"], quality_grade=qg, machine_class=mclass,
                measured_rms_mm_s=meas,
            )
            st.metric("RMS", f"{vr['rms_mm_s']:.2f} mm/s")
            st.metric("Zone", vr["zone"])
            st.write(vr["meaning"])
            st.json({k: v for k, v in vr.items() if k not in ("disclaimer", "meaning")})
        except Exception as e:
            st.error(str(e))

    with c4:
        st.markdown("#### Dynamic factor Kv + power density")
        qg2 = int(st.number_input("Kv quality grade", 1, 12, 7, key="kv_qg"))
        try:
            import dynamic_factor as df
            import power_density as pd
            kv_r = df.agma_dynamic_factor_kv(r["velocity_m_s"], qg2)
            bs = df.bending_stress_with_kv(r["bending_stress_MPa"], kv_r["Kv"])
            st.metric("Kv", f"{kv_r['Kv']:.3f}")
            st.metric("Dynamic bending", f"{bs['dynamic_bending_MPa']:.1f} MPa (+{bs['increase_pct']}%)")
            dens = pd.power_density_metrics(
                P, r["tip_dia_pinion_mm"], r["tip_dia_gear_mm"], b,
                centre_distance_mm=r["centre_distance_mm"],
            )
            st.metric("Power / mass", f"{dens['power_per_mass_kW_per_kg']:.2f} kW/kg")
            st.metric("Pair mass", f"{dens['pair_mass_kg']:.3f} kg")
            st.json({"Kv": kv_r, "density": {k: v for k, v in dens.items() if k != "disclaimer"}})
        except Exception as e:
            st.error(str(e))

    st.caption("v38 modules are screening aids only — not a substitute for AGMA/ISO rating, FEA or measured condition data.")

with t_v39:
    st.subheader("v39 — Shaft critical speed, keyway, thermal expansion, efficiency & ranking")
    st.caption("Screening helpers for shafts, keys, hot backlash and loss split.")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Shaft first critical speed")
        d_sh = st.number_input("Shaft diameter (mm)", 5.0, value=max(20.0, r["root_dia_pinion_mm"] * 0.4), key="nc_d")
        span = st.number_input("Bearing span (mm)", 20.0, value=200.0, key="nc_span")
        try:
            import shaft_critical_speed as scs
            import power_density as pdx
            gmass = pdx.pair_mass_kg(r["tip_dia_pinion_mm"], r["tip_dia_gear_mm"], b) * 0.35
            nc = scs.simply_supported_critical_rpm(d_sh, span, gmass)
            marg = scs.critical_speed_margin(N, nc["critical_rpm"])
            st.metric("Critical speed", f"{nc['critical_rpm']:.0f} rpm")
            st.metric("N / Nc", f"{marg['ratio']:.2f}")
            st.metric("Status", marg["status"])
            st.json({**{k: round(v, 3) if isinstance(v, float) else v for k, v in nc.items() if k != "disclaimer"},
                     "margin": {k: (round(v, 3) if isinstance(v, float) else v) for k, v in marg.items() if k != "note"}})
        except Exception as e:
            st.error(str(e))

    with c2:
        st.markdown("#### Keyway sizing")
        try:
            import keyway_design as kd
            key_r = kd.key_from_shaft(r["pinion_torque_Nm"], d_sh)
            st.metric("Suggested key", key_r["key_mm"])
            st.metric("SF shear / crush", f"{key_r['sf_shear']:.2f} / {key_r['sf_crush']:.2f}")
            st.metric("Status", key_r["status"])
            st.json({k: (round(v, 3) if isinstance(v, float) else v)
                     for k, v in key_r.items() if k not in ("disclaimer",)})
        except Exception as e:
            st.error(str(e))

    st.divider()
    c3, c4 = st.columns(2)
    with c3:
        st.markdown("#### Thermal expansion / hot backlash")
        dt_g = st.number_input("Gear temp rise (K)", value=40.0, key="th_g")
        dt_h = st.number_input("Housing temp rise (K)", value=25.0, key="th_h")
        hous = st.selectbox("Housing material", ["housing_cast_iron", "housing_steel", "housing_aluminum"], key="th_hm")
        try:
            import thermal_expansion as te
            bl0 = float(gear.backlash(r))
            th = te.thermal_mesh_assessment(
                r["centre_distance_mm"], bl0, dt_g, dt_h,
                housing_material=hous,
            )
            st.metric("Net centre shift", f"{th['net_centre_shift_mm']*1000:.1f} µm")
            st.metric("Operating backlash", f"{th['operating_backlash_mm']:.3f} mm")
            st.metric("Status", th["status"])
            st.json({k: round(v, 5) if isinstance(v, float) else v
                     for k, v in th.items() if k not in ("disclaimer", "note")})
        except Exception as e:
            st.error(str(e))

    with c4:
        st.markdown("#### Efficiency breakdown + design score")
        try:
            import efficiency_breakdown as eb
            import design_ranker as dr
            import power_density as pdx
            import noise_estimation as ne
            br = eb.efficiency_breakdown(
                P, N, eff, r["radial_load_N"], r["velocity_m_s"], b,
            )
            st.metric("Overall η", f"{br['overall_efficiency']*100:.2f} %")
            st.metric("Total loss", f"{br['total_loss_kw']*1000:.1f} W")
            dens = pdx.power_density_metrics(
                P, r["tip_dia_pinion_mm"], r["tip_dia_gear_mm"], b,
                centre_distance_mm=r["centre_distance_mm"],
            )
            noise = ne.approximate_sound_power_dba(P, r["velocity_m_s"], helix_deg=float(hx))
            sc = dr.score_candidate(
                r["safety_factor"], r["contact_safety_factor"], dens["pair_mass_kg"],
                noise["sound_power_dBA"], dens["power_per_mass_kW_per_kg"],
            )
            st.metric("Design score", f"{sc['score']:.1f} / 100")
            st.json({"efficiency": {k: v for k, v in br.items() if k != "disclaimer"},
                     "score_parts": sc["parts"]})
        except Exception as e:
            st.error(str(e))

    st.caption("v39 modules are screening estimates. Confirm shafts, keys and hot geometry with detailed analysis and standards.")

with t_v40:
    st.subheader("v40 — Tip relief, case hardening, tolerance stack, units & Hertz")
    st.caption("Microgeometry, heat-treat, assembly tolerances and contact details.")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Tip relief recommendation")
        try:
            import tip_relief as tr
            rel = tr.tip_relief_recommendation(
                m, r["tangential_load_N"], b, r["contact_ratio"],
                young_gpa=young, helix_deg=float(hx),
            )
            st.metric("Tip relief Ca", f"{rel['tip_relief_Ca_um']:.1f} µm")
            st.metric("Start of relief", f"{rel['start_of_relief_path_fraction']:.2f} × path")
            st.json({k: v for k, v in rel.items() if k not in ("disclaimer", "guidance", "note", "helix_note")})
        except Exception as e:
            st.error(str(e))

    with c2:
        st.markdown("#### Case hardening plan")
        proc = st.selectbox("Process", ["carburize", "carbonitride", "nitride", "induction", "through_hard"], key="ch_p")
        duty = st.selectbox("Duty", ["light", "normal", "heavy"], index=1, key="ch_d")
        try:
            import case_hardening as ch
            plan = ch.case_hardening_plan(m, proc, duty, r["contact_stress_MPa"])
            st.metric("Case depth ECD", f"{plan['effective_case_depth_mm']:.2f} ± {plan['tolerance_mm']:.2f} mm")
            st.write("Surface HRC:", plan["surface_HRC"], " / HV:", plan["surface_HV"])
            if plan.get("stress_note"):
                st.warning(plan["stress_note"])
            st.json({k: v for k, v in plan.items() if k not in ("disclaimer", "stress_note")})
        except Exception as e:
            st.error(str(e))

    st.divider()
    c3, c4 = st.columns(2)
    with c3:
        st.markdown("#### Backlash tolerance stack-up")
        tt1 = st.number_input("Tooth thickness tol pinion (mm)", 0.0, value=0.02, key="st_tt1")
        tt2 = st.number_input("Tooth thickness tol gear (mm)", 0.0, value=0.02, key="st_tt2")
        cdt = st.number_input("Centre distance tol (mm)", 0.0, value=0.03, key="st_cd")
        method = st.selectbox("Method", ["rss", "worst_case"], key="st_m")
        try:
            import tolerance_stackup as ts
            stck = ts.backlash_stackup(tt1, tt2, cdt, method=method)
            st.metric("Backlash stack", f"{stck['stack_mm']*1000:.1f} µm ({stck['method']})")
            st.json({k: v for k, v in stck.items() if k != "disclaimer"})
        except Exception as e:
            st.error(str(e))

    with c4:
        st.markdown("#### Hertz contact + unit conversion")
        try:
            import contact_hertz as hz
            import unit_converter as uc
            h = hz.hertz_from_design(
                r["normal_load_N"], b,
                r["pitch_dia_pinion_mm"], r["pitch_dia_gear_mm"],
                young_gpa=young,
            )
            st.metric("Hertz half-width", f"{h['half_width_mm']:.3f} mm")
            st.metric("Peak pressure p₀", f"{h['peak_pressure_MPa']:.0f} MPa")
            st.write(
                f"Module {m} mm → DP {uc.module_to_dp(m):.2f}  |  "
                f"Centre {r['centre_distance_mm']:.2f} mm = {uc.mm_to_in(r['centre_distance_mm']):.3f} in  |  "
                f"Power {P} kW = {uc.kw_to_hp(P):.2f} hp"
            )
            st.json({k: (round(v, 4) if isinstance(v, float) else v)
                     for k, v in h.items() if k != "disclaimer"})
        except Exception as e:
            st.error(str(e))

    st.caption("v40 modules are screening aids — confirm microgeometry, heat treat and GD&T with detailed analysis.")

with t_v41:
    st.subheader("v41 — ISO 6336 factors, lead crowning, BOM, root SCF & service life")
    st.caption("Geometry factors, microgeometry, parts list and life indicators.")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### ISO 6336-style factors (screening)")
        try:
            import iso6336_factors as iso
            fac = iso.iso6336_screening_factors(
                z1, z2, m, b, r["contact_ratio"], helix_deg=float(hx),
                young_gpa=young, x1=sx1, x2=sx2,
            )
            st.json({k: v for k, v in fac.items() if k != "disclaimer"})
        except Exception as e:
            st.error(str(e))

        st.markdown("#### Lead crowning")
        mis = st.number_input("Misalignment (mrad)", 0.0, value=0.5, key="cr_mis")
        try:
            import lead_crowning as lc
            cr = lc.crowning_recommendation(b, m, r["tangential_load_N"], float(hx), mis)
            st.metric("Crown drop", f"{cr['crown_drop_um']:.1f} µm")
            st.write(cr["reason"])
            st.json({k: v for k, v in cr.items() if k not in ("disclaimer", "note", "reason")})
        except Exception as e:
            st.error(str(e))

    with c2:
        st.markdown("#### Root stress + SCF")
        try:
            import root_stress_scf as rs
            root = rs.root_stress_with_scf(r["bending_stress_MPa"], m, z1, sx1)
            st.metric("Kt", f"{root['Kt']:.2f}")
            st.metric("Local root stress", f"{root['local_root_stress_MPa']:.1f} MPa")
            st.json({k: v for k, v in root.items() if k != "disclaimer"})
        except Exception as e:
            st.error(str(e))

        st.markdown("#### Service life summary")
        rel = st.slider("Target reliability", 0.90, 0.999, 0.99, 0.001, key="life_rel")
        dlife = st.number_input("Design life (h)", 1000.0, value=20000.0, key="life_d")
        try:
            import service_life as sl
            life = sl.service_life_summary(
                r["safety_factor"], r["contact_safety_factor"], N, z1, rel, dlife,
            )
            st.metric("Limiting life", f"{life['limiting_life_hours']:.0f} h")
            st.metric("Reliability-adjusted", f"{life['reliability_adjusted_hours']:.0f} h")
            st.metric("Meets design life", "Yes" if life["meets_design_life"] else "No")
            st.json({k: v for k, v in life.items() if k != "disclaimer"})
        except Exception as e:
            st.error(str(e))

    st.divider()
    st.markdown("#### Bill of materials")
    q = int(st.number_input("Quantity (pairs)", 1, value=1, key="bom_q"))
    hous = st.checkbox("Include housing kit", value=True, key="bom_h")
    try:
        import bom_generator as bg
        bom = bg.gear_pair_bom(
            z1, z2, m, b, material=mat if mat != "Custom" else "steel",
            helix_deg=float(hx), include_housing=hous, quantity_pairs=q,
        )
        st.markdown(bg.bom_to_markdown(bom))
        st.download_button("BOM CSV", bg.bom_to_csv(bom), "gear_bom.csv")
    except Exception as e:
        st.error(str(e))

    st.caption("v41 modules are screening aids — not full ISO 6336 rating, LTCA or certified B10 life.")
