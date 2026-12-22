# Spur Gear Design Toolkit

Sizes a 20° full-depth spur gear pair: geometry, forces, Lewis bending stress, Hertz contact stress, safety factors, contact ratio and design warnings. Includes a Streamlit app, 3D views and ports to several languages.

## 360° rotating 3D diagrams

| Gear pair | Bending stress |
|---|---|
| ![3D gear pair](gears_360.gif) | ![Bending stress surface](stress_360.gif) |

| Bending safety factor | Contact stress |
|---|---|
| ![Safety factor surface](safety_360.gif) | ![Contact stress surface](contact_360.gif) |

![Maximum power surface](power_360.gif)

## Gear meshing

![2D meshing](mesh_2d.gif)

## Graphs and charts

![Power limit vs speed](chart_power_speed.png)

![Sensitivity chart](chart_sensitivity.png)

![Material comparison](chart_materials.png)

Charts show the default case: 5 kW, 1440 rpm, 20/40 teeth, module 3, face 30 mm.

## Design flow

```mermaid
flowchart LR
    A[Inputs] --> B[gear.py]
    B --> C[Stress and safety checks]
    C --> D[Streamlit app]
    C --> E[Reports, CSV, DXF, STL]
    C --> F[3D views]
```

## Interactive 3D studio

Download `gear_3d_studio.html` and open it in a browser (needs internet).

## Features
- Bending and pitting (Hertz) checks with service factor and mesh efficiency
- Material library (cast iron, bronze, C45, 42CrMo4, 20MnCr5)
- Full geometry: tip, root and base diameters, depth, circular pitch
- Forces and torques: tangential, radial, normal, pinion and gear torque, output rpm, power loss
- Design warnings (low safety factor, pitting, low contact ratio, face width, speed, ratio)
- Module optimiser: smallest standard module that passes
- Streamlit app: material picker, live meshing view, sweeps, optimiser table, JSON/CSV/DXF export
- DXF export of the tooth outline for CAD
- Shaft diameters and bearing reactions, minimum backlash, indicative bending and pitting life
- EHL lubrication film and lambda ratio (`--lube 68,0.8`)
- Batch design from a CSV of cases, one result row each (`--batch_csv in.csv out.csv`)
- Helical gears (helix angle, axial thrust, axial overlap, virtual-tooth Lewis)
- PDF design report (`--report out.pdf` or the app Export tab)
- 3D STL export of pinion and gear (helical twist, optional bore) for printing or CAD
- Monte Carlo reliability (failure probability) and steady-state oil temperature estimate
- Miner-rule life for a load spectrum (duty cycle) and a tooth-count finder with hunting-tooth preference
- CSV module x face sweep, and save/load of inputs as JSON (`--save_config`, `--config`)
- Root-circle arc and tooth-foot fillet in the outline, DXF and STL (`fillet=0` for the plain outline)
- Material recommender: which library materials pass at your module and face width (`--which_material`)
- Profile shift (`--x1`, `--x2`) applied to the working pitch: centre distance and Hertz contact stress. Bending uses the standard Lewis Y (not yet shift-corrected)
- Comparison table CSV download in the app's Export tab
- Compare tab in the app (same table as --compare)
- Design comparison table over modules and face ratios, passing designs first (`--compare`)
- Two-stage gearbox splitter and minimum profile shift for low tooth counts
- Gear mass and polar moment of inertia of the blank (`--mass`, bore from `--bore`)
- Base tangent (span) measurement over k teeth for quality checks (`--span_test`)
- Specific sliding along the path of contact, peak values per gear (`--sliding`)
- Mesh friction loss and efficiency from the contact path (`--friction 0.05`)
- Tip interference check for the pair (`--interference`)
- ISO 1328 pitch, profile and helix tolerances for grades 1 to 12 (`--iso_grade 6`)
- App tab 'Sliding & tolerances' with a specific-sliding plot
- Chordal tooth thickness and addendum for caliper checks, tip thickness and pointed-tooth warning, with profile shift (`--chordal`)
- Multi-stage gear train analysis: ratio, rpm, torque and direction per stage (`--train 20/40,18/54`)
- Rack and pinion: rack speed, thrust, travel per revolution, time for a stroke (`--rack 500`)
- Internal (ring) gear geometry, contact ratio and interference warnings (`--internal`, z2 = ring teeth)
- Planetary stage: ratio, speeds, torques, assembly and planet clearance checks (`--planetary 3`, z1 = sun, z2 = ring)
- 62-series bearing selection by L10 life and DIN 6885 key sizing for both shafts (`--hardware 20000`). Radial load only
- Straight bevel pair: cone angles, pinion forces, mean-cone Lewis bending check (`--bevel`)
- Worm drive: lead angle, efficiency, heat, output torque, self-locking check (`--worm 1 --q 10 --mu 0.05`)
- Auto design: lightest passing tooth, module and face combination for a ratio (`--auto 3`)
- Workshop data sheet for both gears: diameters, chordal and span settings, ISO 1328 tolerances (`--datasheet sheet.md`)

## Run
    pip install -r requirements.txt
    python gear.py --power_kw 7.5 --rpm 960
    python gear.py --material "Steel 20MnCr5 case-hardened" --optimise --json
    python gear.py --dxf pinion.dxf
    python gear.py --span 120          # shafts, bearings, backlash, life
    python gear.py --two_stage 16      # two-stage gearbox
    python gear.py --helix_deg 15 --report report.pdf
    python gear.py --stl out --bore 16   # out_pinion.stl, out_gear.stl
    python gear.py --duty "0.6:5:1440,0.4:8:1200"   # Miner-rule life
    python gear.py --find_ratio 3.14                 # tooth counts for a ratio
    python gear.py --sweep_csv grid.csv --save_config my.json
    python gear.py --config my.json --module 4
    python gear.py --which_material
    python gear.py --risk                # reliability and oil temperature
    python gear.py --lube 68,0.8         # oil film and lambda ratio
    python gear.py --batch_csv cases.csv results.csv
    python gear.py --mass --span_test --bore 16   # inertia and span measurement
    python gear.py --sliding --friction 0.05 --interference --iso_grade 6
    python gear.py --chordal --x1 0.4
    python gear.py --train 20/40,18/54
    python gear.py --rack 500 --z1 20 --module 2 --rpm 60 --power_kw 2
    python gear.py --internal --z1 20 --z2 60
    python gear.py --planetary 3 --z1 24 --z2 72
    python gear.py --hardware 20000 --span 120
    python gear.py --bevel --face 20
    python gear.py --worm 1 --z2 40 --module 4
    python gear.py --auto 3
    python gear.py --datasheet sheet.md --iso_grade 7
    streamlit run app.py
    python visuals.py          # all GIFs  (python visuals.py mesh for the quick one)
    python -m unittest -v
    python make_charts.py      # README charts and 3D page

## Project files
- [Worked example](worked_example.md)
- [Punjabi guide](GUIDE_PA.md)
- [Other language ports](PORTS.md) (Rust: `cargo test`)
- [Changelog](CHANGELOG.md)

## Theory
`σ = Ka · Kv · Wt / (b · m · Y)`, `Kv = (3 + V) / 3`, `Y = π(0.154 − 0.912/z)`

`σH = sqrt( Ka·Kv·Wt · (1/ρ1 + 1/ρ2) / (π · b · cos φ · 2(1−ν²)/E) )`, `ρ = d·sin φ / 2`

## Limits
Profile shift affects centre distance and Hertz contact only; Lewis bending and the contact ratio use the standard geometry.
Helical rating is simplified (virtual teeth, no load-sharing credit); the outline is the transverse profile with an approximate (Bezier) foot fillet, not a generated trochoid.
Preliminary sizing only. Allowable stresses in the material library are indicative. It does not implement full AGMA/ISO rating, fatigue life or lubrication. The gear outline is for illustration, not manufacture.

## License
See [LICENSE](LICENSE).
