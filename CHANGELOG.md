# Changelog

## v64 — Enhanced interactive 3D rotation studio
- Added manual 0–360° rotation-angle control for the gear pair.
- Added pause/resume animation and independent spin/orbit toggles.
- Added top, side, isometric and reset camera presets.
- Added PNG (high-resolution) and SVG export for the current Plotly view.
- Existing 3D mesh, safety-factor surfaces, material bars, force view, power map and design-space charts remain available.
- The interactive page loads Plotly.js from a CDN, so an internet connection is required to render it.
- Engineering visualizations are screening tools; validate final designs against applicable standards and detailed analysis.


## v63
- Punjabi user guide (`GUIDE_PA.md`), also shown inside the app

## v62
- Identify an unknown spur gear (module or diametral pitch) from tooth count and outside diameter

## v61
- ML / Vision tab under Analysis: model estimate, vibration CSV analysis, tooth count from a photo

## v60
- `ml/`: pandas dataset and features, SQLite queries, gradient-boosting surrogate, PyTorch net (CUDA if present), vibration time series, OpenCV tooth counter
- Trained on synthetic data from this tool, so it cannot be more accurate than the formulas

## v58
- Rust port of the core spur / helical calculation in `rust/`: `cd rust && cargo test`, then `cargo run -- 5 1440 20 40 3 30`

## v57
- One-click project pack: English and Punjabi reports, project JSON, CSV tables, 3D page

## v56
- CSV download of Dashboard tables

## v55
- 3D design-space chart: passing (green) and failing (red) module / face options by mass

## v54
- App smoke test: `python -m unittest test_app_smoke -v` (Windows: double-click `check_app.bat`)

## v53
- 3D power map: allowable power over pinion speed and face width, with the current design marked

## v52
- 3D force diagram: tangential, radial and axial load on the pinion tooth (axial sense depends on hand)

## v51
- 3D studio draws helical teeth and has a rotation speed slider

## v50
- 3D studio tab (dark theme): rotating gear pair, 3D safety-factor surfaces and material chart, 360° orbit, HTML download. Needs internet for plotly.js

## v49
- Punjabi health report download

## v48
- Service factor (Ka) helper from driver and driven-machine load type; confirm against the applicable standard

## v47
- Find gear pairs that fit an existing centre distance, using the output rpm above

## v46
- Tabs grouped into Design, Analysis, Drive types, Shaft & parts and Output

## v45 additions
- Tooth pairs for a wanted output speed, with health score
- Steel mass shown for each passing module / face option

## v44 additions
- Power limit vs speed chart
- Project save (JSON) and load as design A for comparison
- Punjabi view of the health check

## v43 additions — fix suggestions
- Passing module / face-width options, smallest first
- Face width needed for each library material
- Downloadable Markdown health report

## v42 additions — design dashboard
- Pass / warn / fail health check with score and suggested fixes
- Maximum transmissible power and the governing limit
- ±10% input sensitivity chart
- Save design A and compare it with the current design
- Code: `design_insights.py`, tests: `test_design_insights.py`
- Screening only

## v41 additions — ISO 6336 factors, crowning, BOM, root SCF & service life
- Simplified ISO 6336-inspired ZH, ZE, Zε, Zβ and YF factors (`iso6336_factors.py`)
- Lead / face crowning magnitude from misalignment and unit load (`lead_crowning.py`)
- Bill of materials generator with CSV and Markdown export (`bom_generator.py`)
- Tooth-root fillet stress concentration Kt and local stress (`root_stress_scf.py`)
- Service-life summary with reliability adjustment and Miner remaining life (`service_life.py`)
- New Streamlit tab **ISO / Crown / BOM / Life**
- Unit tests for all five modules
- Screening only — not certified ISO 6336, LTCA or tested B10 life

## v40 additions — tip relief, case hardening, stack-up, units & Hertz detail
- Empirical tip-relief magnitude and start-of-relief path fraction (`tip_relief.py`)
- Case-hardening depth and surface/core hardness by process (`case_hardening.py`)
- Worst-case and RSS backlash / centre-distance tolerance stack-up (`tolerance_stackup.py`)
- Metric ↔ imperial helpers (module/DP, mm/in, kW/hp, MPa/psi) (`unit_converter.py`)
- Explicit Hertz line-contact half-width and peak pressure (`contact_hertz.py`)
- New Streamlit tab **Relief / Case / Stack / Units**
- Unit tests for all five modules
- Screening only — not LTCA, heat-treat specs or formal GD&T

## v39 additions — shaft critical speed, keyway, thermal expansion, efficiency & ranking
- Approximate first whirling / critical speed for simply-supported gear shaft (`shaft_critical_speed.py`)
- Metric rectangular key suggestion + shear/crush stress check (`keyway_design.py`)
- Differential thermal expansion → centre-distance shift and hot backlash (`thermal_expansion.py`)
- Loss split: mesh / bearings / seals / churning → overall efficiency (`efficiency_breakdown.py`)
- Multi-criteria design score and ranking (`design_ranker.py`)
- New Streamlit tab **Shaft / Key / Thermal / η**
- Unit tests for all five modules
- Screening only — not rotordynamics FEA, DIN key certification or ISO/TR 14179

## v38 additions — wear, oil, vibration, power density & Kv
- Archard wear volume / depth screening with specific sliding (`wear_analysis.py`)
- ISO VG oil-grade recommendation from pitch speed and unit load (`oil_selection.py`)
- ISO 10816-style vibration severity zones A–D with predicted or measured RMS (`vibration_severity.py`)
- Power-density metrics (kW/kg, kW/cm³) and candidate ranking (`power_density.py`)
- AGMA-inspired dynamic factor Kv and dynamic bending stress (`dynamic_factor.py`)
- New Streamlit tab **Wear / Oil / Vib / Kv**
- Full unit tests for all five modules
- Screening models only — not AGMA 2001 / ISO 6336 / ISO 10816 certification

## v37 additions — scuffing, noise, rim & cost screening
- Blok flash-temperature scuffing risk proxy with contact-temperature status (`scuffing_analysis.py`)
- Gear-mesh noise ranking: mesh frequency, harmonics and approximate A-weighted sound power (`noise_estimation.py`)
- Rim / blank thickness rule-of-thumb check against module-based minimum (`rim_check.py`)
- Budgetary manufacturing cost estimator (material + process + quantity learning) (`cost_estimator.py`)
- New Streamlit tab **Scuffing / Noise / Cost** wiring all four modules to the live design
- Unit tests for every new module
- These remain simplified screening models — not ISO 14635 / ISO 8579 / FEA certification

## v33 additions
- Generic stress-life fatigue screening proxy with consumed-damage and remaining-hours indicators
- Configurable power/speed/ambient operating-envelope checks
- Rule-based symptom triage for vibration, temperature and oil debris
- Flat screening-result CSV export helper
- New tests and explicit engineering-use disclaimers

## v32 additions
- Monte Carlo mesh tolerance/backlash robustness screening with reproducible seed, percentiles and negative-backlash probability (`tolerance_analysis.py`)
- Rule-based gearbox condition assessment from vibration, bearing temperature, oil debris and service hours (`condition_monitoring.py`)
- Explicit screening-model disclaimers and configurable thresholds; new unit tests





## Worked example
See `worked_example.md` for a step-by-step hand check of the default case.






## v26 upgrade additions
- Duty-cycle equivalent torque / peak torque calculator for load spectra.
- Steady-state gearbox heat-loss and temperature-rise screening estimator.
- Worst-case backlash tolerance-stack estimate, including centre-distance contribution.
- Gear mesh frequency indicator for vibration-analysis planning.
- New Streamlit **Advanced engineering** tab with validation and clear screening caveats.
- Unit tests for new calculators.

These are simplified engineering screening tools, not ISO/AGMA certification or a substitute for detailed thermal, fatigue, lubrication, bearing, vibration, or safety review. Validate assumptions and results for the actual application.

## v27 Reliability & Condition-Monitoring upgrade
- Bearing basic rating life (L10) calculator for ball/roller bearing exponent selection.
- First bending critical-speed screening estimate for a uniform solid shaft.
- Vibration frequency planner: shaft 1x/2x/3x, gear mesh frequency and harmonics.
- Transparent rule-based maintenance risk score using vibration trend, oil temperature, backlash and debris flag.
- Portable inspection record dictionary for maintenance log workflows.
- Dedicated unit tests (`python -m unittest -v`).

### v27 limits
These are screening utilities, not bearing catalogue selection, rotor-dynamics FEA, condition-monitoring diagnosis, or AGMA/ISO compliance. The critical-speed formula assumes a simplified uniform solid shaft/support model. Validate against actual geometry, bearings, coupling and mass distribution. The risk score is a checklist, not an AI diagnosis.

## v28 Energy, Dynamics & Lifecycle Screening
- Annual gearbox input/output/loss energy and estimated grid carbon footprint.
- Efficiency improvement scenario with estimated energy and emissions avoided.
- Thermal-cycle damage ratio helper for preliminary tracking (explicitly not a validated fatigue curve).
- Single-degree-of-freedom torsional natural-frequency estimator and excitation separation/resonance margin.
- Duty-severity-based lubricant interval planner with manufacturer/OEM caveat.
- New test suite: `python -m unittest -v`.

### Engineering limitations
These are first-pass screening calculations, not certified AGMA/ISO ratings, full rotor dynamics, validated thermal fatigue, lubricant-life prediction, or environmental product declarations. Use measured data and OEM/standards guidance for final decisions.

## v29 Parametric Geometry & Visualization Data
- Involute flank coordinate generation and radius-to-roll parameter conversion.
- External gear-pair pitch/base radii, ratio, centre distance and working pressure angle.
- Approximate transverse contact ratio screening.
- Sampled circle and involute plot data for downstream CAD/visualization.
- Tests: `python -m unittest discover -v`.

### Limitations
Idealized geometry only: no manufacturing-ready root fillet, relief, crowning, internal gear or certified contact analysis. Validate with CAD and applicable ISO/AGMA methods.

## v30 Design Optimizer & CAD Interchange
- Pinion-fixed gear tooth-count sweep with ratio, centre-distance and approximate contact-ratio screening.
- Multistage integer tooth-ratio candidate generator.
- Heuristic design comparison score with transparent caveat.
- JSON export for parametric mesh plot data.
- New tests: `python -m unittest discover -v`.

### Important limitations
The optimizer is a candidate generator, not a certified optimizer or strength rating. Multistage choices are independent candidate lists and must be combined and checked for exact total ratio, packaging, shaft layout, load, lubrication, manufacturing and applicable ISO/AGMA requirements. JSON interchange is geometry sample data, not a native CAD solid.

## v31 Gearbox System Simulation
- Single-stage power, speed, torque and loss flow calculations.
- Cascaded multi-stage gearbox train simulation.
- Overall ratio, cumulative efficiency and total power-loss summary.
- Spur/helical gear tangential, radial, axial and normal force components.
- Dedicated unit tests: `python -m unittest discover -v`.

### Limitations
Lumped steady-state screening only. It excludes transient dynamics, detailed bearing/shaft deflection, lubrication effects, thermal coupling, gear rating and safety-factor verification. Confirm load directions and force conventions for the selected gear geometry.


### v32 Python examples
```python
from tolerance_analysis import monte_carlo_mesh
print(monte_carlo_mesh(20, 40, 2.0, samples=5000, seed=42))

from condition_monitoring import condition_assessment
print(condition_assessment(3.2, 72, 0.4, 250, 500))
```

## v34 additions
- Load-spectrum fatigue screening: multiple stress/cycle blocks, Basquin S-N proxy and linear Miner damage accumulation (`load_spectrum.py`)
- Gear mesh frequency, harmonic and modulation-sideband calculator for vibration diagnostic planning (`mesh_diagnostics.py`)
- Added validation and unit tests for load-spectrum and frequency calculations
- Both additions are screening/diagnostic aids; calibrated material curves and measured vibration data are required for real-world decisions


## v35 additions — transient thermal and duty-cycle screening
- One-node thermal RC transient integration from initial/ambient temperature, heat input, thermal resistance/capacitance and runtime (`thermal_transient.py`)
- Temperature status and margin against user-entered warning/limit thresholds
- Time-weighted duty-cycle heat energy, average and peak heat calculation
- 15 additional unit tests
- These simplified lumped models are screening estimates, not thermal FEA or validated OEM limits.


## v36 additions — lubrication and oil-film screening
- Temperature-adjusted viscosity estimate using a single-point exponential proxy
- Dimensionless lambda film-thickness/roughness regime classifier (boundary, mixed, full-film)
- Combined lubrication status and user-configurable oil temperature warning/limit assessment
- Six added unit tests covering nominal behavior and invalid inputs
- These are simplified screening proxies, not EHL simulation; use supplier viscosity curves, measured film data and validated application-specific limits for design decisions.
