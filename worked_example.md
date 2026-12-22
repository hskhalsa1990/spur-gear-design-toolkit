# Worked example: 5 kW, 1440 rpm, 20/40 teeth, module 3, face 30 mm

Every number below comes from `gear.design()` and was checked by hand against the formulas in the README.

## 1. Speeds and forces
- Pitch-line velocity: `v = π · d1 · n / 60000 = π · 60 · 1440 / 60000 = 4.5239 m/s`
- Tangential load: `Wt = P / v = 5000 / 4.5239 = 1105.24 N`
- Radial load: `Wr = Wt · tan(20°) = 402.28 N`

## 2. Bending stress (Lewis with Barth velocity factor)
- Lewis form factor for the pinion: `Y = π (0.154 − 0.912/z) = 0.3405`
- Velocity factor: `Kv = (3 + v) / 3 = 2.5080`
- `σ = Ka · Kv · Wt / (b · m · Y) = 1 · 2.5080 · 1105.24 / (30 · 3 · 0.3405) = 90.44 MPa`
- Safety factor against 150 MPa allowable: `1.66`

## 3. Contact stress (Hertz, pitting)
- Contact stress: `σH = 719.6 MPa` (see `design()` for the exact expression)
- Against 550 MPa allowable for steel C45: safety factor `0.76`, so this design **fails on pitting**.

## 4. Geometry
- Centre distance `a = m (z1 + z2) / 2 = 90 mm`
- Contact ratio `1.64` (aim for 1.4 or more)

## Reading the result
The bending check passes, but the pitting check does not. The usual fixes are a wider face, a larger module, or a harder material. Try `python gear.py --compare` to see which combinations pass both.
