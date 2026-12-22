"""Rough manufacturing-cost screening for spur/helical gear pairs.

Material + blank + cutting/grinding proxies only. Real quotations depend
on quantity, heat treatment, inspection grade, supplier and region.
"""
from math import isfinite, pi


# Approximate bulk material prices USD/kg (order-of-magnitude, 2020s)
MATERIAL_USD_PER_KG = {
    "cast_iron": 1.2,
    "bronze": 9.0,
    "C45": 1.5,
    "42CrMo4": 2.2,
    "20MnCr5": 2.0,
    "steel_generic": 1.8,
    "custom": 2.0,
}

# Process cost factors relative to hobbing a medium-size C45 gear
PROCESS_FACTOR = {
    "hobbed": 1.0,
    "shaped": 1.15,
    "ground": 2.4,
    "honed": 2.8,
    "milled": 1.3,
}


def gear_blank_mass_kg(
    tip_dia_mm: float,
    face_mm: float,
    bore_mm: float = 0.0,
    density_kg_m3: float = 7850.0,
) -> float:
    """Solid cylinder mass minus bore (screening)."""
    vals = (tip_dia_mm, face_mm, bore_mm, density_kg_m3)
    if not all(isfinite(float(v)) for v in vals):
        raise ValueError("Inputs must be finite")
    if tip_dia_mm <= 0 or face_mm <= 0 or density_kg_m3 <= 0 or bore_mm < 0:
        raise ValueError("Invalid dimensions or density")
    if bore_mm >= tip_dia_mm:
        raise ValueError("Bore must be smaller than tip diameter")
    r_tip = tip_dia_mm * 0.5 * 1e-3
    r_bore = bore_mm * 0.5 * 1e-3
    vol = pi * (r_tip ** 2 - r_bore ** 2) * (face_mm * 1e-3)
    return float(vol * density_kg_m3)


def estimate_pair_cost(
    pinion_tip_mm: float,
    gear_tip_mm: float,
    face_mm: float,
    pinion_teeth: int,
    gear_teeth: int,
    material: str = "C45",
    process: str = "hobbed",
    quantity: int = 1,
    heat_treat: bool = True,
    grind_finish: bool = False,
    pinion_bore_mm: float = 0.0,
    gear_bore_mm: float = 0.0,
) -> dict:
    """Screening cost for one pinion + one gear (USD, order of magnitude)."""
    if quantity < 1:
        raise ValueError("quantity must be >= 1")
    mat_key = material if material in MATERIAL_USD_PER_KG else "custom"
    proc = process if process in PROCESS_FACTOR else "hobbed"
    if grind_finish:
        proc = "ground"

    m_p = gear_blank_mass_kg(pinion_tip_mm, face_mm, pinion_bore_mm)
    m_g = gear_blank_mass_kg(gear_tip_mm, face_mm, gear_bore_mm)
    price_kg = MATERIAL_USD_PER_KG[mat_key]
    material_cost = (m_p + m_g) * price_kg

    # Base machining cost scales with size, tooth count and process
    size_factor = ((pinion_tip_mm + gear_tip_mm) / 100.0) ** 0.8
    tooth_factor = (pinion_teeth + gear_teeth) / 60.0
    base_machine = 45.0 * size_factor * tooth_factor * PROCESS_FACTOR[proc]
    heat = 18.0 * (m_p + m_g) if heat_treat else 0.0
    # Quantity learning curve (simple)
    qty_factor = max(0.55, quantity ** -0.25)
    unit_cost = (material_cost + base_machine + heat) * qty_factor
    total = unit_cost * quantity

    return {
        "pinion_mass_kg": round(m_p, 3),
        "gear_mass_kg": round(m_g, 3),
        "material_cost_usd": round(material_cost * qty_factor, 2),
        "machining_cost_usd": round(base_machine * qty_factor, 2),
        "heat_treat_cost_usd": round(heat * qty_factor, 2),
        "unit_cost_usd": round(unit_cost, 2),
        "quantity": int(quantity),
        "total_cost_usd": round(total, 2),
        "material": mat_key,
        "process": proc,
        "disclaimer": "Rough budgetary screening only. Obtain supplier quotations for real projects.",
    }
